"""initial schema — ofertas + pipeline_runs

Revision ID: 0001
Revises:
Create Date: 2026-11-13 00:00:00
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0001"
down_revision: str | None = None
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "ofertas",
        sa.Column("id", sa.String(length=64), primary_key=True),
        sa.Column("url", sa.String(length=1024), nullable=False, unique=True),
        sa.Column("titulo", sa.String(length=512), nullable=False),
        sa.Column("empresa", sa.String(length=256), nullable=False),
        sa.Column("fecha_publicacion", sa.DateTime(timezone=True), nullable=False),
        sa.Column("descripcion", sa.Text(), nullable=False, server_default=""),
        sa.Column("fuente", sa.String(length=32), nullable=False),
        sa.Column("score", sa.Float(), nullable=True),
        sa.Column("fecha_deteccion", sa.DateTime(timezone=True), nullable=False),
        sa.Column("notificada", sa.Boolean(), nullable=False, server_default=sa.text("false")),
        sa.Column("fecha_notificacion", sa.DateTime(timezone=True), nullable=True),
    )
    op.create_index("ix_ofertas_fecha_deteccion", "ofertas", ["fecha_deteccion"])
    op.create_index("ix_ofertas_fuente", "ofertas", ["fuente"])

    op.create_table(
        "pipeline_runs",
        sa.Column("id", sa.String(length=64), primary_key=True),
        sa.Column("fecha_ejecucion", sa.DateTime(timezone=True), nullable=False),
        sa.Column("ofertas_scrapeadas", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("ofertas_filtradas", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("ofertas_nuevas", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("duracion_segundos", sa.Float(), nullable=False, server_default="0"),
        sa.Column("estado", sa.String(length=16), nullable=False, server_default="ok"),
    )
    op.create_index("ix_pipeline_runs_fecha_ejecucion", "pipeline_runs", ["fecha_ejecucion"])


def downgrade() -> None:
    op.drop_index("ix_pipeline_runs_fecha_ejecucion", table_name="pipeline_runs")
    op.drop_table("pipeline_runs")
    op.drop_index("ix_ofertas_fuente", table_name="ofertas")
    op.drop_index("ix_ofertas_fecha_deteccion", table_name="ofertas")
    op.drop_table("ofertas")
