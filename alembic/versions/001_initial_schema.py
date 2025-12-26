"""Initial schema

Revision ID: 001
Revises:
Create Date: 2024-01-01

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
import geoalchemy2


revision: str = "001"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Enable PostGIS extension
    op.execute("CREATE EXTENSION IF NOT EXISTS postgis")

    # Nations table
    op.create_table(
        "nations",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("key", sa.String(100), nullable=False, unique=True),
        sa.Column("display_name", sa.String(200), nullable=False),
        sa.Column("color", sa.String(7), server_default="#888888"),
        sa.Column("category", sa.String(100), nullable=True),
        sa.Column("region", sa.String(100), nullable=True),
        sa.Column("founded_year", sa.Integer(), nullable=True),
        sa.Column("dissolved_year", sa.Integer(), nullable=True),
        sa.Column("wiki_url", sa.String(500), nullable=True),
        sa.Column("metadata", sa.JSON(), server_default="{}"),
    )
    op.create_index("idx_nations_region", "nations", ["region"])
    op.create_index("idx_nations_category", "nations", ["category"])

    # Nation aliases table
    op.create_table(
        "nation_aliases",
        sa.Column("alias", sa.String(200), primary_key=True),
        sa.Column(
            "nation_key",
            sa.String(100),
            sa.ForeignKey("nations.key", ondelete="CASCADE"),
            nullable=False,
        ),
    )
    op.create_index("idx_nation_aliases_nation_key", "nation_aliases", ["nation_key"])

    # Territories table
    op.create_table(
        "territories",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column(
            "nation_key",
            sa.String(100),
            sa.ForeignKey("nations.key", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("region_name", sa.String(200), nullable=True),
        sa.Column("start_year", sa.Integer(), nullable=False),
        sa.Column("end_year", sa.Integer(), nullable=True),
        sa.Column(
            "geometry",
            geoalchemy2.Geometry("MULTIPOLYGON", srid=4326),
            nullable=True,
        ),
        sa.Column("source_notes", sa.Text(), nullable=True),
        sa.Column("bibliography", sa.ARRAY(sa.Text()), nullable=True),
        sa.Column("confidence", sa.Float(), server_default="1.0"),
        sa.Column("created_at", sa.DateTime(), server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(), server_default=sa.func.now()),
    )
    op.create_index("idx_territories_nation", "territories", ["nation_key"])
    op.create_index("idx_territories_geom", "territories", ["geometry"], postgresql_using="gist")

    # Range index for temporal queries
    op.execute("""
        CREATE INDEX idx_territories_years ON territories
        USING GIST (int4range(start_year, COALESCE(end_year, 2100)))
    """)


def downgrade() -> None:
    op.drop_table("territories")
    op.drop_table("nation_aliases")
    op.drop_table("nations")
