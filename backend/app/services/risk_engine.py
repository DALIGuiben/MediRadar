"""Database aggregation and idempotent alert creation for risk policy v1."""

from __future__ import annotations

from datetime import date, datetime, timedelta, timezone
from zoneinfo import ZoneInfo
import hashlib
import json
from uuid import uuid4

from sqlalchemy import func, select, or_
from sqlalchemy.dialects.postgresql import insert

from app.ai.shortage_model import POLICY_VERSION, assess_evidence
from app.ai.llm_service import explain_risk
from app.config import settings
from app.models.doctor import (AlertRiskHistory, DoctorRegion, Medicine, Region,
                               ShortageAlert, ShortageRiskAssessment, ShortageSignal)
from app.models.platform import (CommunityPost, CommunityPostAnalysis, Notification,
                                 Pharmacy, PharmacyStock, PostConfirmation, Prescription,
                                 PrescriptionItem, StockChange, User)
from app.services.prescription_service import active_treatments


async def _candidate_pairs(session):
    pairs = set()
    rows = await session.execute(select(PharmacyStock.medicine_id, Pharmacy.region_id)
        .join(Pharmacy, Pharmacy.id == PharmacyStock.pharmacy_id).where(Pharmacy.region_id.is_not(None)))
    pairs.update(rows.all())
    rows = await session.execute(select(func.coalesce(CommunityPostAnalysis.medicine_id, CommunityPost.medicine_id), Region.id)
        .join(CommunityPost, CommunityPost.id == CommunityPostAnalysis.post_id)
        .join(Region, func.lower(Region.name) == func.lower(func.coalesce(CommunityPostAnalysis.detected_region, CommunityPost.region)))
        .where(func.coalesce(CommunityPostAnalysis.medicine_id, CommunityPost.medicine_id).is_not(None)))
    pairs.update(pair for pair in rows.all() if pair[0] is not None)
    rows = await session.execute(select(PrescriptionItem.medicine_id, DoctorRegion.region_id)
        .join(Prescription, Prescription.id == PrescriptionItem.prescription_id)
        .join(DoctorRegion, DoctorRegion.doctor_id == Prescription.doctor_id))
    pairs.update(rows.all())
    return sorted(pairs, key=lambda pair: (str(pair[0]), str(pair[1])))


