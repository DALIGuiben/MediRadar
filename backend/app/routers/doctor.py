from typing import Annotated
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.session import get_session
from app.schemas.doctor import AlertResponse, AlternativeResponse, DashboardResponse, DoctorContext, MedicineResponse, PatientResponse
from app.services.doctor_service import DoctorService
from app.core.security import DoctorUser
from app.schemas.platform import PrescriptionResponse, DecisionRequest, DecisionResponse, AlertStatusUpdate
from app.services import portal_service
from app.services.signal_service import set_alert_status

router = APIRouter(prefix="/api/v1/doctor", tags=["doctor"])
Session = Annotated[AsyncSession, Depends(get_session)]

@router.get("/context", response_model=DoctorContext)
async def context(session: Session, user: DoctorUser):
    return await DoctorService(session, user.doctor_id).context()

@router.get("/dashboard", response_model=DashboardResponse)
async def dashboard(session: Session, user: DoctorUser):
    return await DoctorService(session, user.doctor_id).dashboard()

@router.get("/alerts", response_model=list[AlertResponse])
async def alerts(session: Session, user: DoctorUser):
    return await DoctorService(session, user.doctor_id).alerts()

@router.get("/alerts/{code}", response_model=AlertResponse)
async def alert(code: str, session: Session, user: DoctorUser):
    rows = await DoctorService(session, user.doctor_id).alerts(code)
    if not rows:
        raise HTTPException(404, "Alert not found")
    return rows[0]

@router.get("/patients", response_model=list[PatientResponse])
async def patients(session: Session, user: DoctorUser):
    return await DoctorService(session, user.doctor_id).patients()

@router.get("/patients/{code}", response_model=PatientResponse)
async def patient(code: str, session: Session, user: DoctorUser):
    rows = await DoctorService(session, user.doctor_id).patients(code)
    if not rows:
        raise HTTPException(404, "Patient not found")
    return rows[0]

@router.get("/medicines", response_model=list[MedicineResponse])
async def medicines(session: Session, user: DoctorUser,
                    q: Annotated[str, Query(max_length=200)] = "",
                    code: Annotated[str | None, Query(max_length=100)] = None,
                    offset: Annotated[int, Query(ge=0)] = 0,
                    limit: Annotated[int, Query(ge=1, le=100)] = 20):
    return await DoctorService(session, user.doctor_id).medicines(q=q, code=code, offset=offset, limit=limit)

@router.get("/substitutions", response_model=list[AlternativeResponse])
async def substitutions(session: Session, user: DoctorUser, medicine_id: Annotated[str, Query(min_length=1)], patient_id: Annotated[str, Query(min_length=1)]):
    return await DoctorService(session, user.doctor_id).alternatives(medicine_id, patient_id)

@router.get("/patients/{code}/prescriptions", response_model=list[PrescriptionResponse])
async def prescriptions(code: str, session: Session, user: DoctorUser):
    return await portal_service.prescriptions(session, user.doctor_id, code)

@router.post("/substitutions/decisions", response_model=DecisionResponse)
async def decide(data: DecisionRequest, session: Session, user: DoctorUser):
    return await portal_service.decide(session, user, data)

@router.patch("/alerts/{code}/status", response_model=AlertResponse)
async def alert_status(code: str, data: AlertStatusUpdate, session: Session, user: DoctorUser):
    await set_alert_status(session, user, code, data.status)
    return (await DoctorService(session, user.doctor_id).alerts(code))[0]
