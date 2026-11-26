"""add RxNorm terminology and optional medicine links"""
from alembic import op
import sqlalchemy as sa


revision = "c5d9e121a010"
down_revision = "b81f0092a1c4"
branch_labels = None
depends_on = None

SCHEMA = "doctor_data"


def upgrade():
    op.create_table(
        "rxnorm_concepts",
        sa.Column("rxcui", sa.String(8), nullable=False),
        sa.Column("name", sa.String(3000), nullable=False),
        sa.Column("term_type", sa.String(8), nullable=False),
        sa.Column("source", sa.String(20), nullable=False),
        sa.Column("release", sa.String(40), nullable=False),
        sa.Column("strength", sa.String(1000), nullable=True),
        sa.Column("selectable", sa.Boolean(), server_default=sa.text("false"), nullable=False),
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.CheckConstraint(
            "term_type IN ('SCD','SBD','SCDC','SBDC','IN','PIN','MIN','BN','DF','DFG')",
            name="ck_rxnorm_concepts_term_type_values",
        ),
        sa.PrimaryKeyConstraint("id", name="pk_rxnorm_concepts"),
        sa.UniqueConstraint("rxcui", name="uq_rxnorm_concepts_rxcui"),
        schema=SCHEMA,
    )
    for column in ("term_type", "release", "selectable"):
        op.create_index(f"ix_rxnorm_concepts_{column}", "rxnorm_concepts", [column], schema=SCHEMA)
    op.execute(
        f"CREATE INDEX ix_rxnorm_concepts_name_prefix ON {SCHEMA}.rxnorm_concepts "
        "(lower(name) text_pattern_ops) WHERE selectable"
    )

    op.create_table(
        "rxnorm_relationships",
        sa.Column("rxcui1", sa.String(8), nullable=False),
        sa.Column("rxcui2", sa.String(8), nullable=False),
        sa.Column("rel", sa.String(4), nullable=False),
        sa.Column("rela", sa.String(100), server_default="", nullable=False),
        sa.Column("source", sa.String(20), nullable=False),
        sa.Column("release", sa.String(40), nullable=False),
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.ForeignKeyConstraint(["rxcui1"], [f"{SCHEMA}.rxnorm_concepts.rxcui"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["rxcui2"], [f"{SCHEMA}.rxnorm_concepts.rxcui"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id", name="pk_rxnorm_relationships"),
        sa.UniqueConstraint("rxcui1", "rxcui2", "rel", "rela", "source", "release", name="uq_rxnorm_relationships_edge"),
        schema=SCHEMA,
    )
    op.create_index("ix_rxnorm_relationships_rxcui1", "rxnorm_relationships", ["rxcui1"], schema=SCHEMA)
    op.create_index("ix_rxnorm_relationships_rxcui2", "rxnorm_relationships", ["rxcui2"], schema=SCHEMA)

    op.add_column("medicines", sa.Column("rxnorm_rxcui", sa.String(8), nullable=True), schema=SCHEMA)
    op.add_column("medicines", sa.Column("rxnorm_tty", sa.String(8), nullable=True), schema=SCHEMA)
    op.add_column("medicines", sa.Column("rxnorm_source", sa.String(20), nullable=True), schema=SCHEMA)
    op.add_column("medicines", sa.Column("rxnorm_release", sa.String(40), nullable=True), schema=SCHEMA)
    op.create_unique_constraint("uq_medicines_rxnorm_rxcui", "medicines", ["rxnorm_rxcui"], schema=SCHEMA)
    op.create_foreign_key(
        "fk_medicines_rxnorm_rxcui_rxnorm_concepts", "medicines", "rxnorm_concepts",
        ["rxnorm_rxcui"], ["rxcui"], source_schema=SCHEMA, referent_schema=SCHEMA,
    )
    op.create_index("ix_medicines_rxnorm_tty", "medicines", ["rxnorm_tty"], schema=SCHEMA)
    op.execute(f"CREATE INDEX ix_medicines_name_lower_prefix ON {SCHEMA}.medicines (lower(name) text_pattern_ops)")
    op.execute(f"CREATE INDEX ix_medicines_ingredient_lower_prefix ON {SCHEMA}.medicines (lower(active_ingredient) text_pattern_ops)")

    for table in ("rxnorm_concepts", "rxnorm_relationships"):
        op.execute(f"ALTER TABLE {SCHEMA}.{table} ENABLE ROW LEVEL SECURITY")
        op.execute(f"""CREATE TRIGGER touch_updated_at BEFORE UPDATE ON {SCHEMA}.{table}
            FOR EACH ROW EXECUTE FUNCTION {SCHEMA}.touch_updated_at()""")


def downgrade():
    for table in ("rxnorm_concepts", "rxnorm_relationships"):
        op.execute(f"DROP TRIGGER IF EXISTS touch_updated_at ON {SCHEMA}.{table}")
    op.drop_index("ix_medicines_ingredient_lower_prefix", table_name="medicines", schema=SCHEMA)
    op.drop_index("ix_medicines_name_lower_prefix", table_name="medicines", schema=SCHEMA)
    op.drop_index("ix_medicines_rxnorm_tty", table_name="medicines", schema=SCHEMA)
    op.drop_constraint("fk_medicines_rxnorm_rxcui_rxnorm_concepts", "medicines", schema=SCHEMA, type_="foreignkey")
    op.drop_constraint("uq_medicines_rxnorm_rxcui", "medicines", schema=SCHEMA, type_="unique")
    for column in ("rxnorm_release", "rxnorm_source", "rxnorm_tty", "rxnorm_rxcui"):
        op.drop_column("medicines", column, schema=SCHEMA)
    op.drop_index("ix_rxnorm_relationships_rxcui2", table_name="rxnorm_relationships", schema=SCHEMA)
    op.drop_index("ix_rxnorm_relationships_rxcui1", table_name="rxnorm_relationships", schema=SCHEMA)
    op.drop_table("rxnorm_relationships", schema=SCHEMA)
    op.drop_index("ix_rxnorm_concepts_name_prefix", table_name="rxnorm_concepts", schema=SCHEMA)
    for column in ("selectable", "release", "term_type"):
        op.drop_index(f"ix_rxnorm_concepts_{column}", table_name="rxnorm_concepts", schema=SCHEMA)
    op.drop_table("rxnorm_concepts", schema=SCHEMA)
