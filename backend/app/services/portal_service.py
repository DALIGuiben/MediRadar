from fastapi import HTTPException
from sqlalchemy import and_, select, func, or_
from app.models.doctor import Medicine, Patient, PatientMedication, Region, ShortageAlert, ShortageRiskAssessment, Activity, DoctorRegion, SubstitutionSuggestion
from app.models.platform import Pharmacy, PharmacyStock, StockChange, Notification, Prescription, PrescriptionItem, SubstitutionDecision
from app.schemas.doctor import MedicineResponse
from app.schemas.platform import StockResponse, StockChangeResponse, AvailabilityAlert, NotificationResponse, PrescriptionResponse, DecisionResponse
from app.core.security import now
from app.services.prescription_service import active_treatments

def medicine_response(m):
    return MedicineResponse(id=m.code, uuid=m.id, name=m.name, active_ingredient=m.active_ingredient,
        dosage=m.dosage, form=m.form, therapeutic_class=m.therapeutic_class,
        rxnorm_rxcui=m.rxnorm_rxcui, rxnorm_tty=m.rxnorm_tty,
        rxnorm_source=m.rxnorm_source, rxnorm_release=m.rxnorm_release)

async def stock(session, pharmacy_id, medicine_id=None, q="", offset=0, limit=100):
    query = select(Medicine, PharmacyStock).outerjoin(PharmacyStock,
        (PharmacyStock.medicine_id == Medicine.id) & (PharmacyStock.pharmacy_id == pharmacy_id))
    if medicine_id:
        query = query.where(Medicine.id == medicine_id)
    if q:
        prefix = q.strip().casefold().replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_") + "%"
        query = query.where(or_(func.lower(Medicine.name).like(prefix, escape="\\"),
            func.lower(Medicine.active_ingredient).like(prefix, escape="\\")))
    query = query.order_by(func.lower(Medicine.name), Medicine.name)
    if medicine_id is None:
        query = query.offset(offset).limit(limit)
    rows = (await session.execute(query)).all()
    return [StockResponse(medicine=medicine_response(m), quantity=s.quantity if s else None,
        status=s.status if s else None, updated_at=s.updated_at if s else None) for m,s in rows]

async def stock_changes(session, pharmacy_id):
    rows = (await session.execute(select(StockChange, Medicine.name).join(Medicine).where(StockChange.pharmacy_id == pharmacy_id).order_by(StockChange.created_at.desc()).limit(100))).all()
    return [StockChangeResponse(id=s.id, medicine=name, previous_quantity=s.previous_quantity, quantity=s.quantity, status=s.status, created_at=s.created_at) for s,name in rows]

async def update_stock(session, user, medicine_id, data):
    # Lock the pharmacy row as well as existing stock to serialize first-time inserts.
    await session.scalar(select(Pharmacy).where(Pharmacy.id == user.pharmacy_id).with_for_update())
    medicine = await session.get(Medicine, medicine_id)
    if not medicine:
        raise HTTPException(404, "Médicament introuvable.")
    row = await session.scalar(select(PharmacyStock).where(PharmacyStock.pharmacy_id == user.pharmacy_id, PharmacyStock.medicine_id == medicine_id).with_for_update())
    if data.expected_updated_at and (not row or row.updated_at != data.expected_updated_at):
        raise HTTPException(409, "Ce stock a changé. Actualisez puis réessayez.")
    status = data.status or ("out_of_stock" if data.quantity == 0 else "low" if data.quantity <= 10 else "available")
    if row and row.quantity == data.quantity and row.status == status:
        return (await stock(session, user.pharmacy_id, medicine_id))[0]
    previous = row.quantity if row else 0
    if row is None:
        row = PharmacyStock(pharmacy_id=user.pharmacy_id, medicine_id=medicine_id)
        session.add(row)
    row.quantity, row.status = data.quantity, status
    session.add(StockChange(pharmacy_id=user.pharmacy_id, medicine_id=medicine_id, user_id=user.id,
        previous_quantity=previous, quantity=data.quantity, status=status))
    session.add(Notification(user_id=user.id, kind="stock", title="Stock mis à jour",
        message=f"{medicine.name} : quantité enregistrée {data.quantity}."))
    pharmacy = await session.get(Pharmacy, user.pharmacy_id)
    if pharmacy.region_id:
        from app.services.signal_service import store_signal
        from app.ai.contracts import NormalizedSignal
        await store_signal(session, NormalizedSignal(medicine_id=medicine_id, region_id=pharmacy.region_id,
            source="pharmacy_stock", signal_type=status, raw_value=data.quantity, detected_at=now(),
            metadata={"pharmacy_id": str(user.pharmacy_id)}, description=f"Quantité déclarée : {data.quantity}."))
    await session.commit()
    await session.refresh(row)
    return StockResponse(medicine=medicine_response(medicine), quantity=row.quantity, status=row.status, updated_at=row.updated_at)

