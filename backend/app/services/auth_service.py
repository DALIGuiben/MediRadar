from datetime import timedelta
import hashlib
import secrets
from uuid import uuid4, UUID
import jwt
from fastapi import HTTPException, Response
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from starlette.concurrency import run_in_threadpool
from app.config import settings
from app.core.security import passwords, now, ACCESS_COOKIE, REFRESH_COOKIE
from app.models.platform import User, AuthSession, Pharmacy
from app.models.doctor import Doctor, Patient, Region
from app.schemas.auth import AuthenticatedUser, LoginResponse

dummy_hash = passwords.hash(secrets.token_urlsafe(32))

def public_user(user):
    return AuthenticatedUser(id=user.id, email=user.email, role=user.role, first_name=user.first_name, last_name=user.last_name)

def digest(token):
    return hashlib.sha256(token.encode()).hexdigest()

def issue(response, user, login_session, refresh_secret):
    expires = now() + timedelta(minutes=settings.access_token_expire_minutes)
    token = jwt.encode({"sub": str(user.id), "sid": str(login_session.id), "iat": now(), "exp": expires,
        "aud": "mediradar", "iss": "mediradar-api"}, settings.jwt_secret, algorithm="HS256")
    common = dict(httponly=True, secure=settings.cookie_secure, samesite="lax", path="/")
    response.set_cookie(ACCESS_COOKIE, token, max_age=settings.access_token_expire_minutes * 60, **common)
    response.set_cookie(REFRESH_COOKIE, f"{login_session.id}.{refresh_secret}", max_age=max(0, int((login_session.expires_at-now()).total_seconds())), **common)
    response.headers["Cache-Control"] = "no-store"
    return LoginResponse(user=public_user(user))

async def login(session, data, response):
    user = await session.scalar(select(User).where(User.email == str(data.email).lower()))
    valid = await run_in_threadpool(passwords.verify, data.password, user.password_hash if user else dummy_hash)
    if not user or not valid or not user.is_active:
        raise HTTPException(401, "Adresse e-mail ou mot de passe incorrect.")
    secret = secrets.token_urlsafe(48)
    record = AuthSession(id=uuid4(), user_id=user.id, refresh_hash=digest(secret),
        expires_at=now()+timedelta(days=settings.refresh_token_expire_days if data.remember_me else 1))
    session.add(record)
    await session.commit()
    return issue(response, user, record, secret)

async def refresh(session, cookie, response):
    try:
        sid, secret = cookie.split(".", 1)
        sid = UUID(sid)
    except (AttributeError, ValueError):
        raise HTTPException(401, "Session expirée.") from None
    record = await session.scalar(select(AuthSession).where(AuthSession.id == sid).with_for_update())
    if not record or record.revoked_at or record.expires_at <= now():
        raise HTTPException(401, "Session expirée.")
    if not secrets.compare_digest(record.refresh_hash, digest(secret)):
        record.revoked_at = now()
        await session.commit()
        raise HTTPException(401, "Session révoquée.")
    user = await session.get(User, record.user_id)
    if not user or not user.is_active:
        raise HTTPException(401, "Compte indisponible.")
    secret = secrets.token_urlsafe(48)
    record.refresh_hash = digest(secret)
    await session.commit()
    return issue(response, user, record, secret)

async def register(session, data):
    profile_id = uuid4()
    code = str(profile_id)
    if data.role == "doctor":
        session.add(Doctor(id=profile_id, code=code, first_name=data.first_name, last_name=data.last_name, specialty=data.specialty, professional_id=data.professional_id))
    elif data.role == "pharmacy":
        region = await session.scalar(select(Region).where(Region.name.ilike(data.city or "")))
        session.add(Pharmacy(id=profile_id, code=code, name=data.pharmacy_name, address=data.address,
            license_number=data.license_number, city=data.city, latitude=data.latitude,
            longitude=data.longitude, region_id=region.id if region else None, location_verified=False))
    else:
        session.add(Patient(id=profile_id, code=code, first_name=data.first_name, last_name=data.last_name, date_of_birth=data.date_of_birth))
    user = User(id=uuid4(), email=str(data.email).lower(), password_hash=await run_in_threadpool(passwords.hash, data.password), role=data.role,
        first_name=data.first_name, last_name=data.last_name, **{f"{data.role}_id": profile_id})
    try:
        await session.flush()
        session.add(user)
        await session.commit()
    except IntegrityError:
        await session.rollback()
        raise HTTPException(409, "Un compte ou un identifiant professionnel existe déjà.") from None
    return public_user(user)