async def _collect(session, medicine_id, region_id, today):
    stock_cutoff = datetime.now(timezone.utc) - timedelta(days=settings.risk_stock_freshness_days)
    all_stock_rows = (await session.execute(select(PharmacyStock.quantity, PharmacyStock.status, PharmacyStock.updated_at)
        .join(Pharmacy, Pharmacy.id == PharmacyStock.pharmacy_id)
        .where(PharmacyStock.medicine_id == medicine_id, Pharmacy.region_id == region_id))).all()
    fresh_rows = [row for row in all_stock_rows if row[2] and row[2] >= stock_cutoff]
    stock_changes = await session.execute(select(func.count(StockChange.id)).join(
        Pharmacy, Pharmacy.id == StockChange.pharmacy_id).where(
        StockChange.medicine_id == medicine_id, Pharmacy.region_id == region_id,
        StockChange.created_at >= stock_cutoff))
    stock = {"reports": len(fresh_rows), "stale_reports": len(all_stock_rows) - len(fresh_rows),
             "low_stock": sum(1 for q, status, _ in fresh_rows if q == 0 or status in {"low", "out_of_stock"}),
             "out_of_stock": sum(1 for q, status, _ in fresh_rows if q == 0 or status == "out_of_stock"),
             "available": sum(1 for q, status, _ in fresh_rows if q > 0 and status == "available"),
             "stock_updates_in_window": stock_changes.scalar_one(),
             "last_reported_at": max((row[2] for row in fresh_rows if row[2]), default=None)}

    cutoff = datetime.now(timezone.utc) - timedelta(days=settings.risk_community_window_days)
    quality = or_(CommunityPost.is_verified.is_(True),
                  (CommunityPostAnalysis.confidence >= 0.60) & ~CommunityPostAnalysis.model_version.startswith("groq:"))
    reports = (await session.execute(select(CommunityPost.user_id, CommunityPost.id, CommunityPost.created_at)
        .join(CommunityPostAnalysis, CommunityPostAnalysis.post_id == CommunityPost.id)
        .join(Region, func.lower(Region.name) == func.lower(func.coalesce(CommunityPostAnalysis.detected_region, CommunityPost.region)))
        .where(func.coalesce(CommunityPostAnalysis.medicine_id, CommunityPost.medicine_id) == medicine_id,
               Region.id == region_id, CommunityPost.created_at >= cutoff,
               CommunityPost.is_hidden.is_(False), CommunityPostAnalysis.analysis_status == "completed",
               CommunityPostAnalysis.predicted_label == "NEED", quality))).all()
    independent = len({row[0] for row in reports})
    report_ids = [row[1] for row in reports]
    availability_rows = (await session.execute(select(CommunityPost.user_id, CommunityPost.id, CommunityPost.created_at)
        .join(CommunityPostAnalysis, CommunityPostAnalysis.post_id == CommunityPost.id)
        .join(Region, func.lower(Region.name) == func.lower(func.coalesce(CommunityPostAnalysis.detected_region, CommunityPost.region)))
        .where(func.coalesce(CommunityPostAnalysis.medicine_id, CommunityPost.medicine_id) == medicine_id,
               Region.id == region_id, CommunityPost.created_at >= cutoff,
               CommunityPost.is_hidden.is_(False), CommunityPostAnalysis.analysis_status == "completed",
               CommunityPostAnalysis.predicted_label == "Available", quality))).all()
    availability_authors = {row[0] for row in availability_rows}
    availability_ids = [row[1] for row in availability_rows]
    need_confirmation_users: set = set()
    contrary_users: set = set()
    if report_ids:
        need_confirmation_users = set(await session.scalars(select(func.distinct(PostConfirmation.user_id)).where(
            PostConfirmation.post_id.in_(report_ids), PostConfirmation.confirmation_type == "same_problem")))
        contrary_users = set(await session.scalars(select(func.distinct(PostConfirmation.user_id)).where(
            PostConfirmation.post_id.in_(report_ids), PostConfirmation.confirmation_type == "found_available")))
    availability_confirmation_users: set = set()
    if availability_ids:
        availability_confirmation_users = set(await session.scalars(select(func.distinct(PostConfirmation.user_id)).where(
            PostConfirmation.post_id.in_(availability_ids), PostConfirmation.confirmation_type == "found_available")))
    need_authors = {row[0] for row in reports}
    community = {"independent_reports": independent,
                 "need_confirmations": len(need_confirmation_users - need_authors),
                 "contrary_confirmations": len(contrary_users - need_authors),
                 "availability_reports": len(availability_authors),
                 "availability_confirmations": len(availability_confirmation_users - availability_authors),
                 "last_reported_at": max((row[2] for row in reports + availability_rows if row[2]), default=None)}

    current_start = today - timedelta(days=settings.risk_prescription_window_days)
    previous_start = today - timedelta(days=2 * settings.risk_prescription_window_days)
    counts = (await session.execute(select(
        func.count(func.distinct(Prescription.id)).filter(Prescription.prescribed_at >= current_start).label("current"),
        func.count(func.distinct(Prescription.id)).filter(Prescription.prescribed_at >= previous_start, Prescription.prescribed_at < current_start).label("previous"),
    ).join(PrescriptionItem, PrescriptionItem.prescription_id == Prescription.id)
     .join(DoctorRegion, DoctorRegion.doctor_id == Prescription.doctor_id)
     .where(PrescriptionItem.medicine_id == medicine_id, DoctorRegion.region_id == region_id,
            Prescription.status.in_(["active", "completed"]), Prescription.prescribed_at >= previous_start))).one()
    demand = {"current": counts.current or 0, "previous": counts.previous or 0}
    if community.get("last_reported_at") is not None:
        community["last_reported_at"] = community["last_reported_at"].isoformat()
    if stock.get("last_reported_at") is not None:
        stock["last_reported_at"] = stock["last_reported_at"].isoformat()
    return stock, community, demand


