from fastapi import APIRouter, HTTPException, Request
import httpx
from sqlalchemy import select, func
from app.core.security import Session, PatientUser
from app.models.doctor import Patient, Medicine
from app.schemas.doctor import MedicineResponse
from app.schemas.platform import PatientDashboard, AvailabilityAlert, PatientProfile, PatientProfileUpdate, PharmacySearchRequest
from app.config import settings
from app.models.doctor import Region
from app.services.pharmacy_finder import search as pharmacy_search
from app.services import portal_service as service
from app.services.prescription_service import active_treatments

router = APIRouter(prefix="/api/v1/patient", tags=["patient"])

@router.get("/ocr/health")
async def ocr_health(user: PatientUser):
    try:
        async with httpx.AsyncClient(timeout=3) as client:
            response = await client.get(f"{settings.ocr_worker_url.rstrip('/')}/health")
        return response.json()
    except (httpx.HTTPError, ValueError):
        return {"status": "unavailable", "engine": "PaddleOCR"}

@router.post("/prescriptions/ocr")
async def scan_prescription(request: Request, user: PatientUser, session: Session):
    """OCR only in memory; no image or recognized text is persisted or logged."""
    limit = settings.prescription_max_upload_mb * 1024 * 1024
    body = bytearray()
    async for chunk in request.stream():
        if len(body) + len(chunk) > limit:
            raise HTTPException(413, f"Le fichier dépasse {settings.prescription_max_upload_mb} Mo.")
        body.extend(chunk)
    content = bytes(body)
    if not (content.startswith(b"%PDF-") or content.startswith(b"\x89PNG\r\n\x1a\n") or content.startswith(b"\xff\xd8\xff")):
        raise HTTPException(415, "Choisissez une image PNG/JPEG ou un PDF valide.")
    if not settings.ocr_worker_token:
        raise HTTPException(503, "Le worker OCR local n'est pas configuré.")
    try:
        async with httpx.AsyncClient(timeout=httpx.Timeout(170, connect=3)) as client:
            response = await client.post(f"{settings.ocr_worker_url.rstrip('/')}/ocr",
                headers={"X-OCR-Worker-Token": settings.ocr_worker_token,
                         "X-OCR-Max-Pages": str(settings.prescription_max_pages),
                         "Content-Type": "application/octet-stream"},
                content=content)
    except httpx.TimeoutException:
        raise HTTPException(504, "Le traitement OCR a dépassé le délai autorisé.") from None
    except httpx.HTTPError:
        raise HTTPException(503, "Le service OCR local est indisponible.") from None
    if response.status_code >= 400:
        try:
            detail = response.json().get("detail", "OCR local indisponible.")
        except ValueError:
            detail = "OCR local indisponible."
        raise HTTPException(response.status_code, detail)
    result = response.json()
    # Conservative local exact-name matching only. This is a suggestion list, never confirmation.
    text_lines = [line.strip() for line in result.get("raw_text", "").splitlines() if len(line.strip()) >= 3]
    candidates = []
    for line in text_lines[:60]:
        normalized = " ".join(line.casefold().split())
        rows = await session.scalars(select(Medicine).where(
            func.strpos(normalized, func.lower(Medicine.name)) > 0
        ).order_by(func.length(Medicine.name).desc()).limit(5))
        found = [service.medicine_response(m).model_dump(by_alias=True) for m in rows]
        if found:
            candidates.append({"source_text": line, "matches": found, "requires_confirmation": True})
    result["medication_candidates"] = candidates
    result["requires_confirmation"] = True
    return result

@router.post("/pharmacies/search")
async def find_pharmacies(data: PharmacySearchRequest, session: Session, user: PatientUser):
    if data.radius_km > settings.pharmacy_search_max_radius_km:
        raise HTTPException(422, f"Le rayon maximal est {settings.pharmacy_search_max_radius_km} km.")
    return await pharmacy_search(session, data)

@router.get("/regions")
async def list_regions(session: Session, user: PatientUser):
    rows = await session.scalars(select(Region).order_by(Region.name))
    return [{"id": str(row.id), "name": row.name} for row in rows]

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
