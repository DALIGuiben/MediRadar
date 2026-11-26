"""Typed boundaries only. No model, ranking, clinical inference or prediction."""
from datetime import datetime
from uuid import UUID
from typing import Literal
from pydantic import BaseModel, Field

class PublicSignalInput(BaseModel):
    text: str
    source: str
    timestamp: datetime
    region_id: UUID

class NormalizedSignal(BaseModel):
    medicine_id: UUID
    region_id: UUID
    source: str = Field(min_length=1, max_length=100)
    signal_type: str = Field(min_length=1, max_length=100)
    raw_value: float = Field(allow_inf_nan=False)
    normalized_score: float | None = Field(default=None, ge=0, le=1)
    metadata: dict = Field(default_factory=dict)
    detected_at: datetime
    description: str = Field(min_length=1, max_length=2000)

class PublicSignalOutput(BaseModel):
    medicine_mentions: list[str]
    signals: list[NormalizedSignal]
    confidence: float | None = Field(default=None, ge=0, le=1)
    availability_information: str | None = None

class RiskInput(BaseModel):
    medicine_id: UUID
    region_id: UUID
    pharmacy_signals: list[NormalizedSignal]
    prescription_signals: list[NormalizedSignal]
    public_signals: list[NormalizedSignal]
    historical_signals: list[NormalizedSignal]

class RiskOutput(BaseModel):
    risk_score: int = Field(ge=0, le=100)
    level: Literal["low", "moderate", "high", "critical"]
    explanation: list[str]

class SubstitutionInput(BaseModel):
    medicine_id: UUID
    patient_id: UUID
    allergies: list[str]
    conditions: list[str]
    active_treatment_ids: list[UUID]
    available_alternative_ids: list[UUID]

class Candidate(BaseModel):
    medicine_id: UUID
    reason: str
    warnings: list[str]
    confidence: float | None = Field(default=None, ge=0, le=1)

class SubstitutionOutput(BaseModel):
    alternatives: list[Candidate]
