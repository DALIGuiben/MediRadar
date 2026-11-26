from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_session
from app.schemas.medication import Medication
from app.services import medication_service
from app.core.security import require_role

router = APIRouter(prefix="/medications", tags=["medications"], dependencies=[Depends(require_role("doctor"))])


@router.get("/", response_model=list[Medication])
async def get_medications(session: AsyncSession = Depends(get_session)):
    return await medication_service.list_medications(session)


@router.post("/", response_model=Medication)
async def add_medication(medication: Medication, session: AsyncSession = Depends(get_session)):
    return await medication_service.create_medication(session, medication)
