from dataclasses import dataclass
from hmac import compare_digest

from app.schemas.auth import AuthenticatedUser, LoginRequest, LoginResponse, UserRole


@dataclass(frozen=True)
class DevelopmentAccount:
    id: str
    password: str
    role: UserRole


# Development-only accounts. Replace this service with persistent users and
# hashed passwords before deploying MediRadar outside a local environment.
DEVELOPMENT_ACCOUNTS: dict[str, DevelopmentAccount] = {
    "admin@gmail.com": DevelopmentAccount(
        id="dev-admin",
        password="admin",
        role="admin",
    ),
    "medecin@gmail.com": DevelopmentAccount(
        id="dev-medecin",
        password="medecin",
        role="medecin",
    ),
    "pharmacie@gmail.com": DevelopmentAccount(
        id="dev-pharmacie",
        password="pharmacie",
        role="pharmacie",
    ),
    "patient@gmail.com": DevelopmentAccount(
        id="dev-patient",
        password="patient",
        role="patient",
    ),
}


def authenticate(credentials: LoginRequest) -> LoginResponse | None:
    normalized_email = credentials.email.strip().lower()
    account = DEVELOPMENT_ACCOUNTS.get(normalized_email)

    if account is None or not compare_digest(account.password, credentials.password):
        return None

    return LoginResponse(
        access_token=f"dev-{account.role}-access-token",
        token_type="bearer",
        user=AuthenticatedUser(
            id=account.id,
            email=normalized_email,
            role=account.role,
        ),
    )
