from datetime import datetime, date
from uuid import UUID
from sqlalchemy import CheckConstraint, DateTime, ForeignKey, LargeBinary, UniqueConstraint, text
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column
from app.db.base import Base, SCHEMA
from app.models.doctor import fk

class Pharmacy(Base):
    __tablename__ = "pharmacies"
    code: Mapped[str] = mapped_column(unique=True)
    name: Mapped[str]
    address: Mapped[str]
    city: Mapped[str | None]
    license_number: Mapped[str] = mapped_column(unique=True)
    region_id: Mapped[UUID | None] = mapped_column(ForeignKey(f"{SCHEMA}.regions.id"), index=True)
    latitude: Mapped[float | None]
    longitude: Mapped[float | None]
    location_verified: Mapped[bool] = mapped_column(default=False, server_default=text("false"))

class User(Base):
    __tablename__ = "users"
    __table_args__ = (
        CheckConstraint("role IN ('doctor','pharmacy','patient')", name="role_values"),
        CheckConstraint("email = lower(email)", name="email_lowercase"),
        CheckConstraint("(role = 'doctor' AND doctor_id IS NOT NULL AND pharmacy_id IS NULL AND patient_id IS NULL) OR (role = 'pharmacy' AND pharmacy_id IS NOT NULL AND doctor_id IS NULL AND patient_id IS NULL) OR (role = 'patient' AND patient_id IS NOT NULL AND doctor_id IS NULL AND pharmacy_id IS NULL)", name="role_profile"),
    )
    email: Mapped[str] = mapped_column(unique=True)
    password_hash: Mapped[str]
    role: Mapped[str]
    first_name: Mapped[str]
    last_name: Mapped[str]
    is_active: Mapped[bool] = mapped_column(default=True, server_default=text("true"))
    doctor_id: Mapped[UUID | None] = mapped_column(ForeignKey(f"{SCHEMA}.doctors.id"), unique=True)
    pharmacy_id: Mapped[UUID | None] = mapped_column(ForeignKey(f"{SCHEMA}.pharmacies.id"), unique=True)
    patient_id: Mapped[UUID | None] = mapped_column(ForeignKey(f"{SCHEMA}.patients.id"), unique=True)

class AuthSession(Base):
    __tablename__ = "auth_sessions"
    user_id: Mapped[UUID] = mapped_column(fk("users"), index=True)
    refresh_hash: Mapped[str]
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), index=True)
    revoked_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))

class PharmacyStock(Base):
    __tablename__ = "pharmacy_stock"
    __table_args__ = (UniqueConstraint("pharmacy_id", "medicine_id"),
        CheckConstraint("quantity >= 0 AND quantity <= 1000000", name="quantity_range"),
        CheckConstraint("(quantity = 0 AND status = 'out_of_stock') OR (quantity > 0 AND status IN ('available','low'))", name="quantity_status"))
    pharmacy_id: Mapped[UUID] = mapped_column(fk("pharmacies"), index=True)
    medicine_id: Mapped[UUID] = mapped_column(ForeignKey(f"{SCHEMA}.medicines.id"), index=True)
    quantity: Mapped[int]
    status: Mapped[str]

class StockChange(Base):
    __tablename__ = "stock_changes"
    pharmacy_id: Mapped[UUID] = mapped_column(fk("pharmacies"), index=True)
    medicine_id: Mapped[UUID] = mapped_column(ForeignKey(f"{SCHEMA}.medicines.id"), index=True)
    user_id: Mapped[UUID] = mapped_column(ForeignKey(f"{SCHEMA}.users.id"), index=True)
    previous_quantity: Mapped[int]
    quantity: Mapped[int]
    status: Mapped[str]

class Notification(Base):
    __tablename__ = "notifications"
    user_id: Mapped[UUID] = mapped_column(fk("users"), index=True)
    kind: Mapped[str]
    title: Mapped[str]
    message: Mapped[str]
    is_read: Mapped[bool] = mapped_column(default=False, server_default=text("false"))

class CommunityPost(Base):
    __tablename__ = "community_posts"
    __table_args__ = (CheckConstraint("post_type IN ('not_found','available','low_stock','other')", name="post_type_values"),)
    user_id: Mapped[UUID] = mapped_column(ForeignKey(f"{SCHEMA}.users.id", ondelete="CASCADE"), index=True)
    medicine_id: Mapped[UUID | None] = mapped_column(ForeignKey(f"{SCHEMA}.medicines.id"), index=True)
    region: Mapped[str | None]
    post_type: Mapped[str]
    text: Mapped[str]
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=text("now()"), index=True)
    is_verified: Mapped[bool] = mapped_column(default=False, server_default=text("false"))
    reviewed_by_user_id: Mapped[UUID | None] = mapped_column(ForeignKey(f"{SCHEMA}.users.id"))
    reviewed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    review_decision: Mapped[str | None]
    is_hidden: Mapped[bool] = mapped_column(default=False, server_default=text("false"), index=True)

