"""Grounded copilot retrieval. Operational evidence always comes from live SQL."""
import logging
import re
from sqlalchemy import select, or_
from sqlalchemy.ext.asyncio import AsyncSession
from app.config import settings
from app.models.doctor import DoctorRegion, Medicine, Region, ShortageAlert, ShortageRiskAssessment
from app.models.knowledge import KnowledgeChunk, KnowledgeDocument
from app.schemas.copilot import CopilotAsk, CopilotResponse, CopilotSource
from app.ai.llm_service import generate_copilot_answer

logger = logging.getLogger(__name__)

async def ask(session: AsyncSession, doctor_id, request: CopilotAsk) -> CopilotResponse:
    # Resolve only names/codes the doctor has authority to view; client IDs are never trusted.
    medicine = None
    if request.medicine:
        medicine_term = request.medicine.strip()
        medicine = await session.scalar(select(Medicine).where(or_(Medicine.name.ilike(f"%{medicine_term[:100]}%"), Medicine.active_ingredient.ilike(f"%{medicine_term[:100]}%"), Medicine.code == medicine_term)).order_by(Medicine.name).limit(1))
    if medicine is None:
        # The catalogue is bounded and public terminology; scan only medicine labels, never patient data.
        labels = list(await session.scalars(select(Medicine).order_by(Medicine.name).limit(2000)))
        question_folded = request.question.casefold()
        matches = [item for item in labels if (item.name.strip() and item.name.casefold() in question_folded) or (len(item.active_ingredient.strip()) >= 3 and item.active_ingredient.casefold() in question_folded)]
        medicine = max(matches, key=lambda item: max(len(item.name), len(item.active_ingredient))) if matches else None
    region_term = request.region
    allowed_regions = list(await session.scalars(select(Region).join(DoctorRegion, DoctorRegion.region_id == Region.id).where(DoctorRegion.doctor_id == doctor_id)))
    mentioned = [item for item in allowed_regions if re.search(rf"(?<!\w){re.escape(item.name)}(?!\w)", request.question, re.IGNORECASE)]
    if len(mentioned) == 1:
        region_term = mentioned[0].name
    if region_term:
        region = next((item for item in allowed_regions if item.name.casefold() == region_term.casefold()), None)
    else:
        region = sorted(allowed_regions, key=lambda item: item.name)[0] if allowed_regions else None
    operational = []
    if medicine and region:
        assessment = await session.scalar(select(ShortageRiskAssessment).where(ShortageRiskAssessment.medicine_id == medicine.id, ShortageRiskAssessment.region_id == region.id))
        if assessment:
            op_id = f"risk:{assessment.id}"
            operational.append(CopilotSource(id=op_id, kind="assessment", title=f"Évaluation MediRadar — {medicine.name}, {region.name}", excerpt=(f"Statut: {assessment.status}; score: {assessment.risk_score}; niveau: {assessment.level}; calculée le {assessment.calculated_at.isoformat()}. Indicateurs: {assessment.evidence}. Explications: {assessment.explanation}"[:3000]), assessed_at=assessment.calculated_at))
        alert = await session.scalar(select(ShortageAlert).where(ShortageAlert.medicine_id == medicine.id, ShortageAlert.region_id == region.id).order_by(ShortageAlert.detected_at.desc()).limit(1))
        if alert:
            operational.append(CopilotSource(id=f"alert:{alert.id}", kind="availability", title=f"Signaux observés — {medicine.name}, {region.name}", excerpt=f"Alerte {alert.status}; pharmacies concernées: {alert.affected_pharmacies}, stock faible: {alert.low_stock_pharmacies}, disponibilité rapportée: {alert.available_pharmacies}, évolution des prescriptions: {alert.prescription_increase}; observée le {alert.detected_at.isoformat()}. Ce sont des signaux agrégés, pas une confirmation de rupture.", assessed_at=alert.detected_at))

    documents = []
    if settings.rag_enabled:
        try:
            from app.services.embedding_service import embed_query
            vector = await embed_query(request.question)
            rows = (await session.execute(select(KnowledgeChunk, KnowledgeDocument, (1 - KnowledgeChunk.embedding.cosine_distance(vector)).label("similarity"))
                .join(KnowledgeDocument, KnowledgeDocument.id == KnowledgeChunk.document_id)
                .where(KnowledgeDocument.review_status == "approved", KnowledgeDocument.visibility.in_(("doctor", "public")), KnowledgeChunk.embedding_model_version == settings.rag_embedding_version)
                .order_by(KnowledgeChunk.embedding.cosine_distance(vector)).limit(settings.rag_top_k))).all()
            seen = set()
            for chunk, doc, similarity in rows:
                if doc.id in seen or similarity < settings.rag_min_similarity: continue
                seen.add(doc.id)
                documents.append(CopilotSource(id=f"doc:{doc.id}:{chunk.chunk_index}", kind="document", title=doc.title, excerpt=chunk.content[:2500], source_url=doc.source_url, organization=doc.organization, publication_date=doc.publication_date, similarity=float(similarity)))
        except Exception as exc:
            logger.warning("Copilot document retrieval unavailable (%s).", type(exc).__name__)

    sources = operational + documents
    context = {"medicine": medicine.name if medicine else request.medicine, "region": region.name if region else request.region}
    if not sources:
        return CopilotResponse(answer=None, available=False, reason="Aucune donnée opérationnelle autorisée ou source documentaire approuvée n’a été trouvée. Précisez le médicament et une région suivie.", conversation_context=context)
    result = await generate_copilot_answer(request.question, sources)
    if result is None:
        return CopilotResponse(answer=None, available=False, reason="Le service de génération Groq est désactivé ou indisponible. Les éléments de preuve restent consultables ci-dessous.", sources=sources, conversation_context=context)
    valid = {source.id for source in sources}
    citations = list(dict.fromkeys(c for c in result.citations if c in valid))
    if not citations or len(citations) != len(result.citations):
        return CopilotResponse(answer=None, available=False, reason="La réponse générée n’a pas passé la validation des citations. Consultez directement les éléments de preuve.", sources=sources, conversation_context=context)
    return CopilotResponse(answer=result.answer, available=True, citations=citations, sources=sources, conversation_context=context)
