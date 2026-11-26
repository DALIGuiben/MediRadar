from uuid import UUID
from typing import Annotated
from fastapi import APIRouter, Query, HTTPException
from sqlalchemy import select, or_, func
from app.core.security import Session, CurrentUser
from app.models.doctor import Medicine, Region, RxNormConcept
from app.models.platform import Pharmacy, PharmacyStock
from app.schemas.doctor import MedicineResponse
from app.services.portal_service import medicine_response

router = APIRouter(prefix="/api/v1/medicines", tags=["medicines"])

@router.get("", response_model=list[MedicineResponse])
async def medicines(session: Session, user: CurrentUser, q: Annotated[str, Query(max_length=200)] = "", active_ingredient: str | None = None,
                    therapeutic_class: str | None = None, offset: Annotated[int, Query(ge=0)] = 0,
                    limit: Annotated[int, Query(ge=1, le=100)] = 100):
    latest_rxnorm_release = select(func.max(RxNormConcept.release)).scalar_subquery()
    query = select(Medicine).where(or_(
        Medicine.rxnorm_rxcui.is_(None), Medicine.rxnorm_release == latest_rxnorm_release,
    ))
    if q.strip():
        prefix = q.strip().casefold().replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_") + "%"
        query = query.where(or_(
            func.lower(Medicine.name).like(prefix, escape="\\"),
            func.lower(Medicine.active_ingredient).like(prefix, escape="\\"),
        ))
    if active_ingredient:
        query = query.where(Medicine.active_ingredient == active_ingredient)
    if therapeutic_class:
        query = query.where(Medicine.therapeutic_class == therapeutic_class)
    return [medicine_response(m) for m in await session.scalars(query.order_by(func.lower(Medicine.name), Medicine.name).offset(offset).limit(limit))]

@router.get("/{medicine_id}", response_model=MedicineResponse)
async def medicine(medicine_id: UUID, session: Session, user: CurrentUser):
    row = await session.get(Medicine, medicine_id)
    if not row:
        raise HTTPException(404, "Médicament introuvable.")
    return medicine_response(row)

@router.get("/{medicine_id}/availability")
async def medicine_availability(medicine_id: UUID, session: Session, user: CurrentUser):
    if not await session.get(Medicine, medicine_id):
        raise HTTPException(404, "Médicament introuvable.")
    query = (select(Region.name,
        func.count(PharmacyStock.id).label("reporting_pharmacies"),
        func.count(PharmacyStock.id).filter(PharmacyStock.status == "available").label("available"),
        func.count(PharmacyStock.id).filter(PharmacyStock.status == "low").label("low_stock"),
        func.count(PharmacyStock.id).filter(PharmacyStock.status == "out_of_stock").label("out_of_stock"),
        func.max(PharmacyStock.updated_at).label("updated_at"))
        .join(Pharmacy, Pharmacy.region_id == Region.id)
        .join(PharmacyStock, PharmacyStock.pharmacy_id == Pharmacy.id)
        .where(PharmacyStock.medicine_id == medicine_id)
        .group_by(Region.id, Region.name).order_by(Region.name))
    rows = (await session.execute(query)).all()
    return [{"region": row.name, "reportingPharmacies": row.reporting_pharmacies,
        "available": row.available, "lowStock": row.low_stock,
        "outOfStock": row.out_of_stock, "updatedAt": row.updated_at} for row in rows]
