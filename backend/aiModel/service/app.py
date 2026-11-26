"""Optional diagnostic HTTP wrapper around MediRadar's shared NLP analyzer.

Production Community inference runs in the main FastAPI application. This
wrapper exists only for isolated model diagnostics and reuses the same loader.
"""
from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from app.ai.community_analyzer import CommunityPostAnalyzer


@asynccontextmanager
async def lifespan(app: FastAPI):
    analyzer = CommunityPostAnalyzer()
    analyzer.load()
    app.state.analyzer = analyzer
    yield
    app.state.analyzer = None


app = FastAPI(title="MediRadar NLP diagnostic API", lifespan=lifespan)


class PredictRequest(BaseModel):
    text: str = Field(min_length=1, max_length=5000)


class BatchRequest(BaseModel):
    texts: list[str] = Field(min_length=1, max_length=32)


@app.post("/predict")
def predict(request: PredictRequest):
    if not request.text.strip():
        raise HTTPException(422, "Text must not be blank")
    return app.state.analyzer.analyze(request.text)


@app.post("/predict/batch")
def predict_batch(request: BatchRequest):
    if any(not text.strip() or len(text) > 5000 for text in request.texts):
        raise HTTPException(422, "Each text must have 1 to 5000 nonblank characters")
    return {"predictions": [app.state.analyzer.analyze(text) for text in request.texts]}


@app.get("/health")
def health():
    analyzer = getattr(app.state, "analyzer", None)
    return {"status": "ready" if analyzer and analyzer.ready else "unavailable"}
