"""Persist community NLP result and review state."""

from alembic import op
import sqlalchemy as sa


revision = "e74c1a96b230"
down_revision = "c5d9e121a010"
branch_labels = None
depends_on = None

SCHEMA = "doctor_data"


def upgrade():
    op.add_column("community_post_analysis", sa.Column("predicted_label", sa.String(20), nullable=True), schema=SCHEMA)
    op.add_column("community_post_analysis", sa.Column("analysis_status", sa.String(32), server_default="pending", nullable=False), schema=SCHEMA)
    op.add_column("community_post_analysis", sa.Column("model_version", sa.String(120), nullable=True), schema=SCHEMA)
    op.add_column("community_post_analysis", sa.Column("error_code", sa.String(80), nullable=True), schema=SCHEMA)
    op.create_check_constraint(
        "ck_community_post_analysis_analysis_status_values",
        "community_post_analysis",
        "analysis_status IN ('pending','completed','requires_review','unsupported_language','failed')",
        schema=SCHEMA,
    )
    op.create_check_constraint(
        "ck_community_post_analysis_predicted_label_values",
        "community_post_analysis",
        "predicted_label IS NULL OR predicted_label IN ('NEED','Available','NR')",
        schema=SCHEMA,
    )


def downgrade():
    op.drop_constraint("ck_community_post_analysis_predicted_label_values", "community_post_analysis", schema=SCHEMA, type_="check")
    op.drop_constraint("ck_community_post_analysis_analysis_status_values", "community_post_analysis", schema=SCHEMA, type_="check")
    for column in ("error_code", "model_version", "analysis_status", "predicted_label"):
        op.drop_column("community_post_analysis", column, schema=SCHEMA)
