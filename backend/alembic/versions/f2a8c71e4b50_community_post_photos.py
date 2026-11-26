"""Store optional community post photos in PostgreSQL."""

from alembic import op
import sqlalchemy as sa


revision = "f2a8c71e4b50"
down_revision = "e74c1a96b230"
branch_labels = None
depends_on = None

SCHEMA = "doctor_data"


def upgrade():
    op.create_table(
        "community_post_photos",
        sa.Column("post_id", sa.Uuid(), nullable=False),
        sa.Column("content_type", sa.String(40), nullable=False),
        sa.Column("data", sa.LargeBinary(), nullable=False),
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.CheckConstraint("content_type IN ('image/jpeg','image/png','image/webp')", name="ck_community_post_photos_content_type_values"),
        sa.CheckConstraint("octet_length(data) BETWEEN 1 AND 5242880", name="ck_community_post_photos_data_size_range"),
        sa.ForeignKeyConstraint(["post_id"], [f"{SCHEMA}.community_posts.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id", name="pk_community_post_photos"),
        sa.UniqueConstraint("post_id", name="uq_community_post_photos_post_id"),
        schema=SCHEMA,
    )
    op.execute(f"ALTER TABLE {SCHEMA}.community_post_photos ENABLE ROW LEVEL SECURITY")
    op.execute(f"""CREATE TRIGGER touch_updated_at BEFORE UPDATE ON {SCHEMA}.community_post_photos
        FOR EACH ROW EXECUTE FUNCTION {SCHEMA}.touch_updated_at()""")


def downgrade():
    op.execute(f"DROP TRIGGER IF EXISTS touch_updated_at ON {SCHEMA}.community_post_photos")
    op.drop_table("community_post_photos", schema=SCHEMA)
