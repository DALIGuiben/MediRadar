"""Persist shortage risk results including explicit data sufficiency."""

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision = "d716f3a902bc"
down_revision = "f2a8c71e4b50"
branch_labels = None
depends_on = None
SCHEMA = "doctor_data"


def upgrade():
    op.add_column("community_post_analysis", sa.Column("extraction_data", postgresql.JSONB(astext_type=sa.Text()), nullable=True), schema=SCHEMA)
    op.create_table(
        "shortage_risk_assessments",
        sa.Column("medicine_id", sa.Uuid(), nullable=False),
        sa.Column("region_id", sa.Uuid(), nullable=False),
        sa.Column("status", sa.String(24), nullable=False),
        sa.Column("risk_score", sa.Integer(), nullable=True),
        sa.Column("level", sa.String(20), nullable=True),
        sa.Column("evidence", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("explanation", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("policy_version", sa.String(40), nullable=False),
        sa.Column("calculated_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.CheckConstraint("status IN ('assessed','insufficient_data')", name=op.f("ck_shortage_risk_assessments_status_values")),
        sa.CheckConstraint("risk_score IS NULL OR risk_score BETWEEN 0 AND 100", name=op.f("ck_shortage_risk_assessments_score_range")),
        sa.ForeignKeyConstraint(["medicine_id"], ["doctor_data.medicines.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["region_id"], ["doctor_data.regions.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("medicine_id", "region_id", name="uq_risk_assessment_medicine_region"),
        schema=SCHEMA,
    )
    op.create_index("ix_shortage_risk_assessments_medicine_id", "shortage_risk_assessments", ["medicine_id"], schema=SCHEMA)
    op.create_index("ix_shortage_risk_assessments_region_id", "shortage_risk_assessments", ["region_id"], schema=SCHEMA)
    op.create_index("ix_shortage_risk_assessments_calculated_at", "shortage_risk_assessments", ["calculated_at"], schema=SCHEMA)
    op.add_column("shortage_risk_assessments", sa.Column("llm_explanation", postgresql.JSONB(astext_type=sa.Text()), nullable=True), schema=SCHEMA)
    op.add_column("shortage_risk_assessments", sa.Column("llm_model", sa.String(120), nullable=True), schema=SCHEMA)
    op.add_column("shortage_risk_assessments", sa.Column("evidence_hash", sa.String(64), server_default="", nullable=False), schema=SCHEMA)
    op.drop_constraint(op.f("ck_shortage_alerts_ck_shortage_alerts_status_values"), "shortage_alerts", schema=SCHEMA, type_="check")
    op.create_check_constraint(op.f("ck_shortage_alerts_status_values"), "shortage_alerts",
        "status IN ('candidate','active','acknowledged','resolved','dismissed')", schema=SCHEMA)


def downgrade():
    op.drop_constraint(op.f("ck_shortage_alerts_status_values"), "shortage_alerts", schema=SCHEMA, type_="check")
    op.execute("UPDATE doctor_data.shortage_alerts SET status='active' WHERE status IN ('candidate','acknowledged')")
    op.create_check_constraint(op.f("ck_shortage_alerts_ck_shortage_alerts_status_values"), "shortage_alerts",
        "status IN ('active','resolved','dismissed')", schema=SCHEMA)
    for column in ("evidence_hash", "llm_model", "llm_explanation"):
        op.drop_column("shortage_risk_assessments", column, schema=SCHEMA)
    op.drop_table("shortage_risk_assessments", schema=SCHEMA)
    op.drop_column("community_post_analysis", "extraction_data", schema=SCHEMA)
