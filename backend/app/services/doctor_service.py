from datetime import date
from fastapi import HTTPException
from sqlalchemy import and_, func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession
from app.config import settings
from app.models.platform import SubstitutionDecision
from app.services.prescription_service import active_treatments
from app.models.doctor import (
    Activity, AlertRiskHistory, Doctor, DoctorRegion, Medicine, Patient,
    PatientAllergy, PatientCondition, PatientMedication, Region, RxNormConcept,
    ShortageAlert, ShortageRiskAssessment, ShortageSignal, SubstitutionSuggestion, SubstitutionWarning,
)
from app.schemas.doctor import (
    ActivityResponse, AlertResponse, AlternativeResponse, DashboardResponse,
    DoctorContext, MedicineResponse, PatientResponse,
)

class DoctorService:
    def __init__(self, session: AsyncSession, doctor_id):
        self.session = session
        self.doctor_id = doctor_id

    async def doctor(self):
        doctor = await self.session.scalar(select(Doctor).where(Doctor.id == self.doctor_id))
        if doctor is None:
            raise HTTPException(503, "Doctor data is not configured. Run the demo seed.")
        return doctor

    async def context(self):
        doctor = await self.doctor()
        regions = list(await self.session.scalars(select(Region.name).join(DoctorRegion, DoctorRegion.region_id == Region.id).where(DoctorRegion.doctor_id == doctor.id).order_by(Region.name)))
        region = await self.session.scalar(select(Region.name).where(Region.id == doctor.reference_region_id))
        critical, updated = (await self.session.execute(select(
            func.count(ShortageAlert.id).filter(ShortageAlert.level == "critical"),
            func.max(ShortageAlert.updated_at),
        ).join(DoctorRegion, DoctorRegion.region_id == ShortageAlert.region_id).where(DoctorRegion.doctor_id == doctor.id, ShortageAlert.status == "active"))).one()
        return DoctorContext(first_name=doctor.first_name, last_name=doctor.last_name, specialty=doctor.specialty,
            reference_region=region or "Non renseignée", regions=regions, critical_alerts=critical, data_updated_at=updated)

    async def medicines(self, q: str = "", code: str | None = None, offset: int = 0, limit: int = 20):
        latest_rxnorm_release = select(func.max(RxNormConcept.release)).scalar_subquery()
        query = select(Medicine).where(or_(
            Medicine.rxnorm_rxcui.is_(None), Medicine.rxnorm_release == latest_rxnorm_release,
        ))
        if code:
            query = query.where(Medicine.code == code)
        elif q.strip():
            prefix = q.strip().casefold().replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_") + "%"
            query = query.where(or_(
                func.lower(Medicine.name).like(prefix, escape="\\"),
                func.lower(Medicine.active_ingredient).like(prefix, escape="\\"),
            ))
        rows = await self.session.scalars(query.order_by(func.lower(Medicine.name), Medicine.name).offset(offset).limit(limit))
        return [MedicineResponse(id=m.code, uuid=m.id, name=m.name, active_ingredient=m.active_ingredient,
            dosage=m.dosage, form=m.form, therapeutic_class=m.therapeutic_class,
            rxnorm_rxcui=m.rxnorm_rxcui, rxnorm_tty=m.rxnorm_tty,
            rxnorm_source=m.rxnorm_source, rxnorm_release=m.rxnorm_release) for m in rows]

    async def alerts(self, code: str | None = None):
        doctor = await self.doctor()
        query = select(ShortageAlert, Medicine, Region).select_from(ShortageAlert).join(Medicine).join(Region).join(
            DoctorRegion, DoctorRegion.region_id == Region.id).where(DoctorRegion.doctor_id == doctor.id)
        if code is None:
            query = query.where(ShortageAlert.status.in_(["candidate", "active", "acknowledged"]))
        if code is not None:
            query = query.where(ShortageAlert.code == code)
        rows = (await self.session.execute(query.order_by(ShortageAlert.code))).all()
        ids = [a.id for a, _, _ in rows]
        history = list(await self.session.scalars(select(AlertRiskHistory).where(AlertRiskHistory.alert_id.in_(ids)).order_by(AlertRiskHistory.recorded_at))) if ids else []
        signals = list(await self.session.scalars(select(ShortageSignal).where(ShortageSignal.alert_id.in_(ids)).order_by(ShortageSignal.position))) if ids else []
        pairs = [(m.id, r.id) for _, m, r in rows]
        pair_filter = or_(*(and_(ShortageRiskAssessment.medicine_id == medicine_id,
                                 ShortageRiskAssessment.region_id == region_id)
                            for medicine_id, region_id in pairs)) if pairs else None
        assessments = list(await self.session.scalars(select(ShortageRiskAssessment).where(pair_filter))) if pair_filter is not None else []
        assessment_by_pair = {(item.medicine_id, item.region_id): item for item in assessments}
        return [AlertResponse(id=a.code, medicine_id=m.code, medicine=m.name, active_ingredient=m.active_ingredient,
            region=r.name, risk_score=a.risk_score, level=a.level, stock_status=a.stock_status,
            affected_pharmacies=a.affected_pharmacies, low_stock_pharmacies=a.low_stock_pharmacies,
            available_pharmacies=a.available_pharmacies, prescription_increase=a.prescription_increase,
            detected_at=a.detected_at, updated_at=a.updated_at, status=a.status,
            history=[{"date": h.recorded_at.date().isoformat(), "score": h.risk_score} for h in history if h.alert_id == a.id],
            signals=[{"title": s.title, "description": s.description} for s in signals if s.alert_id == a.id],
            evidence=(assessment_by_pair[(m.id, r.id)].evidence if (m.id, r.id) in assessment_by_pair else None),
            explanation=(assessment_by_pair[(m.id, r.id)].explanation if (m.id, r.id) in assessment_by_pair else []),
            llm_explanation=(assessment_by_pair[(m.id, r.id)].llm_explanation if (m.id, r.id) in assessment_by_pair else None),
            llm_model=(assessment_by_pair[(m.id, r.id)].llm_model if (m.id, r.id) in assessment_by_pair else None),
            policy_version=(assessment_by_pair[(m.id, r.id)].policy_version if (m.id, r.id) in assessment_by_pair else None)) for a, m, r in rows]

    async def patients(self, code: str | None = None):
        doctor = await self.doctor()
        query = select(Patient).where(Patient.doctor_id == doctor.id)
        if code is not None:
            query = query.where(Patient.code == code)
        rows = list(await self.session.scalars(query.order_by(Patient.code)))
        ids = [p.id for p in rows]
        if not ids:
            return []
        allergies = list(await self.session.scalars(select(PatientAllergy).where(PatientAllergy.patient_id.in_(ids)).order_by(PatientAllergy.name)))
        conditions = list(await self.session.scalars(select(PatientCondition).where(PatientCondition.patient_id.in_(ids)).order_by(PatientCondition.name)))
        active = active_treatments()
        treatments = (await self.session.execute(select(active.c.patient_id, Medicine).join(Medicine, Medicine.id == active.c.medicine_id).where(active.c.patient_id.in_(ids)).order_by(Medicine.name))).all()
        events = list(await self.session.scalars(select(Activity).where(Activity.patient_id.in_(ids)).order_by(Activity.occurred_at.desc())))
        today = date.today()
        return [PatientResponse(id=p.code, first_name=p.first_name, last_name=p.last_name,
            age=(today.year - p.date_of_birth.year - ((today.month, today.day) < (p.date_of_birth.month, p.date_of_birth.day))) if p.date_of_birth else None,
            allergies=[a.name for a in allergies if a.patient_id == p.id],
            conditions=[c.name for c in conditions if c.patient_id == p.id],
            active_treatments=[{"medicine_id": m.code, "name": m.name} for patient_id, m in treatments if patient_id == p.id],
            history=[{"date": e.occurred_at, "description": e.description} for e in events if e.patient_id == p.id]) for p in rows]

    async def alternatives(self, medicine_code: str, patient_code: str):
        doctor = await self.doctor()
        patient = await self.session.scalar(select(Patient).where(Patient.code == patient_code, Patient.doctor_id == doctor.id))
        medicine = await self.session.scalar(select(Medicine).where(Medicine.code == medicine_code))
        if patient is None or medicine is None:
            raise HTTPException(404, "Medicine or patient not found")
        rows = (await self.session.execute(select(SubstitutionSuggestion, Medicine).outerjoin(
            Medicine, Medicine.id == SubstitutionSuggestion.alternative_medicine_id).where(
            SubstitutionSuggestion.original_medicine_id == medicine.id,
            or_(SubstitutionSuggestion.patient_id.is_(None), SubstitutionSuggestion.patient_id == patient.id),
        ).order_by(SubstitutionSuggestion.code))).all()
        ids = [s.id for s, _ in rows]
        warnings = list(await self.session.scalars(select(SubstitutionWarning).where(SubstitutionWarning.suggestion_id.in_(ids)).order_by(SubstitutionWarning.position))) if ids else []
        decisions = {d.suggestion_id: d.status for d in await self.session.scalars(select(SubstitutionDecision).where(SubstitutionDecision.doctor_id == doctor.id, SubstitutionDecision.patient_id == patient.id))}
        return [AlternativeResponse(id=s.code, name=m.name if m else s.placeholder_name,
            active_ingredient=m.active_ingredient if m else s.placeholder_ingredient,
            therapeutic_class=m.therapeutic_class if m else s.placeholder_class,
            reason=s.reason, availability=s.availability, status=s.status, blocked=s.blocked, decision_status=decisions.get(s.id, "pending"),
            warnings=[{"severity": w.severity, "message": w.message} for w in warnings if w.suggestion_id == s.id]) for s, m in rows]

    async def dashboard(self):
        doctor = await self.doctor()
        alerts = await self.alerts()
        events = await self.session.scalars(select(Activity).where(Activity.doctor_id == doctor.id).order_by(Activity.occurred_at.desc()).limit(6))
        activities = [ActivityResponse(id=e.code, description=e.description, date=e.occurred_at, href=e.href) for e in events]
        # RxNorm terminology records are selectable products, not MediRadar
        # surveillance items. Keep the dashboard metric scoped to local items.
        monitored = await self.session.scalar(select(func.count()).select_from(Medicine).where(Medicine.rxnorm_rxcui.is_(None)))
        active = active_treatments()
        affected = await self.session.scalar(select(func.count(func.distinct(Patient.id))).join(active, active.c.patient_id == Patient.id).join(
            ShortageAlert, ShortageAlert.medicine_id == active.c.medicine_id).join(
            DoctorRegion, DoctorRegion.region_id == ShortageAlert.region_id).where(Patient.doctor_id == doctor.id, DoctorRegion.doctor_id == doctor.id, ShortageAlert.status == "active"))
        proposals = await self.session.scalar(select(func.count()).select_from(SubstitutionSuggestion).where(or_(
            SubstitutionSuggestion.patient_id.is_(None), SubstitutionSuggestion.patient_id.in_(select(Patient.id).where(Patient.doctor_id == doctor.id)))))
        return DashboardResponse(doctor=await self.context(), alerts=alerts, activities=activities,
            monitored=monitored, affected_patients=affected, proposed_alternatives=proposals)
