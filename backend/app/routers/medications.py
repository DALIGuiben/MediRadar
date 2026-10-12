from fastapi import APIRouter, Depends
from sqlmodel import Session

from app.database import get_session
from app.schemas.medication import Medication
from app.services import medication_service

router = APIRouter(prefix="/medications", tags=["medications"])


@router.get("/", response_model=list[Medication])
def get_medications(session: Session = Depends(get_session)):
    return medication_service.list_medications(session)


@router.post("/", response_model=Medication)
def add_medication(medication: Medication, session: Session = Depends(get_session)):
    return medication_service.create_medication(session, medication)