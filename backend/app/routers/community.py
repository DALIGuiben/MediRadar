import asyncio
import logging
from datetime import datetime, timezone
from uuid import UUID

from fastapi import APIRouter, HTTPException, Query, Request, Response
from pydantic import ValidationError
from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from starlette.datastructures import UploadFile

from app.core.security import CurrentUser, Session
from app.config import settings
from app.ai.community_analyzer import CommunityPostAnalyzer
from app.ai.llm_service import analyze_community_text
from app.models.doctor import Medicine, Region
from app.models.platform import CommunityPost, CommunityPostAnalysis, CommunityPostPhoto, PostConfirmation, User
from app.schemas.platform import CommunityConfirmationCreate, CommunityPostCreate
from app.services.community_signal_service import create_shortage_signal_from_analysis

router = APIRouter(prefix="/api/v1/community/posts", tags=["community"])
logger = logging.getLogger(__name__)
MAX_PHOTO_BYTES = 5 * 1024 * 1024
PHOTO_SIGNATURES = {
    "image/jpeg": lambda data: data.startswith(b"\xff\xd8\xff"),
    "image/png": lambda data: data.startswith(b"\x89PNG\r\n\x1a\n"),
    "image/webp": lambda data: len(data) >= 12 and data[:4] == b"RIFF" and data[8:12] == b"WEBP",
}


def _post_query():
    same = func.count(PostConfirmation.id).filter(PostConfirmation.confirmation_type == "same_problem").label("same_problem_count")
    found = func.count(PostConfirmation.id).filter(PostConfirmation.confirmation_type == "found_available").label("found_available_count")
    has_photo = select(CommunityPostPhoto.id).where(CommunityPostPhoto.post_id == CommunityPost.id).exists().label("has_photo")
    return (select(CommunityPost, User, Medicine, CommunityPostAnalysis, has_photo, same, found)
        .join(User, User.id == CommunityPost.user_id)
        .outerjoin(Medicine, Medicine.id == CommunityPost.medicine_id)
        .outerjoin(CommunityPostAnalysis, CommunityPostAnalysis.post_id == CommunityPost.id)
        .outerjoin(PostConfirmation, PostConfirmation.post_id == CommunityPost.id)
        .where(CommunityPost.is_hidden.is_(False))
        .group_by(CommunityPost.id, User.id, Medicine.id, CommunityPostAnalysis.id))


def _serialize(row):
    post, user, medicine, analysis, has_photo, same, found = row
    return {"id": post.id, "author": {"id": user.id, "displayName": f"{user.first_name} {user.last_name[:1]}.", "role": user.role},
        "medicine": ({"id": medicine.id, "name": medicine.name} if medicine else None), "region": post.region,
        "postType": post.post_type, "text": post.text, "sameProblemCount": same, "foundAvailableCount": found,
        "createdAt": post.created_at, "isVerified": post.is_verified,
        "review": ({"decision": post.review_decision, "reviewedAt": post.reviewed_at} if post.reviewed_at else None),
        "hasPhoto": has_photo,
        "analysis": ({"label": analysis.predicted_label, "confidence": analysis.confidence,
            "modelVersion": analysis.model_version, "status": analysis.analysis_status,
            "errorCode": analysis.error_code} if analysis else None)}


@router.get("")
async def list_posts(session: Session, user: CurrentUser, medicine_id: UUID | None = None,
                     region: str | None = None, post_type: str | None = None,
                     offset: int = Query(0, ge=0), limit: int = Query(20, ge=1, le=50)):
    query = _post_query()
    if medicine_id:
        query = query.where(CommunityPost.medicine_id == medicine_id)
    if region:
        query = query.where(CommunityPost.region.ilike(f"%{region}%"))
    if post_type:
        if post_type not in {"not_found", "available", "low_stock", "other"}:
            raise HTTPException(422, "Type de signalement invalide.")
        query = query.where(CommunityPost.post_type == post_type)
    rows = (await session.execute(query.order_by(CommunityPost.created_at.desc(), CommunityPost.id).offset(offset).limit(limit))).all()
    return [_serialize(row) for row in rows]