async def _save_assessment(session, medicine_id, region_id, result, evidence, timestamp,
                           *, llm_explanation, llm_model, evidence_hash):
    statement = insert(ShortageRiskAssessment).values(
        medicine_id=medicine_id, region_id=region_id, status=result["status"],
        risk_score=result["risk_score"], level=result["level"], evidence=evidence,
        explanation=result["explanation"], policy_version=POLICY_VERSION,
        calculated_at=timestamp, evidence_hash=evidence_hash,
        llm_explanation=llm_explanation, llm_model=llm_model,
    ).on_conflict_do_update(index_elements=["medicine_id", "region_id"], set_={
        "status": result["status"], "risk_score": result["risk_score"], "level": result["level"],
        "evidence": evidence, "explanation": result["explanation"],
        "policy_version": POLICY_VERSION, "calculated_at": timestamp, "evidence_hash": evidence_hash,
        "llm_explanation": llm_explanation, "llm_model": llm_model,
    })
    await session.execute(statement)


async def _upsert_alert(session, medicine_id, region_id, result, evidence, timestamp):
    score = result["risk_score"]
    medicine = await session.get(Medicine, medicine_id)
    if not medicine:
        return
    code = f"auto-{medicine_id}-{region_id}"
    row = await session.scalar(select(ShortageAlert).where(ShortageAlert.code == code).with_for_update())
    stock = evidence["stock"]
    if score is None or score < 65:
        if row and row.status in {"active", "acknowledged", "candidate"} and result["status"] == "assessed":
            row.status = "resolved"
        return
    activate = stock["reports"] >= settings.risk_minimum_stock_reports and len(result.get("components", {})) >= 2
    new_status = "active" if activate else "candidate"
    old_level = row.level if row else None
    severity = {"low": 0, "moderate": 1, "high": 2, "critical": 3}
    notify = activate and (row is None or row.status in {"resolved", "candidate"} or
                           (old_level is not None and severity[result["level"]] > severity[old_level]))
    if row:
        if row.status == "dismissed":
            return
        row.status = ("acknowledged" if row.status == "acknowledged" and activate else new_status)
        row.risk_score = score
        row.level = result["level"]
        row.detected_at = timestamp
        row.affected_pharmacies = stock["out_of_stock"]
        row.low_stock_pharmacies = stock["low_stock"]
        row.available_pharmacies = stock["available"]
        row.prescription_increase = max(0, evidence["demand"]["current"] - evidence["demand"]["previous"])
        row.stock_status = "out_of_stock" if stock["reports"] and stock["out_of_stock"] == stock["reports"] else "low" if stock["low_stock"] else "available"
    else:
        row = ShortageAlert(code=code, medicine_id=medicine_id, region_id=region_id,
            risk_score=score, level=result["level"],
            stock_status="out_of_stock" if stock["reports"] and stock["out_of_stock"] == stock["reports"] else "low" if stock["low_stock"] else "available",
            affected_pharmacies=stock["out_of_stock"], low_stock_pharmacies=stock["low_stock"],
            available_pharmacies=stock["available"],
            prescription_increase=max(0, evidence["demand"]["current"] - evidence["demand"]["previous"]),
            detected_at=timestamp, status=new_status)
        session.add(row)
        await session.flush()
    history = AlertRiskHistory(alert_id=row.id, risk_score=score, recorded_at=timestamp)
    session.add(history)
    if not notify:
        return
    recipients = await session.scalars(select(User).where(User.is_active, or_(
        User.doctor_id.in_(select(DoctorRegion.doctor_id).where(DoctorRegion.region_id == region_id)),
        User.pharmacy_id.in_(select(Pharmacy.id).where(Pharmacy.region_id == region_id)),
        User.patient_id.in_(select(active_treatments().c.patient_id).where(active_treatments().c.medicine_id == medicine_id)))))
    for user in recipients:
        session.add(Notification(user_id=user.id, kind="shortage", title="Disponibilité à surveiller",
            message=f"{medicine.name} : un indice de risque a été détecté dans votre région. Il ne confirme pas une rupture."))


