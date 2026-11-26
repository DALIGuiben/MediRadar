from datetime import datetime
from uuid import UUID
from typing import Literal
from pydantic import BaseModel, ConfigDict, Field
from pydantic.alias_generators import to_camel

class Response(BaseModel):
    model_config = ConfigDict(alias_generator=to_camel, populate_by_name=True)

class MedicineResponse(Response):
    id: str
    uuid: UUID
    name: str
    active_ingredient: str
    dosage: str
    form: str
    therapeutic_class: str
    rxnorm_rxcui: str | None = None
    rxnorm_tty: Literal["SCD", "SBD"] | None = None
    rxnorm_source: str | None = None
    rxnorm_release: str | None = None

class RiskPoint(Response):
    date: str
    score: int = Field(ge=0, le=100)

class Signal(Response):
    title: str
    description: str

class AlertResponse(Response):
    id: str
    medicine_id: str
    medicine: str
    active_ingredient: str
    region: str
    risk_score: int = Field(ge=0, le=100)
    level: Literal["low", "moderate", "high", "critical"]
    stock_status: str
    affected_pharmacies: int
    low_stock_pharmacies: int
    available_pharmacies: int
    prescription_increase: int
    detected_at: datetime
    updated_at: datetime
    history: list[RiskPoint]
    signals: list[Signal]
    status: Literal["candidate", "active", "acknowledged", "resolved", "dismissed"]
    evidence: dict | None = None
    explanation: list[str] = Field(default_factory=list)
    llm_explanation: dict[str, str] | None = None
    llm_model: str | None = None
    policy_version: str | None = None

class Treatment(Response):
    medicine_id: str
    name: str

class PatientEvent(Response):
    date: datetime
    description: str

class PatientResponse(Response):
    id: str
    first_name: str
    last_name: str
    age: int | None
    allergies: list[str]
    conditions: list[str]
    active_treatments: list[Treatment]
    history: list[PatientEvent]

class ActivityResponse(PatientEvent):
    id: str
    href: str

class WarningResponse(Response):
    severity: Literal["info", "warning", "critical"]
    message: str

class AlternativeResponse(Response):
    id: str
    name: str
    active_ingredient: str
    therapeutic_class: str
    reason: str
    availability: str
    status: str
    blocked: bool
    warnings: list[WarningResponse]
    decision_status: Literal["pending", "accepted", "rejected"] = "pending"

class DoctorContext(Response):
    first_name: str
    last_name: str
    specialty: str
    reference_region: str
    regions: list[str]
    critical_alerts: int
    data_updated_at: datetime | None

class DashboardResponse(Response):
    doctor: DoctorContext
    alerts: list[AlertResponse]
    activities: list[ActivityResponse]
    monitored: int
    affected_patients: int
    proposed_alternatives: int