@router.post("", status_code=201)
async def create_post(data: CommunityPostCreate, request: Request, session: Session, user: CurrentUser):
    return await _save_post(data, request, session, user)


async def _save_post(data: CommunityPostCreate, request: Request, session: Session, user: User,
                     photo_bytes: bytes | None = None, photo_mime: str | None = None):
    if data.medicine_id and not await session.get(Medicine, data.medicine_id):
        raise HTTPException(404, "Médicament introuvable.")
    if not data.text.strip():
        raise HTTPException(422, "Le message ne peut pas être vide.")
    row = CommunityPost(user_id=user.id, medicine_id=data.medicine_id, region=data.region, post_type=data.post_type, text=data.text)
    session.add(row)
    await session.flush()
    if photo_bytes is not None and photo_mime is not None:
        session.add(CommunityPostPhoto(post_id=row.id, content_type=photo_mime, data=photo_bytes))
    analysis = CommunityPostAnalysis(post_id=row.id, medicine_id=data.medicine_id, analysis_status="pending")
    session.add(analysis)
    await session.commit()
    await session.refresh(row)

    analyzer = getattr(request.app.state, "community_analyzer", None) or CommunityPostAnalyzer()
    model_version = analyzer.model_version
    try:
        prediction = await asyncio.to_thread(analyzer.analyze, data.text)
        if prediction["status"] != "completed":
            extracted = await analyze_community_text(data.text)
            if extracted:
                analysis.extraction_data = extracted.model_dump()
                entity_conflict = False
                extracted_medicine = None
                if extracted.medicine_mention:
                    matches = list(await session.scalars(select(Medicine).where(
                        func.lower(Medicine.name) == extracted.medicine_mention.strip().casefold()
                    ).limit(2)))
                    extracted_medicine = matches[0] if len(matches) == 1 else None
                    if analysis.medicine_id:
                        entity_conflict = extracted_medicine is None or extracted_medicine.id != analysis.medicine_id
                    elif extracted_medicine:
                        analysis.medicine_id = extracted_medicine.id
                    else:
                        entity_conflict = True
                extracted_region = None
                if extracted.region_mention:
                    matches = list(await session.scalars(select(Region).where(
                        func.lower(Region.name) == extracted.region_mention.strip().casefold()
                    ).limit(2)))
                    extracted_region = matches[0] if len(matches) == 1 else None
                    if data.region:
                        selected_region = await session.scalar(select(Region).where(
                            func.lower(Region.name) == data.region.strip().casefold()))
                        entity_conflict = entity_conflict or extracted_region is None or selected_region is None or extracted_region.id != selected_region.id
                    elif extracted_region:
                        analysis.detected_region = extracted_region.name
                        row.region = extracted_region.name
                    else:
                        entity_conflict = True
                prediction["label"] = extracted.intent if extracted.intent != "UNCERTAIN" else None
                needs_review = extracted.requires_review or entity_conflict or not prediction["label"]
                prediction["status"] = "requires_review" if needs_review else "completed"
                prediction["error_code"] = ("entity_conflict" if entity_conflict else
                    "llm_requires_review" if extracted.requires_review else "llm_uncertain" if not prediction["label"] else None)
                prediction["model_version"] = f"groq:{settings.llm_model}"
        analysis.predicted_label = prediction["label"]
        analysis.confidence = prediction["confidence"]
        analysis.model_version = prediction["model_version"]
        analysis.analysis_status = prediction["status"]
        analysis.error_code = prediction["error_code"]
        analysis.processed_at = datetime.now(timezone.utc)
        await session.commit()
        try:
            await create_shortage_signal_from_analysis(session, analysis.id)
            await session.commit()
        except Exception as signal_exc:
            await session.rollback()
            logger.error("Community signal conversion failed (%s).", type(signal_exc).__name__)
    except Exception as exc:
        # The post and pending analysis were committed before inference. A
        # failed model call has no database changes to roll back here; keep the
        # session transaction intact so the failure state can be persisted.
        logger.error("Community NLP inference failed (%s).", type(exc).__name__)
        try:
            analysis.analysis_status = "failed"
            analysis.model_version = model_version
            analysis.error_code = "inference_failed"
            analysis.processed_at = datetime.now(timezone.utc)
            await session.commit()
        except Exception as persist_exc:
            await session.rollback()
            logger.error("Could not persist community NLP failure state (%s).", type(persist_exc).__name__)
    result = await session.execute(_post_query().where(CommunityPost.id == row.id))
    return _serialize(result.one())


