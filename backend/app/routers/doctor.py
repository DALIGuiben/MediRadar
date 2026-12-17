from typing import Annotated
from fastapi import APIRouter, Depends, HTTPException, Query
from datetime import datetime, timezone
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.session import get_session
from app.schemas.doctor import AlertResponse, AlternativeResponse, DashboardResponse, DoctorContext, MedicineResponse, PatientResponse
from app.services.doctor_service import DoctorService
from app.core.security import DoctorUser
from app.schemas.platform import PrescriptionResponse, DecisionRequest, DecisionResponse, AlertStatusUpdate
from app.services import portal_service
from app.services.signal_service import set_alert_status
from app.schemas.copilot import CopilotAsk, CopilotResponse
from app.services.copilot_service import ask as ask_copilot
from app.models.platform import CommunityPost, CommunityPostAnalysis
from sqlalchemy import select
from uuid import UUID
from app.models.doctor import DoctorRegion, Region
from sqlalchemy import func

router = APIRouter(prefix="/api/v1/doctor", tags=["doctor"])
Session = Annotated[AsyncSession, Depends(get_session)]

@router.post("/copilot/ask", response_model=CopilotResponse)
async def copilot_ask(data: CopilotAsk, session: Session, user: DoctorUser):
    return await ask_copilot(session, user.doctor_id, data)

@router.get("/copilot/status")
async def copilot_status(user: DoctorUser):
    from app.config import settings
    return {"enabled": settings.rag_enabled, "generation_configured": settings.rag_llm_enabled and bool(settings.groq_api_key.strip()), "embedding_model": settings.rag_embedding_model if settings.rag_enabled else None}

@router.get("/risk-jobs/status")
async def risk_job_status(user: DoctorUser):
    from app.main import app
    return app.state.risk_job_status

@router.get("/community/review-queue")
async def community_review_queue(session: Session, user: DoctorUser, limit: int = Query(50, ge=1, le=100)):
    doctor_region_names = list(await session.scalars(select(Region.name).join(DoctorRegion, DoctorRegion.region_id == Region.id).where(DoctorRegion.doctor_id == user.doctor_id)))
    if not doctor_region_names:
        return []
    rows = (await session.execute(select(CommunityPost, CommunityPostAnalysis)
        .join(CommunityPostAnalysis, CommunityPostAnalysis.post_id == CommunityPost.id)
        .where(CommunityPostAnalysis.analysis_status == "requires_review",
               CommunityPost.is_hidden.is_(False),
               func.lower(func.coalesce(CommunityPostAnalysis.detected_region, CommunityPost.region)).in_([name.casefold() for name in doctor_region_names]))
        .order_by(CommunityPost.created_at.desc()).limit(limit))).all()
    return [{"id": str(post.id), "text": post.text, "region": analysis.detected_region or post.region,
        "post_type": post.post_type, "created_at": post.created_at,
        "model_version": analysis.model_version, "predicted_label": analysis.predicted_label,
        "confidence": analysis.confidence, "reason": (analysis.extraction_data or {}).get("reason"),
        "can_confirm": bool(analysis.medicine_id or post.medicine_id) and bool(analysis.detected_region or post.region)}
        for post, analysis in rows]

@router.post("/community/{post_id}/review")
async def review_community_post(post_id: UUID, decision: str, session: Session, user: DoctorUser):
    if decision not in {"confirm_need", "reject"}:
        raise HTTPException(422, "Decision must be confirm_need or reject.")
    row = await session.scalar(select(CommunityPost).where(CommunityPost.id == post_id).with_for_update())
    analysis = await session.scalar(select(CommunityPostAnalysis).where(CommunityPostAnalysis.post_id == post_id).with_for_update())
    if not row or not analysis or analysis.analysis_status != "requires_review":
        raise HTTPException(404, "Reviewable community report not found.")
    authorized_regions = set(name.casefold() for name in await session.scalars(select(Region.name).join(DoctorRegion, DoctorRegion.region_id == Region.id).where(DoctorRegion.doctor_id == user.doctor_id)))
    if not authorized_regions or (analysis.detected_region or row.region or "").casefold() not in authorized_regions:
        raise HTTPException(404, "Reviewable community report not found.")
    if decision == "confirm_need" and (not analysis.medicine_id or not (analysis.detected_region or row.region)):
        raise HTTPException(422, "Resolve the medicine and region before confirming this report.")
    row.is_verified = decision == "confirm_need"
    row.reviewed_by_user_id = user.id
    row.reviewed_at = datetime.now(timezone.utc)
    row.review_decision = decision
    analysis.analysis_status = "completed" if row.is_verified else "failed"
    analysis.predicted_label = "NEED" if row.is_verified else None
    analysis.error_code = None if row.is_verified else "doctor_rejected"
    analysis.processed_at = datetime.now(timezone.utc)
    if row.is_verified:
        from app.services.community_signal_service import create_shortage_signal_from_analysis
        try:
            await session.flush()
            await create_shortage_signal_from_analysis(session, analysis.id)
            await session.commit()
        except Exception:
            await session.rollback()
            raise HTTPException(503, "Could not save the review and its shortage signal; retry.") from None
    else:
        await session.commit()
    return {"id": str(post_id), "verified": row.is_verified, "analysis_status": analysis.analysis_status}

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
