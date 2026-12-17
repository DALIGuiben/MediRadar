"""Record which doctor reviewed a community report."""
from alembic import op
import sqlalchemy as sa

revision = "dc3f73a1bca1"
down_revision = "b26b8207d042"
branch_labels = None
depends_on = None
SCHEMA = "doctor_data"


def upgrade():
    op.add_column("community_posts", sa.Column("reviewed_by_user_id", sa.Uuid(), nullable=True), schema=SCHEMA)
    op.add_column("community_posts", sa.Column("reviewed_at", sa.DateTime(timezone=True), nullable=True), schema=SCHEMA)
    op.add_column("community_posts", sa.Column("review_decision", sa.String(length=20), nullable=True), schema=SCHEMA)
    op.create_check_constraint("ck_community_posts_review_decision", "community_posts",
        "review_decision IS NULL OR review_decision IN ('confirm_need','reject')", schema=SCHEMA)
    op.create_foreign_key("fk_community_posts_reviewed_by_user_id_users", "community_posts", "users",
        ["reviewed_by_user_id"], ["id"], source_schema=SCHEMA, referent_schema=SCHEMA, ondelete="SET NULL")


def downgrade():
    op.drop_constraint("fk_community_posts_reviewed_by_user_id_users", "community_posts", schema=SCHEMA, type_="foreignkey")
    op.drop_constraint("ck_community_posts_review_decision", "community_posts", schema=SCHEMA, type_="check")
    for column in ("review_decision", "reviewed_at", "reviewed_by_user_id"):
        op.drop_column("community_posts", column, schema=SCHEMA)