class CommunityPostPhoto(Base):
    __tablename__ = "community_post_photos"
    __table_args__ = (
        UniqueConstraint("post_id", name="uq_community_post_photos_post_id"),
        CheckConstraint("content_type IN ('image/jpeg','image/png','image/webp')", name="content_type_values"),
        CheckConstraint("octet_length(data) BETWEEN 1 AND 5242880", name="data_size_range"),
    )
    post_id: Mapped[UUID] = mapped_column(ForeignKey(f"{SCHEMA}.community_posts.id", ondelete="CASCADE"))
    content_type: Mapped[str]
    data: Mapped[bytes] = mapped_column(LargeBinary)

class PostConfirmation(Base):
    __tablename__ = "post_confirmations"
    __table_args__ = (UniqueConstraint("post_id", "user_id", "confirmation_type", name="uq_post_confirmation_user_type"),
        CheckConstraint("confirmation_type IN ('same_problem','found_available')", name="confirmation_type_values"))
    post_id: Mapped[UUID] = mapped_column(ForeignKey(f"{SCHEMA}.community_posts.id", ondelete="CASCADE"), index=True)
    user_id: Mapped[UUID] = mapped_column(ForeignKey(f"{SCHEMA}.users.id", ondelete="CASCADE"), index=True)
    confirmation_type: Mapped[str]

class CommunityPostAnalysis(Base):
    __tablename__ = "community_post_analysis"
    __table_args__ = (CheckConstraint("confidence IS NULL OR confidence BETWEEN 0 AND 1", name="confidence_range"),
        CheckConstraint("normalized_score IS NULL OR normalized_score BETWEEN 0 AND 1", name="normalized_score_range"),
        CheckConstraint("analysis_status IN ('pending','completed','requires_review','unsupported_language','failed')", name="analysis_status_values"),
        CheckConstraint("predicted_label IS NULL OR predicted_label IN ('NEED','Available','NR')", name="predicted_label_values"))
    post_id: Mapped[UUID] = mapped_column(ForeignKey(f"{SCHEMA}.community_posts.id", ondelete="CASCADE"), unique=True)
    medicine_id: Mapped[UUID | None] = mapped_column(ForeignKey(f"{SCHEMA}.medicines.id"))
    shortage_detected: Mapped[bool | None]
    confidence: Mapped[float | None]
    detected_region: Mapped[str | None]
    normalized_score: Mapped[float | None]
    processed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    predicted_label: Mapped[str | None]
    analysis_status: Mapped[str] = mapped_column(default="pending", server_default="pending")
    model_version: Mapped[str | None]
    error_code: Mapped[str | None]
    extraction_data: Mapped[dict | None] = mapped_column(JSONB)

class Prescription(Base):
    __tablename__ = "prescriptions"
    __table_args__ = (CheckConstraint("status IN ('active','completed','cancelled')", name="status_values"),)
    code: Mapped[str] = mapped_column(unique=True)
    doctor_id: Mapped[UUID] = mapped_column(ForeignKey(f"{SCHEMA}.doctors.id"), index=True)
    patient_id: Mapped[UUID] = mapped_column(fk("patients"), index=True)
    prescribed_at: Mapped[date]
    status: Mapped[str]

class PrescriptionItem(Base):
    __tablename__ = "prescription_items"
    __table_args__ = (UniqueConstraint("prescription_id", "medicine_id"),)
    prescription_id: Mapped[UUID] = mapped_column(fk("prescriptions"), index=True)
    medicine_id: Mapped[UUID] = mapped_column(ForeignKey(f"{SCHEMA}.medicines.id"), index=True)
    instructions: Mapped[str]

class SubstitutionDecision(Base):
    __tablename__ = "substitution_decisions"
    __table_args__ = (UniqueConstraint("doctor_id", "patient_id", "suggestion_id"),
        CheckConstraint("status IN ('pending','accepted','rejected')", name="status_values"))
    doctor_id: Mapped[UUID] = mapped_column(ForeignKey(f"{SCHEMA}.doctors.id"), index=True)
    patient_id: Mapped[UUID] = mapped_column(fk("patients"), index=True)
    suggestion_id: Mapped[UUID] = mapped_column(ForeignKey(f"{SCHEMA}.substitution_suggestions.id"), index=True)
    original_medicine_id: Mapped[UUID] = mapped_column(ForeignKey(f"{SCHEMA}.medicines.id"), index=True)
    alternative_medicine_id: Mapped[UUID | None] = mapped_column(ForeignKey(f"{SCHEMA}.medicines.id"), index=True)
    status: Mapped[str]
    reviewed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
