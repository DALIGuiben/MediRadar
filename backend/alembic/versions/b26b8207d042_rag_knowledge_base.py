"""Add reviewed document storage for the doctor copilot."""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql
from app.db.vector import Vector

revision = "b26b8207d042"
down_revision = "c01a72b48f10"
branch_labels = None
depends_on = None
SCHEMA = "doctor_data"

def upgrade():
    # Supabase commonly exposes vector from public. Existing extension ownership remains unchanged.
    op.execute("CREATE EXTENSION IF NOT EXISTS vector WITH SCHEMA public")
    op.create_table("knowledge_documents",
        sa.Column("title", sa.String(300), nullable=False),
        sa.Column("source_type", sa.String(40), nullable=False),
        sa.Column("source_url", sa.String(1000)),
        sa.Column("organization", sa.String(240)),
        sa.Column("publication_date", sa.Date()),
        sa.Column("version", sa.String(120)),
        sa.Column("language", sa.String(12), nullable=False, server_default="und"),
        sa.Column("review_status", sa.String(20), nullable=False, server_default="pending"),
        sa.Column("reviewed_by", sa.String(240)),
        sa.Column("reviewed_at", sa.DateTime(timezone=True)),
        sa.Column("visibility", sa.String(24), nullable=False, server_default="doctor"),
        sa.Column("checksum", sa.String(64), nullable=False),
        sa.Column("metadata", postgresql.JSONB(), nullable=False, server_default="{}"),
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.CheckConstraint("review_status IN ('pending','approved','rejected','archived')", name="ck_knowledge_documents_review_status"),
        sa.CheckConstraint("visibility IN ('doctor','public')", name="ck_knowledge_documents_visibility"),
        sa.PrimaryKeyConstraint("id"), sa.UniqueConstraint("checksum", name="uq_knowledge_documents_checksum"), schema=SCHEMA)
    op.create_index("ix_knowledge_documents_review_status", "knowledge_documents", ["review_status"], schema=SCHEMA)
    op.create_table("knowledge_chunks",
        sa.Column("document_id", sa.Uuid(), nullable=False),
        sa.Column("chunk_index", sa.Integer(), nullable=False),
        sa.Column("content", sa.Text(), nullable=False),
        sa.Column("embedding", Vector(384), nullable=False),
        sa.Column("section_title", sa.String(300)), sa.Column("page_number", sa.Integer()),
        sa.Column("token_count", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("embedding_model_version", sa.String(160), nullable=False),
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.ForeignKeyConstraint(["document_id"], [f"{SCHEMA}.knowledge_documents.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"), sa.UniqueConstraint("document_id", "chunk_index", name="uq_knowledge_chunk_position"), schema=SCHEMA)
    op.create_index("ix_knowledge_chunks_document_id", "knowledge_chunks", ["document_id"], schema=SCHEMA)
    op.execute(f"ALTER TABLE {SCHEMA}.knowledge_documents ENABLE ROW LEVEL SECURITY")
    op.execute(f"ALTER TABLE {SCHEMA}.knowledge_chunks ENABLE ROW LEVEL SECURITY")

def downgrade():
    op.drop_table("knowledge_chunks", schema=SCHEMA)
    op.drop_table("knowledge_documents", schema=SCHEMA)
    # Keep shared Supabase extension installed; other application objects may use it.
