"""create camera management tables

Revision ID: 20260504_0001
Revises:
Create Date: 2026-05-04
"""
from alembic import op
import sqlalchemy as sa

revision = "20260504_0001"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "factories",
        sa.Column("name", sa.String(length=120), nullable=False),
        sa.Column("location", sa.String(length=255), nullable=True),
        sa.Column("timezone", sa.String(length=64), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("id", sa.String(length=36), nullable=False),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_factories_name"), "factories", ["name"], unique=True)

    op.create_table(
        "production_lines",
        sa.Column("factory_id", sa.String(length=36), nullable=False),
        sa.Column("name", sa.String(length=120), nullable=False),
        sa.Column("material_type", sa.String(length=32), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("id", sa.String(length=36), nullable=False),
        sa.ForeignKeyConstraint(["factory_id"], ["factories.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("factory_id", "name", name="uq_production_lines_factory_name"),
    )
    op.create_index(op.f("ix_production_lines_factory_id"), "production_lines", ["factory_id"], unique=False)

    op.create_table(
        "cameras",
        sa.Column("line_id", sa.String(length=36), nullable=False),
        sa.Column("name", sa.String(length=120), nullable=False),
        sa.Column("location_label", sa.String(length=255), nullable=True),
        sa.Column("rtsp_url", sa.String(length=1024), nullable=False),
        sa.Column("enabled", sa.Boolean(), nullable=False),
        sa.Column("sampling_interval_seconds", sa.Integer(), nullable=False),
        sa.Column("status", sa.String(length=32), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("id", sa.String(length=36), nullable=False),
        sa.ForeignKeyConstraint(["line_id"], ["production_lines.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("line_id", "name", name="uq_cameras_line_name"),
    )
    op.create_index(op.f("ix_cameras_line_id"), "cameras", ["line_id"], unique=False)


def downgrade() -> None:
    op.drop_index(op.f("ix_cameras_line_id"), table_name="cameras")
    op.drop_table("cameras")
    op.drop_index(op.f("ix_production_lines_factory_id"), table_name="production_lines")
    op.drop_table("production_lines")
    op.drop_index(op.f("ix_factories_name"), table_name="factories")
    op.drop_table("factories")
