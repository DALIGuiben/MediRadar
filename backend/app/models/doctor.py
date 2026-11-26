from datetime import date, datetime
from uuid import UUID

from sqlalchemy import CheckConstraint, DateTime, ForeignKey, Index, String, UniqueConstraint, JSON, text
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy.dialects.postgresql import JSONB

from app.db.base import Base, SCHEMA


def fk(table: str):
    return ForeignKey(f"{SCHEMA}.{table}.id", ondelete="CASCADE")


class Region(Base):
    __tablename__ = "regions"
    name: Mapped[str] = mapped_column(unique=True)


class Doctor(Base):
    __tablename__ = "doctors"
    code: Mapped[str] = mapped_column(unique=True)
    first_name: Mapped[str]
    last_name: Mapped[str]
    specialty: Mapped[str]
    reference_region_id: Mapped[UUID | None] = mapped_column(ForeignKey(f"{SCHEMA}.regions.id"), index=True)
    professional_id: Mapped[str | None] = mapped_column(unique=True)


class DoctorRegion(Base):
    __tablename__ = "doctor_regions"
    __table_args__ = (UniqueConstraint("doctor_id", "region_id"),)
    doctor_id: Mapped[UUID] = mapped_column(fk("doctors"), index=True)
    region_id: Mapped[UUID] = mapped_column(fk("regions"), index=True)


class Medicine(Base):
    __tablename__ = "medicines"
    __table_args__ = (
        Index("ix_medicines_name_lower_prefix", text("lower(name) text_pattern_ops")),
        Index("ix_medicines_ingredient_lower_prefix", text("lower(active_ingredient) text_pattern_ops")),
    )
    code: Mapped[str] = mapped_column(unique=True)
    name: Mapped[str]
    active_ingredient: Mapped[str]
    dosage: Mapped[str]
    form: Mapped[str]
    therapeutic_class: Mapped[str]
    rxnorm_rxcui: Mapped[str | None] = mapped_column(ForeignKey(f"{SCHEMA}.rxnorm_concepts.rxcui"), unique=True)
    rxnorm_tty: Mapped[str | None] = mapped_column(index=True)
    rxnorm_source: Mapped[str | None]
    rxnorm_release: Mapped[str | None]


class RxNormConcept(Base):
    __tablename__ = "rxnorm_concepts"
    __table_args__ = (
        UniqueConstraint("rxcui", name="uq_rxnorm_concepts_rxcui"),
        CheckConstraint("term_type IN ('SCD','SBD','SCDC','SBDC','IN','PIN','MIN','BN','DF','DFG')", name="term_type_values"),
        Index("ix_rxnorm_concepts_name_prefix", text("lower(name) text_pattern_ops"), postgresql_where=text("selectable")),
    )
    rxcui: Mapped[str] = mapped_column(String(8))
    name: Mapped[str] = mapped_column(String(3000))
    term_type: Mapped[str] = mapped_column(String(8), index=True)
    source: Mapped[str] = mapped_column(String(20))
    release: Mapped[str] = mapped_column(String(40), index=True)
    strength: Mapped[str | None] = mapped_column(String(1000))
    selectable: Mapped[bool] = mapped_column(default=False, server_default="false", index=True)


class RxNormRelationship(Base):
    __tablename__ = "rxnorm_relationships"
    __table_args__ = (
        UniqueConstraint("rxcui1", "rxcui2", "rel", "rela", "source", "release", name="uq_rxnorm_relationships_edge"),
    )
    rxcui1: Mapped[str] = mapped_column(ForeignKey(f"{SCHEMA}.rxnorm_concepts.rxcui", ondelete="CASCADE"), index=True)
    rxcui2: Mapped[str] = mapped_column(ForeignKey(f"{SCHEMA}.rxnorm_concepts.rxcui", ondelete="CASCADE"), index=True)
    rel: Mapped[str] = mapped_column(String(4))
    rela: Mapped[str] = mapped_column(String(100), default="", server_default="")
    source: Mapped[str] = mapped_column(String(20))
    release: Mapped[str] = mapped_column(String(40))


class Patient(Base):
    __tablename__ = "patients"
    code: Mapped[str] = mapped_column(unique=True)
    doctor_id: Mapped[UUID | None] = mapped_column(fk("doctors"), index=True)
    first_name: Mapped[str]
    last_name: Mapped[str]
    date_of_birth: Mapped[date | None]


class PatientMedication(Base):
    __tablename__ = "patient_medications"
    __table_args__ = (UniqueConstraint("patient_id", "medicine_id"),)
    patient_id: Mapped[UUID] = mapped_column(fk("patients"), index=True)
    medicine_id: Mapped[UUID] = mapped_column(ForeignKey(f"{SCHEMA}.medicines.id"), index=True)


class PatientAllergy(Base):
    __tablename__ = "patient_allergies"
    __table_args__ = (UniqueConstraint("patient_id", "name"),)
    patient_id: Mapped[UUID] = mapped_column(fk("patients"), index=True)
    name: Mapped[str]


class PatientCondition(Base):
    __tablename__ = "patient_conditions"
    __table_args__ = (UniqueConstraint("patient_id", "name"),)
    patient_id: Mapped[UUID] = mapped_column(fk("patients"), index=True)
    name: Mapped[str]


