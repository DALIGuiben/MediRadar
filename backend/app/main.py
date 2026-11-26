from contextlib import asynccontextmanager
import logging

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.db.session import engine
from sqlalchemy.exc import SQLAlchemyError
from fastapi.responses import JSONResponse
from app.config import settings
from app.ai.community_analyzer import CommunityPostAnalyzer
from app.routers import auth, medications, doctor, pharmacy, patient, notifications, catalog, community

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    if len(settings.jwt_secret) < 32:
        raise RuntimeError("Configure JWT_SECRET with at least 32 random characters (python init_local_env.py).")
    analyzer = CommunityPostAnalyzer()
    try:
        analyzer.load()
        logger.info("Community NLP model ready (%s).", analyzer.model_version)
    except Exception as exc:
        analyzer.mark_unavailable(exc)
        logger.error("Community NLP model unavailable (%s); reports will still be accepted.", type(exc).__name__)
    app.state.community_analyzer = analyzer
    yield
    await engine.dispose()


app = FastAPI(title="MediRadar API", lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.frontend_url, "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(auth.router)
app.include_router(medications.router)
app.include_router(doctor.router)
app.include_router(pharmacy.router)
app.include_router(patient.router)
app.include_router(notifications.router)
app.include_router(catalog.router)
app.include_router(community.router)


@app.exception_handler(SQLAlchemyError)
@app.exception_handler(OSError)
@app.exception_handler(TimeoutError)
async def database_error(request, exc):
    return JSONResponse(status_code=503, content={"detail": "Database temporarily unavailable"})


@app.get("/health")
def health():
    analyzer = getattr(app.state, "community_analyzer", None)
    return {
        "status": "healthy",
        "communityNlp": "ready" if analyzer and analyzer.ready else "unavailable",
        "communityNlpModel": analyzer.model_version if analyzer and analyzer.ready else None,
    }