async def recalculate_shortage_risks(session, *, on_date: date | None = None) -> dict:
    """Idempotently recalculate all observed pairs; caller owns the transaction."""
    acquired = await session.scalar(select(func.pg_try_advisory_xact_lock(61234, 1001)))
    if not acquired:
        await session.rollback()
        return {"pairs": 0, "skipped": "another_recalculation_is_running"}
    today = on_date or datetime.now(ZoneInfo("Africa/Tunis")).date()
    timestamp = datetime.now(timezone.utc)
    pairs = await _candidate_pairs(session)
    for medicine_id, region_id in pairs:
        stock, community, demand = await _collect(session, medicine_id, region_id, today)
        result = assess_evidence(stock=stock, community=community, demand=demand,
            min_stock_reports=settings.risk_minimum_stock_reports,
            min_community_reports=settings.risk_minimum_community_reports,
            min_demand_records=settings.risk_minimum_demand_records,
            weights={"stock": settings.risk_weight_stock,
                     "community": settings.risk_weight_community,
                     "demand": settings.risk_weight_demand})
        evidence = {"stock": stock, "community": community, "demand": demand,
                    "community_window_days": settings.risk_community_window_days,
                    "prescription_window_days": settings.risk_prescription_window_days,
                    "stock_freshness_days": settings.risk_stock_freshness_days}
        material = {"status": result["status"], "risk_score": result["risk_score"],
                    "level": result["level"], "evidence": evidence,
                    "components": result.get("components"), "policy": POLICY_VERSION}
        evidence_hash = hashlib.sha256(json.dumps(material, sort_keys=True, ensure_ascii=False).encode()).hexdigest()
        existing = await session.scalar(select(ShortageRiskAssessment).where(
            ShortageRiskAssessment.medicine_id == medicine_id,
            ShortageRiskAssessment.region_id == region_id))
        llm_explanation = existing.llm_explanation if existing and existing.evidence_hash == evidence_hash else None
        llm_model = existing.llm_model if existing and existing.evidence_hash == evidence_hash else None
        if result["status"] == "assessed" and llm_explanation is None:
            medicine = await session.get(Medicine, medicine_id)
            region = await session.get(Region, region_id)
            structured = {"medicine": medicine.name if medicine else "Médicament",
                "region": region.name if region else "Région", "risk_score": result["risk_score"],
                "risk_level": result["level"], "components": result.get("components"),
                "stock": {k: v for k, v in stock.items() if k != "last_reported_at"},
                "community": {k: v for k, v in community.items() if k != "last_reported_at"},
                "demand": demand, "data_status": result["status"]}
            generated = await explain_risk(structured)
            if generated:
                llm_explanation = generated.model_dump()
                llm_model = f"groq:{settings.llm_model}"
        result["explanation"].extend([f"Contribution {key} : {value:.0f}/100." for key, value in result.get("components", {}).items()])
        await _save_assessment(session, medicine_id, region_id, result, evidence, timestamp,
                               llm_explanation=llm_explanation, llm_model=llm_model,
                               evidence_hash=evidence_hash)
        await _save_assessment(session, medicine_id, region_id, result, evidence, timestamp)
        await _upsert_alert(session, medicine_id, region_id, result, evidence, timestamp)
    await session.commit()
    return {"pairs": len(pairs), "policy_version": POLICY_VERSION, "calculated_at": timestamp.isoformat()}