@router.post("/with-photo", status_code=201)
async def create_post_with_photo(request: Request, session: Session, user: CurrentUser):
    if not request.headers.get("content-type", "").startswith("multipart/form-data"):
        raise HTTPException(415, "Envoyez un formulaire contenant une photo.")
    content_length = request.headers.get("content-length")
    if content_length and content_length.isdigit() and int(content_length) > MAX_PHOTO_BYTES + 128 * 1024:
        raise HTTPException(413, "La photo doit faire 5 Mo maximum.")
    try:
        form = await request.form(max_files=1, max_fields=8)
        data = CommunityPostCreate.model_validate({"text": form.get("text", ""), "post_type": "other"})
    except (ValidationError, ValueError):
        raise HTTPException(422, "Verifiez le texte du signalement.") from None
    photo = form.get("photo")
    if not isinstance(photo, UploadFile):
        raise HTTPException(422, "Selectionnez une photo a publier.")
    mime = (photo.content_type or "").lower()
    if mime not in PHOTO_SIGNATURES:
        raise HTTPException(415, "Ajoutez une photo JPG, PNG ou WebP.")
    photo_bytes = await photo.read(MAX_PHOTO_BYTES + 1)
    if len(photo_bytes) > MAX_PHOTO_BYTES:
        raise HTTPException(413, "La photo doit faire 5 Mo maximum.")
    if not PHOTO_SIGNATURES[mime](photo_bytes):
        raise HTTPException(415, "Le format image ne correspond pas au type de fichier.")
    return await _save_post(data, request, session, user, photo_bytes, mime)


@router.get("/{post_id}/photo")
async def get_post_photo(post_id: UUID, session: Session, user: CurrentUser):
    result = await session.execute(
        select(CommunityPostPhoto.content_type, CommunityPostPhoto.data)
        .join(CommunityPost, CommunityPost.id == CommunityPostPhoto.post_id)
        .where(CommunityPost.id == post_id, CommunityPost.is_hidden.is_(False))
    )
    photo = result.first()
    if not photo:
        raise HTTPException(404, "Photo introuvable.")
    return Response(
        content=photo.data,
        media_type=photo.content_type,
        headers={"Cache-Control": "private, no-store", "X-Content-Type-Options": "nosniff"},
    )


@router.get("/{post_id}")
async def get_post(post_id: UUID, session: Session, user: CurrentUser):
    result = await session.execute(_post_query().where(CommunityPost.id == post_id))
    row = result.first()
    if not row:
        raise HTTPException(404, "Signalement introuvable.")
    return _serialize(row)


@router.post("/{post_id}/confirmations", status_code=201)
async def add_confirmation(post_id: UUID, data: CommunityConfirmationCreate, session: Session, user: CurrentUser):
    post = await session.get(CommunityPost, post_id)
    if not post or post.is_hidden:
        raise HTTPException(404, "Signalement introuvable.")
    row = PostConfirmation(post_id=post_id, user_id=user.id, confirmation_type=data.confirmation_type)
    session.add(row)
    try:
        await session.commit()
    except IntegrityError:
        await session.rollback()
        raise HTTPException(409, "Vous avez déjà ajouté cette confirmation.") from None
    return {"confirmationType": row.confirmation_type}


@router.delete("/{post_id}/confirmations/{confirmation_type}", status_code=204)
async def remove_confirmation(post_id: UUID, confirmation_type: str, session: Session, user: CurrentUser):
    if confirmation_type not in {"same_problem", "found_available"}:
        raise HTTPException(422, "Type de confirmation invalide.")
    row = await session.scalar(select(PostConfirmation).where(PostConfirmation.post_id == post_id,
        PostConfirmation.user_id == user.id, PostConfirmation.confirmation_type == confirmation_type))
    if row:
        await session.delete(row)
        await session.commit()
