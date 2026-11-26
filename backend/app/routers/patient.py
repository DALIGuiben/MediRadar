from fastapi import APIRouter, HTTPException
from sqlalchemy import select
from app.core.security import Session, PatientUser
from app.models.doctor import Patient, Medicine, PatientMedication
from app.schemas.doctor import MedicineResponse
from app.schemas.platform import PatientDashboard, AvailabilityAlert, PatientProfile, PatientProfileUpdate
from app.services import portal_service as service
from app.services.prescription_service import active_treatments

router = APIRouter(prefix="/api/v1/patient", tags=["patient"])

@router.get("/profile", response_model=PatientProfile)
async def get_profile(user: PatientUser):
    return PatientProfile(first_name=user.first_name, last_name=user.last_name, email=user.email)

@router.patch("/profile", response_model=PatientProfile)
async def update_profile(data: PatientProfileUpdate, session: Session, user: PatientUser):
    patient = await session.get(Patient, user.patient_id)
    if not patient:
        raise HTTPException(404, "Profil patient introuvable.")
    first_name, last_name = data.first_name.strip(), data.last_name.strip()
    if not first_name or not last_name:
        raise HTTPException(422, "Le prénom et le nom sont requis.")
    patient.first_name, patient.last_name = first_name, last_name
    user.first_name, user.last_name = first_name, last_name
    await session.commit()
    return PatientProfile(first_name=first_name, last_name=last_name, email=user.email)

@router.get("/treatments", response_model=list[MedicineResponse])
async def treatments(session: Session, user: PatientUser):
    active = active_treatments()
    rows = await session.scalars(select(Medicine).join(active, active.c.medicine_id == Medicine.id).where(active.c.patient_id == user.patient_id).order_by(Medicine.name))
    return [service.medicine_response(m) for m in rows]

@router.get("/alerts", response_model=list[AvailabilityAlert])
async def alerts(session: Session, user: PatientUser):
    return await service.availability_alerts(session, user)

@router.get("/dashboard", response_model=PatientDashboard)
async def dashboard(session: Session, user: PatientUser):
    patient = await session.get(Patient, user.patient_id)
    return PatientDashboard(first_name=patient.first_name, last_name=patient.last_name, treatments=await treatments(session, user),
        alerts=await alerts(session, user), notifications=(await service.notifications(session, user.id))[:5])
