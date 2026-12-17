"""Exact-stock pharmacy search and bounded whole-prescription set cover."""
from datetime import timedelta
from math import asin, cos, radians, sin, sqrt
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.models.doctor import Medicine, Region
from app.models.platform import Pharmacy, PharmacyStock
from app.core.security import now


def distance_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Haversine straight-line distance (not driving distance)."""
    dlat, dlon = radians(lat2 - lat1), radians(lon2 - lon1)
    a = sin(dlat / 2) ** 2 + cos(radians(lat1)) * cos(radians(lat2)) * sin(dlon / 2) ** 2
    return 6371.0088 * 2 * asin(sqrt(max(0.0, min(1.0, a))))


def optimize_cover(results: list[dict], medication_ids: list[UUID]) -> dict:
    """DP over at most 10 medicine bits; picks max coverage, then fewest stops, then distance."""
    meds = {medicine_id: index for index, medicine_id in enumerate(medication_ids)}
    states: dict[int, tuple[tuple[int, ...], float]] = {0: ((), 0.0)}
    for index, pharmacy in enumerate(results):
        mask = 0
        for item in pharmacy["medications"]:
            if item["status"] in {"available", "low_stock"}:
                mask |= 1 << meds[UUID(item["medicine_id"])]
        if not mask:
            continue
        distance = pharmacy["distance_km"] if pharmacy["distance_km"] is not None else 1_000_000.0
        for previous, (chosen, total_distance) in list(states.items()):
            combined = previous | mask
            candidate = (chosen + (index,), total_distance + distance)
            current = states.get(combined)
            if current is None or (len(candidate[0]), candidate[1]) < (len(current[0]), current[1]):
                states[combined] = candidate
    best_mask = min(states, key=lambda mask: (-mask.bit_count(), len(states[mask][0]), states[mask][1]))
    chosen, _ = states[best_mask]
    covered = [str(mid) for mid, bit in meds.items() if best_mask & (1 << bit)]
    return {"pharmacy_indexes": list(chosen), "covered_medication_ids": covered,
            "uncovered_medication_ids": [str(mid) for mid in medication_ids if str(mid) not in covered],
            "complete": len(covered) == len(medication_ids)}


async def search(session: AsyncSession, data) -> dict:
    meds = list(await session.scalars(select(Medicine).where(Medicine.id.in_(data.medication_ids))))
    by_id = {m.id: m for m in meds}
    if len(by_id) != len(data.medication_ids):
        from fastapi import HTTPException
        raise HTTPException(422, "Un ou plusieurs médicaments ne sont plus disponibles dans le catalogue.")

    query = select(Pharmacy, Region.name).outerjoin(Region, Region.id == Pharmacy.region_id)
    if data.region_id:
        query = query.where(Pharmacy.region_id == data.region_id)
    rows = (await session.execute(query.order_by(Pharmacy.name))).all()
    stocks = (await session.scalars(select(PharmacyStock).where(
        PharmacyStock.medicine_id.in_(data.medication_ids),
        PharmacyStock.pharmacy_id.in_([p.id for p, _ in rows]) if rows else PharmacyStock.pharmacy_id.is_(None),
    ))).all()
    stock_by = {(s.pharmacy_id, s.medicine_id): s for s in stocks}
    cutoff = now() - timedelta(hours=settings.pharmacy_stock_freshness_hours)
    result = []
    for pharmacy, region in rows:
        distance = None
        if data.latitude is not None and pharmacy.location_verified and pharmacy.latitude is not None and pharmacy.longitude is not None:
            distance = round(distance_km(data.latitude, data.longitude, pharmacy.latitude, pharmacy.longitude), 2)
            if distance > data.radius_km:
                continue
        items = []
        for medicine_id in data.medication_ids:
            stock = stock_by.get((pharmacy.id, medicine_id))
            freshness = "unknown"
            status = "unknown"
            quantity = None
            updated = None
            if stock:
                updated, quantity = stock.updated_at, stock.quantity
                fresh = bool(updated and updated >= cutoff)
                freshness = "fresh" if fresh else "stale"
                if not fresh:
                    status = "stale"
                elif stock.quantity == 0:
                    status = "out_of_stock"
                elif stock.status == "low":
                    status = "low_stock"
                else:
                    status = "available"
            items.append({"medicine_id": str(medicine_id), "medicine_name": by_id[medicine_id].name,
                          "status": status, "quantity": quantity, "updated_at": updated, "freshness": freshness})
        result.append({"id": str(pharmacy.id), "name": pharmacy.name, "address": pharmacy.address,
                       "city": pharmacy.city, "region": region, "latitude": pharmacy.latitude if pharmacy.location_verified else None,
                       "longitude": pharmacy.longitude if pharmacy.location_verified else None,
                       "distance_km": distance, "distance_method": "straight_line" if distance is not None else None,
                       "directions_url": (f"https://www.openstreetmap.org/directions?from={data.latitude}%2C{data.longitude}&to={pharmacy.latitude}%2C{pharmacy.longitude}" if distance is not None else None),
                       "medications": items})
    result.sort(key=lambda p: (p["distance_km"] is None, p["distance_km"] or 0, p["name"].casefold()))
    optimization = optimize_cover(result, data.medication_ids) if data.optimize else None
    return {"results": result, "optimization": optimization,
            "stock_freshness_hours": settings.pharmacy_stock_freshness_hours,
            "distance_method": "straight_line"}