async def availability_alerts(session, user):
    query = select(ShortageAlert, Medicine, Region).select_from(ShortageAlert).join(Medicine).join(Region).where(ShortageAlert.status == "active")
    if user.role == "pharmacy":
        pharmacy = await session.get(Pharmacy, user.pharmacy_id)
        query = query.where(ShortageAlert.region_id == pharmacy.region_id)
    else:
        active = active_treatments()
        query = query.where(ShortageAlert.medicine_id.in_(select(active.c.medicine_id).where(active.c.patient_id == user.patient_id)))
    rows = (await session.execute(query.order_by(ShortageAlert.risk_score.desc()))).all()
    pairs = [(m.id, r.id) for _, m, r in rows]
    predicate = or_(*(and_(ShortageRiskAssessment.medicine_id == medicine_id,
                           ShortageRiskAssessment.region_id == region_id)
                      for medicine_id, region_id in pairs)) if pairs else None
    assessments = list(await session.scalars(select(ShortageRiskAssessment).where(predicate))) if predicate is not None else []
    by_pair = {(item.medicine_id, item.region_id): item for item in assessments}
    is_patient = user.role == "patient"
    return [AvailabilityAlert(id=a.code, medicine=m.name, medicine_id=m.code, region=r.name,
        risk_score=a.risk_score, level=a.level, updated_at=a.updated_at,
        explanation=((by_pair[(m.id, r.id)].llm_explanation or {}).get("patient" if is_patient else "pharmacist")
            if (m.id, r.id) in by_pair else None) or
            ("Ce signal indicatif ne confirme pas une rupture. Ne modifiez pas votre traitement sans avis médical; contactez votre médecin ou votre pharmacien."
             if is_patient else "Signal régional indicatif. Vérifiez votre stock enregistré; il ne confirme pas une rupture.")) for a,m,r in rows]

async def notifications(session, user_id):
    rows = await session.scalars(select(Notification).where(Notification.user_id == user_id).order_by(Notification.created_at.desc()).limit(100))
    return [NotificationResponse(id=n.id, kind=n.kind, title=n.title, message=n.message, is_read=n.is_read, created_at=n.created_at) for n in rows]

async def prescriptions(session, doctor_id, patient_code):
    patient = await session.scalar(select(Patient).where(Patient.code == patient_code, Patient.doctor_id == doctor_id))
    if not patient:
        raise HTTPException(404, "Patient introuvable.")
    rows = list(await session.scalars(select(Prescription).where(Prescription.patient_id == patient.id).order_by(Prescription.prescribed_at.desc())))
    items = (await session.execute(select(PrescriptionItem, Medicine).join(Medicine).where(PrescriptionItem.prescription_id.in_([p.id for p in rows])))).all() if rows else []
    return [PrescriptionResponse(id=p.id, code=p.code, prescribed_at=p.prescribed_at, status=p.status,
        items=[{"medicine": medicine_response(m), "instructions": i.instructions} for i,m in items if i.prescription_id == p.id]) for p in rows]

async def decide(session, user, data):
    patient = await session.scalar(select(Patient).where(Patient.code == data.patient_id, Patient.doctor_id == user.doctor_id).with_for_update())
    suggestion = await session.scalar(select(SubstitutionSuggestion).join(Medicine, Medicine.id == SubstitutionSuggestion.original_medicine_id).where(SubstitutionSuggestion.code == data.suggestion_id, Medicine.code == data.medicine_id))
    if not patient or not suggestion or (suggestion.patient_id and suggestion.patient_id != patient.id):
        raise HTTPException(404, "Dossier ou option introuvable.")
    if data.status == "accepted" and suggestion.blocked:
        raise HTTPException(409, "Cette option est bloquée et ne peut pas être acceptée.")
    row = await session.scalar(select(SubstitutionDecision).where(SubstitutionDecision.doctor_id == user.doctor_id,
        SubstitutionDecision.patient_id == patient.id, SubstitutionDecision.suggestion_id == suggestion.id).with_for_update())
    if row and row.status == data.status:
        return DecisionResponse(id=row.id, status=row.status, reviewed_at=row.reviewed_at)
    if not row:
        row = SubstitutionDecision(doctor_id=user.doctor_id, patient_id=patient.id, suggestion_id=suggestion.id,
            original_medicine_id=suggestion.original_medicine_id, alternative_medicine_id=suggestion.alternative_medicine_id)
        session.add(row)
    row.status, row.reviewed_at = data.status, now()
    from uuid import uuid4
    message = "Option acceptée" if data.status == "accepted" else "Option rejetée"
    session.add(Activity(code=str(uuid4()), doctor_id=user.doctor_id, patient_id=patient.id,
        description=f"{message} après revue médicale. Aucune prescription automatique.", occurred_at=now(), href=f"/medecin/patients/{patient.code}"))
    session.add(Notification(user_id=user.id, kind="substitution", title="Décision enregistrée", message=message + ". Aucune prescription automatique."))
    await session.commit()
    return DecisionResponse(id=row.id, status=row.status, reviewed_at=row.reviewed_at)
