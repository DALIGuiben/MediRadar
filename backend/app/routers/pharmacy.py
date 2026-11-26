from uuid import UUID
from typing import Annotated
from fastapi import APIRouter, HTTPException, Query
from sqlalchemy import select, func
from app.core.security import Session, PharmacyUser
from app.models.platform import Pharmacy, PharmacyStock
from app.models.doctor import Region
from app.schemas.platform import StockResponse, StockUpdate, StockChangeResponse, AvailabilityAlert, PharmacyDashboard
from app.services import portal_service as service

router = APIRouter(prefix="/api/v1/pharmacy", tags=["pharmacy"])

@router.get("/stock", response_model=list[StockResponse])
async def stock(session: Session, user: PharmacyUser, q: str = "",
                offset: Annotated[int, Query(ge=0)] = 0,
                limit: Annotated[int, Query(ge=1, le=100)] = 100):
    return await service.stock(session, user.pharmacy_id, q=q, offset=offset, limit=limit)

@router.get("/stock/{medicine_id}", response_model=StockResponse)
async def stock_item(medicine_id: UUID, session: Session, user: PharmacyUser):
    rows = await service.stock(session, user.pharmacy_id, medicine_id)
    if not rows:
        raise HTTPException(404, "Médicament introuvable.")
    return rows[0]

@router.put("/stock/{medicine_id}", response_model=StockResponse)
async def update_stock(medicine_id: UUID, data: StockUpdate, session: Session, user: PharmacyUser):
    return await service.update_stock(session, user, medicine_id, data)

@router.get("/history", response_model=list[StockChangeResponse])
async def history(session: Session, user: PharmacyUser):
    return await service.stock_changes(session, user.pharmacy_id)

@router.get("/alerts", response_model=list[AvailabilityAlert])
async def alerts(session: Session, user: PharmacyUser):
    return await service.availability_alerts(session, user)

@router.get("/dashboard", response_model=PharmacyDashboard)
async def dashboard(session: Session, user: PharmacyUser):
    pharmacy = await session.get(Pharmacy, user.pharmacy_id)
    region = await session.get(Region, pharmacy.region_id) if pharmacy.region_id else None
    rows = list(await session.scalars(select(PharmacyStock).where(PharmacyStock.pharmacy_id == user.pharmacy_id)))
    return PharmacyDashboard(name=pharmacy.name, region=region.name if region else None,
        in_stock=sum(s.quantity > 0 for s in rows), low_stock=sum(s.status == "low" for s in rows),
        out_of_stock=sum(s.status == "out_of_stock" for s in rows), active_alerts=len(await service.availability_alerts(session, user)),
        recent_changes=(await service.stock_changes(session, user.pharmacy_id))[:5])
