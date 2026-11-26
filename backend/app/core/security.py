from datetime import datetime, timezone
from uuid import UUID
from typing import Annotated
import jwt
from fastapi import Depends, HTTPException, Request
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pwdlib import PasswordHash
from sqlalchemy.ext.asyncio import AsyncSession
from app.config import settings
from app.db.session import get_session
from app.models.platform import User, AuthSession

passwords = PasswordHash.recommended()
bearer = HTTPBearer(auto_error=False)
Session = Annotated[AsyncSession, Depends(get_session)]
ACCESS_COOKIE = "mediradar_access"
REFRESH_COOKIE = "mediradar_refresh"

def now():
    return datetime.now(timezone.utc)

def check_origin(request: Request):
    origin = request.headers.get("origin")
    if origin and origin not in {settings.frontend_url.rstrip('/'), "http://127.0.0.1:3000"}:
        raise HTTPException(403, "Origine non autorisée.")

async def current_user(request: Request, session: Session,
                       credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer)]):
    token = credentials.credentials if credentials else request.cookies.get(ACCESS_COOKIE)
    if not token:
        raise HTTPException(401, "Connexion requise.", headers={"WWW-Authenticate": "Bearer"})
    if not credentials and request.method not in {"GET", "HEAD", "OPTIONS"}:
        check_origin(request)
        if not request.headers.get("origin"):
            raise HTTPException(403, "Origine requise pour cette action.")
    try:
        claims = jwt.decode(token, settings.jwt_secret, algorithms=["HS256"], audience="mediradar", issuer="mediradar-api", options={"require": ["exp", "iat", "sub", "sid"]})
        user_id, session_id = UUID(claims["sub"]), UUID(claims["sid"])
    except (jwt.InvalidTokenError, ValueError, KeyError, TypeError):
        raise HTTPException(401, "Session expirée. Reconnectez-vous.") from None
    login_session = await session.get(AuthSession, session_id)
    if not login_session or login_session.user_id != user_id or login_session.revoked_at or login_session.expires_at <= now():
        raise HTTPException(401, "Session expirée. Reconnectez-vous.")
    user = await session.get(User, user_id)
    if not user or not user.is_active:
        raise HTTPException(401, "Compte indisponible.")
    request.state.auth_session_id = session_id
    return user

CurrentUser = Annotated[User, Depends(current_user)]

def require_role(role: str):
    async def dependency(user: CurrentUser):
        if user.role != role:
            raise HTTPException(403, "Accès non autorisé pour ce rôle.")
        return user
    return dependency

DoctorUser = Annotated[User, Depends(require_role("doctor"))]
PharmacyUser = Annotated[User, Depends(require_role("pharmacy"))]
PatientUser = Annotated[User, Depends(require_role("patient"))]
