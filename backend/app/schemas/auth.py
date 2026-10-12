from typing import Literal

from pydantic import BaseModel


UserRole = Literal["admin", "medecin", "pharmacie", "patient"]


class LoginRequest(BaseModel):
    email: str
    password: str


class AuthenticatedUser(BaseModel):
    id: str
    email: str
    role: UserRole


class LoginResponse(BaseModel):
    access_token: str
    token_type: str
    user: AuthenticatedUser
