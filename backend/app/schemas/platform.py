from datetime import datetime, date
from uuid import UUID
from typing import Literal
from pydantic import BaseModel, Field, model_validator
from app.schemas.doctor import Response, MedicineResponse

StockStatus = Literal["available", "low", "out_of_stock"]

class PharmacyLocationUpdate(BaseModel):
    address: str | None = Field(default=None, min_length=1, max_length=300)
    city: str | None = Field(default=None, max_length=120)
    latitude: float | None = Field(default=None, ge=-90, le=90)
    longitude: float | None = Field(default=None, ge=-180, le=180)

    @model_validator(mode="after")
    def coordinate_pair(self):
        if (self.latitude is None) != (self.longitude is None):
            raise ValueError("Latitude et longitude doivent être renseignées ensemble.")
        return self

class PharmacyLocationResponse(Response):
    name: str
    address: str
    city: str | None
    region: str | None
    latitude: float | None
    longitude: float | None
    location_verified: bool

class PharmacySearchRequest(BaseModel):
    medication_ids: list[UUID] = Field(min_length=1, max_length=10)
    latitude: float | None = Field(default=None, ge=-90, le=90)
    longitude: float | None = Field(default=None, ge=-180, le=180)
    region_id: UUID | None = None
    radius_km: float = Field(default=25, gt=0, le=100)
    optimize: bool = True

    @model_validator(mode="after")
    def valid_location(self):
        if (self.latitude is None) != (self.longitude is None):
            raise ValueError("Latitude et longitude doivent être renseignées ensemble.")
        if self.latitude is None and self.region_id is None:
            raise ValueError("Choisissez votre position ou une région.")
        if len(set(self.medication_ids)) != len(self.medication_ids):
            raise ValueError("La liste contient des médicaments en double.")
        return self

class StockUpdate(BaseModel):
    quantity: int = Field(ge=0, le=1000000, strict=True)
    status: StockStatus | None = None
    expected_updated_at: datetime | None = None

    @model_validator(mode="after")
    def consistent(self):
        if self.status and ((self.quantity == 0) != (self.status == "out_of_stock")):
            raise ValueError("Une rupture exige une quantité nulle ; un stock disponible doit être positif.")
        return self

class StockResponse(Response):
    medicine: MedicineResponse
    quantity: int | None
    status: StockStatus | None
    updated_at: datetime | None

class StockChangeResponse(Response):
    id: UUID
    medicine: str
    previous_quantity: int
    quantity: int
    status: StockStatus
    created_at: datetime

class AvailabilityAlert(Response):
    id: str
    medicine: str
    medicine_id: str
    region: str
    risk_score: int
    level: Literal["low", "moderate", "high", "critical"]
    updated_at: datetime
    explanation: str

class PharmacyDashboard(Response):
    name: str
    region: str | None
    in_stock: int
    low_stock: int
    out_of_stock: int
    active_alerts: int
    recent_changes: list[StockChangeResponse]

class NotificationResponse(Response):
    id: UUID
    kind: str
    title: str
    message: str
    is_read: bool
    created_at: datetime

class ReadNotification(BaseModel):
    is_read: bool = True

class PatientDashboard(Response):
    first_name: str
    last_name: str
    treatments: list[MedicineResponse]
    alerts: list[AvailabilityAlert]
    notifications: list[NotificationResponse]

class PatientProfile(Response):
    first_name: str
    last_name: str
    email: str

class PatientProfileUpdate(BaseModel):
    first_name: str = Field(min_length=1, max_length=100)
    last_name: str = Field(min_length=1, max_length=100)

class PrescriptionItemResponse(Response):
    medicine: MedicineResponse
    instructions: str

class PrescriptionResponse(Response):
    id: UUID
    code: str
    prescribed_at: date
    status: Literal["active", "completed", "cancelled"]
    items: list[PrescriptionItemResponse]

class DecisionRequest(BaseModel):
    patient_id: str = Field(min_length=1, max_length=100)
    medicine_id: str = Field(min_length=1, max_length=100)
    suggestion_id: str = Field(min_length=1, max_length=100)
    status: Literal["accepted", "rejected"]

class DecisionResponse(Response):
    id: UUID
    status: Literal["pending", "accepted", "rejected"]
    reviewed_at: datetime | None

class AlertStatusUpdate(BaseModel):
    status: Literal["active", "acknowledged", "resolved", "dismissed"]

CommunityPostType = Literal["not_found", "available", "low_stock", "other"]
ConfirmationType = Literal["same_problem", "found_available"]

class CommunityPostCreate(BaseModel):
    medicine_id: UUID | None = None
    region: str | None = Field(default=None, max_length=120)
    post_type: CommunityPostType = "other"
    text: str = Field(min_length=1, max_length=5000)

class CommunityConfirmationCreate(BaseModel):
    confirmation_type: ConfirmationType
