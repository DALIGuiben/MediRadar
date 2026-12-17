from collections import defaultdict, deque
import secrets
from time import monotonic
from fastapi import APIRouter, HTTPException, Request, Response
from sqlalchemy import select
from app.config import settings
from app.core.security import Session, CurrentUser, check_origin, now, ACCESS_COOKIE, REFRESH_COOKIE
from app.models.platform import AuthSession
from app.schemas.auth import LoginRequest, LoginResponse, RegistrationRequest, AuthenticatedUser
from app.services import auth_service

router = APIRouter(prefix="/api/v1/auth", tags=["authentication"])
attempts = defaultdict(deque)

def throttle(request: Request, key: str):
    timestamp = monotonic()
    for stored in list(attempts):
        if not attempts[stored] or attempts[stored][-1] < timestamp - 60:
            del attempts[stored]
    key = f"{request.client.host if request.client else 'unknown'}:{key}"
    bucket = attempts[key]
    while bucket and bucket[0] < timestamp - 60:
        bucket.popleft()
    if len(bucket) >= 10:
        raise HTTPException(429, "Trop de tentatives. Réessayez dans une minute.", headers={"Retry-After": "60"})
    bucket.append(timestamp)

@router.post("/login", response_model=LoginResponse)
async def login(data: LoginRequest, request: Request, response: Response, session: Session):
    check_origin(request)
    throttle(request, str(data.email).lower())
    return await auth_service.login(session, data, response)

@router.post("/register", response_model=AuthenticatedUser, status_code=201)
async def register(data: RegistrationRequest, request: Request, session: Session):
    if not settings.enable_registration:
        raise HTTPException(403, "Les inscriptions sont fermées.")
    check_origin(request)
    throttle(request, "registration")
    return await auth_service.register(session, data)

@router.get("/me", response_model=AuthenticatedUser)
async def me(user: CurrentUser):
    return auth_service.public_user(user)

@router.post("/refresh", response_model=LoginResponse)
async def refresh(request: Request, response: Response, session: Session):
    check_origin(request)
    if not request.headers.get("origin"):
        raise HTTPException(403, "Origine requise.")
    return await auth_service.refresh(session, request.cookies.get(REFRESH_COOKIE), response)

@router.post("/logout", status_code=204)
async def logout(request: Request, response: Response, session: Session):
    check_origin(request)
    if not request.headers.get("origin"):
        raise HTTPException(403, "Origine requise.")
    cookie = request.cookies.get(REFRESH_COOKIE)
    if cookie:
        try:
            from uuid import UUID
            sid, secret = cookie.split(".", 1)
            record = await session.scalar(select(AuthSession).where(AuthSession.id == UUID(sid)).with_for_update())
            if record and secrets.compare_digest(auth_service.digest(secret), record.refresh_hash):
                record.revoked_at = now()
                await session.commit()
        except ValueError:
            pass
    for name in (ACCESS_COOKIE, REFRESH_COOKIE):
        response.delete_cookie(name, path="/", secure=settings.cookie_secure, httponly=True, samesite="lax")
