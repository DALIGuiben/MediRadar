"""Add pharmacy coordinates for patient discovery."""

from alembic import op
import sqlalchemy as sa

revision = "c01a72b48f10"
down_revision = "d716f3a902bc"
branch_labels = None
depends_on = None
SCHEMA = "doctor_data"


def upgrade():
    op.add_column("pharmacies", sa.Column("city", sa.String(length=120), nullable=True), schema=SCHEMA)
    op.add_column("pharmacies", sa.Column("latitude", sa.Float(), nullable=True), schema=SCHEMA)
    op.add_column("pharmacies", sa.Column("longitude", sa.Float(), nullable=True), schema=SCHEMA)
    op.add_column("pharmacies", sa.Column("location_verified", sa.Boolean(), server_default=sa.text("false"), nullable=False), schema=SCHEMA)
    op.create_check_constraint("ck_pharmacies_latitude_range", "pharmacies", "latitude IS NULL OR latitude BETWEEN -90 AND 90", schema=SCHEMA)
    op.create_check_constraint("ck_pharmacies_longitude_range", "pharmacies", "longitude IS NULL OR longitude BETWEEN -180 AND 180", schema=SCHEMA)
    op.create_check_constraint("ck_pharmacies_location_pair", "pharmacies", "(latitude IS NULL) = (longitude IS NULL)", schema=SCHEMA)
    op.create_index("ix_pharmacies_coordinates", "pharmacies", ["latitude", "longitude"], schema=SCHEMA)


def downgrade():
    op.drop_index("ix_pharmacies_coordinates", table_name="pharmacies", schema=SCHEMA)
    for name in ("ck_pharmacies_location_pair", "ck_pharmacies_longitude_range", "ck_pharmacies_latitude_range"):
        op.drop_constraint(name, "pharmacies", schema=SCHEMA, type_="check")
    for column in ("location_verified", "longitude", "latitude", "city"):
        op.drop_column("pharmacies", column, schema=SCHEMA)
