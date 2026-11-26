"""first party community medicine reports"""
from alembic import op
import sqlalchemy as sa

revision = "b81f0092a1c4"
down_revision = "e403c975dc89"
branch_labels = None
depends_on = None

SCHEMA = "doctor_data"

def upgrade():
    op.create_table("community_posts",
        sa.Column("user_id", sa.Uuid(), nullable=False), sa.Column("medicine_id", sa.Uuid(), nullable=True),
        sa.Column("region", sa.String(), nullable=True), sa.Column("post_type", sa.String(), nullable=False),
        sa.Column("text", sa.String(), nullable=False), sa.Column("is_verified", sa.Boolean(), server_default=sa.text("false"), nullable=False),
        sa.Column("is_hidden", sa.Boolean(), server_default=sa.text("false"), nullable=False),
        sa.Column("id", sa.Uuid(), nullable=False), sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.CheckConstraint("post_type IN ('not_found','available','low_stock','other')", name=op.f("ck_community_posts_post_type_values")),
        sa.ForeignKeyConstraint(["user_id"], ["doctor_data.users.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["medicine_id"], ["doctor_data.medicines.id"]),
        sa.PrimaryKeyConstraint("id"), schema=SCHEMA)
    op.create_index("ix_community_posts_user_id", "community_posts", ["user_id"], schema=SCHEMA)
    op.create_index("ix_community_posts_medicine_id", "community_posts", ["medicine_id"], schema=SCHEMA)
    op.create_index("ix_community_posts_is_hidden", "community_posts", ["is_hidden"], schema=SCHEMA)
    op.create_index("ix_community_posts_created_at", "community_posts", ["created_at"], schema=SCHEMA)
    op.create_table("post_confirmations",
        sa.Column("post_id", sa.Uuid(), nullable=False), sa.Column("user_id", sa.Uuid(), nullable=False),
        sa.Column("confirmation_type", sa.String(), nullable=False), sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.CheckConstraint("confirmation_type IN ('same_problem','found_available')", name=op.f("ck_post_confirmations_confirmation_type_values")),
        sa.ForeignKeyConstraint(["post_id"], ["doctor_data.community_posts.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["user_id"], ["doctor_data.users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"), sa.UniqueConstraint("post_id", "user_id", "confirmation_type", name="uq_post_confirmation_user_type"), schema=SCHEMA)
    op.create_index("ix_post_confirmations_post_id", "post_confirmations", ["post_id"], schema=SCHEMA)
    op.create_index("ix_post_confirmations_user_id", "post_confirmations", ["user_id"], schema=SCHEMA)
    op.create_table("community_post_analysis",
        sa.Column("post_id", sa.Uuid(), nullable=False), sa.Column("medicine_id", sa.Uuid(), nullable=True),
        sa.Column("shortage_detected", sa.Boolean(), nullable=True), sa.Column("confidence", sa.Float(), nullable=True),
        sa.Column("detected_region", sa.String(), nullable=True), sa.Column("normalized_score", sa.Float(), nullable=True),
        sa.Column("processed_at", sa.DateTime(timezone=True), nullable=True), sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.CheckConstraint("confidence IS NULL OR confidence BETWEEN 0 AND 1", name=op.f("ck_community_post_analysis_confidence_range")),
        sa.CheckConstraint("normalized_score IS NULL OR normalized_score BETWEEN 0 AND 1", name=op.f("ck_community_post_analysis_normalized_score_range")),
        sa.ForeignKeyConstraint(["post_id"], ["doctor_data.community_posts.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["medicine_id"], ["doctor_data.medicines.id"]),
        sa.PrimaryKeyConstraint("id"), sa.UniqueConstraint("post_id"), schema=SCHEMA)
    for table in ("community_posts", "post_confirmations", "community_post_analysis"):
        op.execute(f"ALTER TABLE {SCHEMA}.{table} ENABLE ROW LEVEL SECURITY")
        op.execute(f"""CREATE TRIGGER touch_updated_at BEFORE UPDATE ON {SCHEMA}.{table}
            FOR EACH ROW EXECUTE FUNCTION {SCHEMA}.touch_updated_at()""")

def downgrade():
    op.drop_table("community_post_analysis", schema=SCHEMA)
    op.drop_index("ix_post_confirmations_user_id", table_name="post_confirmations", schema=SCHEMA)
    op.drop_index("ix_post_confirmations_post_id", table_name="post_confirmations", schema=SCHEMA)
    op.drop_table("post_confirmations", schema=SCHEMA)
    for name in ("ix_community_posts_created_at", "ix_community_posts_is_hidden", "ix_community_posts_medicine_id", "ix_community_posts_user_id"):
        op.drop_index(name, table_name="community_posts", schema=SCHEMA)
    op.drop_table("community_posts", schema=SCHEMA)
