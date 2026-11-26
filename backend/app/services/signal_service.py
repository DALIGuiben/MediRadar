"""Internal model integration: callers own the transaction; inputs are validated.

No public unauthenticated ingestion endpoint. Future trusted workers can call
store_signal / store_risk inside SessionFactory.begin(). No model is invoked.
"""
from uuid import uuid4
from fastapi import HTTPException
from sqlalchemy import select, or_
from app.ai.contracts import NormalizedSignal, RiskOutput
from app.core.security import now
from app.models.doctor import Medicine, Region, ShortageSignal, ShortageAlert, AlertRiskHistory, DoctorRegion, PatientMedication, Activity
from app.models.platform import Notification, User, Pharmacy
from app.services.prescription_service import active_treatments

async def store_signal(session, payload: NormalizedSignal):
    if not await session.get(Medicine, payload.medicine_id) or not await session.get(Region, payload.region_id):
        raise ValueError("Unknown medicine or region")
    signal = ShortageSignal(medicine_id=payload.medicine_id, region_id=payload.region_id, source=payload.source,
        signal_type=payload.signal_type, raw_value=payload.raw_value, normalized_score=payload.normalized_score,
        details=payload.metadata, detected_at=payload.detected_at, title=payload.signal_type,
        description=payload.description, position=0)
    session.add(signal)
    await session.flush()
    return signal

async def store_risk(session, alert_id, payload: RiskOutput):
    alert = await session.scalar(select(ShortageAlert).where(ShortageAlert.id == alert_id).with_for_update())
    if not alert:
        raise ValueError("Unknown alert")
    alert.risk_score, alert.level = payload.risk_score, payload.level
    timestamp = now()
    session.add(AlertRiskHistory(alert_id=alert.id, risk_score=payload.risk_score, recorded_at=timestamp))
    for i, message in enumerate(payload.explanation):
        session.add(ShortageSignal(alert_id=alert.id, medicine_id=alert.medicine_id, region_id=alert.region_id,
            source="external_model", signal_type="risk_explanation", title="Explication enregistrée",
            description=message, position=i, detected_at=timestamp))
    medicine = await session.get(Medicine, alert.medicine_id)
    active = active_treatments()
    recipients = list(await session.scalars(select(User).where(User.is_active, or_(
        User.doctor_id.in_(select(DoctorRegion.doctor_id).where(DoctorRegion.region_id == alert.region_id)),
        User.patient_id.in_(select(active.c.patient_id).where(active.c.medicine_id == alert.medicine_id)),
        User.pharmacy_id.in_(select(Pharmacy.id).where(Pharmacy.region_id == alert.region_id))))))
    for user in recipients:
        message = f"{medicine.name} : disponibilité à surveiller. Contactez votre médecin ou votre pharmacie pour plus d’informations."
        session.add(Notification(user_id=user.id, kind="shortage", title="Disponibilité du traitement", message=message))
        if user.doctor_id:
            session.add(Activity(code=str(uuid4()), doctor_id=user.doctor_id, description=f"Score enregistré pour {medicine.name} : {payload.risk_score}/100.", occurred_at=timestamp, href=f"/medecin/alertes/{alert.code}"))
    await session.flush()
    return alert

async def set_alert_status(session, user, code, status):
    alert = await session.scalar(select(ShortageAlert).join(DoctorRegion, DoctorRegion.region_id == ShortageAlert.region_id).where(ShortageAlert.code == code, DoctorRegion.doctor_id == user.doctor_id).with_for_update(of=ShortageAlert))
    if not alert:
        raise HTTPException(404, "Alerte introuvable.")
    if alert.status != status:
        alert.status = status
        session.add(Activity(code=str(uuid4()), doctor_id=user.doctor_id, description=f"Statut de l’alerte {code} : {status}.", occurred_at=now(), href=f"/medecin/alertes/{code}"))
    await session.commit()
