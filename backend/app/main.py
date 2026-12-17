from contextlib import asynccontextmanager
import asyncio
import logging
from datetime import datetime, timezone

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.db.session import engine
from sqlalchemy.exc import SQLAlchemyError
from fastapi.responses import JSONResponse
from app.config import settings
from app.ai.community_analyzer import CommunityPostAnalyzer
from app.routers import auth, medications, doctor, pharmacy, patient, notifications, catalog, community
from app.db.session import SessionFactory
from app.services.risk_engine import recalculate_shortage_risks

logger = logging.getLogger(__name__)
RISK_JOB_INTERVAL_SECONDS = 300


async def _risk_job_loop(app):
    while True:
        app.state.risk_job_status = {**app.state.risk_job_status, "running": True, "started_at": datetime.now(timezone.utc).isoformat()}
        try:
            async with SessionFactory() as session:
                result = await recalculate_shortage_risks(session)
            app.state.risk_job_status = {
                **app.state.risk_job_status, **result,
                "running": False,
                "last_success_at": result.get("calculated_at") or app.state.risk_job_status.get("last_success_at"),
                "last_error": None,
            }
        except asyncio.CancelledError:
            raise
        except Exception as exc:
            logger.exception("Scheduled shortage risk calculation failed")
            app.state.risk_job_status = {**app.state.risk_job_status, "running": False,
                "last_error": type(exc).__name__}
        await asyncio.sleep(RISK_JOB_INTERVAL_SECONDS)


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
    app.state.risk_job_status = {"running": False, "last_success_at": None, "last_error": None}
    risk_task = asyncio.create_task(_risk_job_loop(app), name="shortage-risk-recalculation")
    yield
    risk_task.cancel()
    try:
        await risk_task
    except asyncio.CancelledError:
        pass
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