class ShortageAlert(Base):
    __tablename__ = "shortage_alerts"
    __table_args__ = (
        CheckConstraint("risk_score BETWEEN 0 AND 100", name="score_range"),
        CheckConstraint("level IN ('low','moderate','high','critical')", name="level_values"),
        CheckConstraint("affected_pharmacies >= 0 AND low_stock_pharmacies >= 0 AND available_pharmacies >= 0", name="pharmacy_counts"),
        CheckConstraint("prescription_increase >= 0", name="prescription_growth"),
        CheckConstraint("status IN ('candidate','active','acknowledged','resolved','dismissed')", name="status_values"),
    )
    code: Mapped[str] = mapped_column(unique=True)
    medicine_id: Mapped[UUID] = mapped_column(ForeignKey(f"{SCHEMA}.medicines.id"), index=True)
    region_id: Mapped[UUID] = mapped_column(ForeignKey(f"{SCHEMA}.regions.id"), index=True)
    risk_score: Mapped[int]
    level: Mapped[str]
    stock_status: Mapped[str]
    affected_pharmacies: Mapped[int]
    low_stock_pharmacies: Mapped[int]
    available_pharmacies: Mapped[int]
    prescription_increase: Mapped[int]
    detected_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    status: Mapped[str] = mapped_column(server_default="active")


class ShortageRiskAssessment(Base):
    """Latest deterministic assessment for a medicine/region pair."""
    __tablename__ = "shortage_risk_assessments"
    __table_args__ = (
        UniqueConstraint("medicine_id", "region_id", name="uq_risk_assessment_medicine_region"),
        CheckConstraint("status IN ('assessed','insufficient_data')", name="status_values"),
        CheckConstraint("risk_score IS NULL OR risk_score BETWEEN 0 AND 100", name="score_range"),
    )
    medicine_id: Mapped[UUID] = mapped_column(ForeignKey(f"{SCHEMA}.medicines.id", ondelete="CASCADE"), index=True)
    region_id: Mapped[UUID] = mapped_column(ForeignKey(f"{SCHEMA}.regions.id", ondelete="CASCADE"), index=True)
    status: Mapped[str]
    risk_score: Mapped[int | None]
    level: Mapped[str | None]
    evidence: Mapped[dict] = mapped_column(JSONB)
    explanation: Mapped[list] = mapped_column(JSONB)
    llm_explanation: Mapped[dict | None] = mapped_column(JSONB)
    llm_model: Mapped[str | None]
    evidence_hash: Mapped[str]
    policy_version: Mapped[str]
    calculated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), index=True)


class AlertRiskHistory(Base):
    __tablename__ = "alert_risk_history"
    __table_args__ = (UniqueConstraint("alert_id", "recorded_at"), CheckConstraint("risk_score BETWEEN 0 AND 100", name="score_range"))
    alert_id: Mapped[UUID] = mapped_column(fk("shortage_alerts"), index=True)
    risk_score: Mapped[int]
    recorded_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))


class ShortageSignal(Base):
    __tablename__ = "shortage_signals"
    __table_args__ = (CheckConstraint("normalized_score IS NULL OR normalized_score BETWEEN 0 AND 1", name="normalized_range"),)
    alert_id: Mapped[UUID | None] = mapped_column(fk("shortage_alerts"), index=True)
    medicine_id: Mapped[UUID | None] = mapped_column(ForeignKey(f"{SCHEMA}.medicines.id"), index=True)
    region_id: Mapped[UUID | None] = mapped_column(ForeignKey(f"{SCHEMA}.regions.id"), index=True)
    source: Mapped[str | None]
    signal_type: Mapped[str | None]
    raw_value: Mapped[float | None]
    normalized_score: Mapped[float | None]
    details: Mapped[dict | None] = mapped_column(JSONB)
    detected_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    title: Mapped[str]
    description: Mapped[str]
    position: Mapped[int]


class Activity(Base):
    __tablename__ = "activities"
    code: Mapped[str] = mapped_column(unique=True)
    doctor_id: Mapped[UUID] = mapped_column(fk("doctors"), index=True)
    patient_id: Mapped[UUID | None] = mapped_column(fk("patients"), index=True)
    description: Mapped[str]
    occurred_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), index=True)
    href: Mapped[str]


class SubstitutionSuggestion(Base):
    __tablename__ = "substitution_suggestions"
    code: Mapped[str] = mapped_column(unique=True)
    original_medicine_id: Mapped[UUID] = mapped_column(ForeignKey(f"{SCHEMA}.medicines.id"), index=True)
    alternative_medicine_id: Mapped[UUID | None] = mapped_column(ForeignKey(f"{SCHEMA}.medicines.id"), index=True)
    patient_id: Mapped[UUID | None] = mapped_column(fk("patients"), index=True)
    # The existing blocked fictitious option has no catalogue medicine.
    placeholder_name: Mapped[str | None]
    placeholder_ingredient: Mapped[str | None]
    placeholder_class: Mapped[str | None]
    reason: Mapped[str]
    availability: Mapped[str]
    status: Mapped[str]
    blocked: Mapped[bool]
    __table_args__ = (CheckConstraint("alternative_medicine_id IS NOT NULL OR (placeholder_name IS NOT NULL AND placeholder_ingredient IS NOT NULL AND placeholder_class IS NOT NULL AND blocked)", name="alternative_details"),)


class SubstitutionWarning(Base):
    __tablename__ = "substitution_warnings"
    __table_args__ = (CheckConstraint("severity IN ('info','warning','critical')", name="severity_values"),)
    suggestion_id: Mapped[UUID] = mapped_column(fk("substitution_suggestions"), index=True)
    severity: Mapped[str]
    message: Mapped[str]
    position: Mapped[int]
