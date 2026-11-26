from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.schemas.medication import Medication


async def list_medications(session: AsyncSession) -> list[Medication]:
    return list((await session.scalars(select(Medication))).all())


async def create_medication(session: AsyncSession, medication: Medication) -> Medication:
    session.add(medication)
    await session.commit()
    await session.refresh(medication)
    return medication
