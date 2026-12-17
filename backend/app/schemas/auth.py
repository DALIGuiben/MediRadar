from typing import Literal
from uuid import UUID
from datetime import date
from pydantic import BaseModel, EmailStr, Field, model_validator


UserRole = Literal["doctor", "pharmacy", "patient"]


class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=1, max_length=128)
    remember_me: bool = False


class AuthenticatedUser(BaseModel):
    id: UUID
    email: str
    role: UserRole
    first_name: str
    last_name: str


class LoginResponse(BaseModel):
    user: AuthenticatedUser

class RegistrationRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=12, max_length=128)
    role: UserRole
    first_name: str = Field(min_length=1, max_length=100)
    last_name: str = Field(min_length=1, max_length=100)
    specialty: str | None = Field(default=None, max_length=200)
    professional_id: str | None = Field(default=None, max_length=100)
    pharmacy_name: str | None = Field(default=None, max_length=200)
    license_number: str | None = Field(default=None, max_length=100)
    address: str | None = Field(default=None, max_length=500)
    city: str | None = Field(default=None, max_length=120)
    latitude: float | None = Field(default=None, ge=-90, le=90)
    longitude: float | None = Field(default=None, ge=-180, le=180)
    date_of_birth: date | None = None

    @model_validator(mode="after")
    def profile_fields(self):
        required = (self.specialty, self.professional_id) if self.role == "doctor" else (self.pharmacy_name, self.license_number, self.address) if self.role == "pharmacy" else ()
        if any(not value or not value.strip() for value in required):
            raise ValueError("Informations professionnelles requises.")
        if self.role == "pharmacy" and (self.latitude is None or self.longitude is None):
            raise ValueError("Choisissez la position exacte de la pharmacie sur la carte.")
        if (self.latitude is None) != (self.longitude is None):
            raise ValueError("La latitude et la longitude doivent être fournies ensemble.")
        if self.date_of_birth and self.date_of_birth > date.today():
            raise ValueError("Date de naissance invalide.")
        return self
