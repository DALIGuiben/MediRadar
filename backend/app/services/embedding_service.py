"""Lazy local CPU embeddings; indexing and query paths share the same version."""
from functools import lru_cache
from pathlib import Path
from app.config import settings

@lru_cache(maxsize=1)
def _model():
    from sentence_transformers import SentenceTransformer
    model_name = settings.rag_model_path or settings.rag_embedding_model
    return SentenceTransformer(model_name, device="cpu")

def embed_documents(texts: list[str]) -> list[list[float]]:
    vectors = _model().encode(texts, normalize_embeddings=True, convert_to_numpy=True, show_progress_bar=False)
    return [v.astype(float).tolist() for v in vectors]

async def embed_query(text: str) -> list[float]:
    from asyncio import to_thread
    return (await to_thread(embed_documents, [text]))[0]
