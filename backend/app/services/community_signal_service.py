from uuid import UUID
from sqlalchemy import select
from app.models.doctor import Medicine, Region, ShortageSignal
from app.models.platform import CommunityPost, CommunityPostAnalysis
from app.ai.contracts import NormalizedSignal
from app.services.signal_service import store_signal


async def create_shortage_signal_from_analysis(session, analysis_id: UUID):
    """Persist a de-identified shortage signal only for an explicit NEED result.

    Medicine and region must resolve to existing records. Ambiguous or unlinked
    reports remain visible in the feed but never enter risk calculations.
    """
    analysis = await session.get(CommunityPostAnalysis, analysis_id)
    if not analysis or analysis.analysis_status != "completed" or analysis.predicted_label != "NEED":
        return None
    post = await session.get(CommunityPost, analysis.post_id)
    medicine_id = analysis.medicine_id or (post.medicine_id if post else None)
    region_name = (analysis.detected_region or (post.region if post else None))
    if not post or not medicine_id or not region_name:
        return None
    medicine = await session.get(Medicine, medicine_id)
    region = await session.scalar(select(Region).where(Region.name.ilike(region_name.strip())))
    if not medicine or not region:
        return None
    existing = await session.scalar(select(ShortageSignal).where(
        ShortageSignal.source == "community_post",
        ShortageSignal.details["post_id"].astext == str(post.id),
    ))
    if existing:
        return existing
    signal = NormalizedSignal(
        medicine_id=medicine.id, region_id=region.id, source="community_post",
        signal_type="reported_unavailable", raw_value=1,
        normalized_score=None, metadata={"post_id": str(post.id), "analysis_id": str(analysis.id)},
        detected_at=post.created_at, description="Un membre signale ne pas trouver ce médicament.",
    )
    return await store_signal(session, signal)
