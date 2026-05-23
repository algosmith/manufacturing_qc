"""add qc inspection tables

Revision ID: 20260517_0002
Revises: 20260504_0001
Create Date: 2026-05-17
"""
import sqlalchemy as sa
from alembic import op

revision = "20260517_0002"
down_revision = "20260504_0001"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "inspection_results",
        sa.Column("id", sa.String(36), nullable=False),
        sa.Column("camera_id", sa.String(36), nullable=False),
        sa.Column("captured_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("frame_s3_key", sa.Text(), nullable=True),
        sa.Column(
            "stage",
            sa.String(32),
            nullable=False,
            server_default="vlm_pending",
        ),
        sa.Column("yolo_flagged", sa.Boolean(), nullable=False, server_default="true"),
        sa.Column("yolo_confidence_max", sa.Float(), nullable=True),
        sa.Column("quality_score", sa.Float(), nullable=True),
        sa.Column("defect_count", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("passed", sa.Boolean(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.ForeignKeyConstraint(["camera_id"], ["cameras.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_inspection_results_camera_id", "inspection_results", ["camera_id"])
    op.create_index("ix_inspection_results_captured_at", "inspection_results", ["captured_at"])
    op.create_index("ix_inspection_results_stage", "inspection_results", ["stage"])

    op.create_table(
        "defects",
        sa.Column("id", sa.String(36), nullable=False),
        sa.Column("inspection_id", sa.String(36), nullable=False),
        sa.Column("defect_type", sa.String(64), nullable=False),
        sa.Column("yolo_confidence", sa.Float(), nullable=False),
        sa.Column("bbox_x", sa.Float(), nullable=True),
        sa.Column("bbox_y", sa.Float(), nullable=True),
        sa.Column("bbox_w", sa.Float(), nullable=True),
        sa.Column("bbox_h", sa.Float(), nullable=True),
        sa.Column("vlm_confirmed", sa.Boolean(), nullable=True),
        sa.Column("vlm_severity", sa.String(32), nullable=True),
        sa.Column("vlm_description", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.ForeignKeyConstraint(["inspection_id"], ["inspection_results.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_defects_inspection_id", "defects", ["inspection_id"])
    op.create_index("ix_defects_type", "defects", ["defect_type"])

    op.create_table(
        "alerts",
        sa.Column("id", sa.String(36), nullable=False),
        sa.Column("camera_id", sa.String(36), nullable=False),
        sa.Column("inspection_id", sa.String(36), nullable=True),
        sa.Column("alert_type", sa.String(64), nullable=False),
        sa.Column("severity", sa.String(32), nullable=False),
        sa.Column("message", sa.Text(), nullable=False),
        sa.Column("acknowledged", sa.Boolean(), nullable=False, server_default="false"),
        sa.Column("acknowledged_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.ForeignKeyConstraint(["camera_id"], ["cameras.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["inspection_id"], ["inspection_results.id"], ondelete="SET NULL"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_alerts_camera_id", "alerts", ["camera_id"])
    op.create_index("ix_alerts_acknowledged", "alerts", ["acknowledged"])
    op.create_index("ix_alerts_created_at", "alerts", ["created_at"])

    op.create_table(
        "quality_thresholds",
        sa.Column("id", sa.String(36), nullable=False),
        sa.Column("line_id", sa.String(36), nullable=False),
        sa.Column("defect_type", sa.String(64), nullable=True),
        sa.Column("max_defects_per_hour", sa.Integer(), nullable=False, server_default="10"),
        sa.Column("yolo_confidence_threshold", sa.Float(), nullable=False, server_default="0.5"),
        sa.Column("severity_filter", sa.String(32), nullable=True),
        sa.Column("enabled", sa.Boolean(), nullable=False, server_default="true"),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.ForeignKeyConstraint(["line_id"], ["production_lines.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_quality_thresholds_line_id", "quality_thresholds", ["line_id"])

    op.create_table(
        "camera_stats_hourly",
        sa.Column("id", sa.String(36), nullable=False),
        sa.Column("camera_id", sa.String(36), nullable=False),
        sa.Column("hour_bucket", sa.DateTime(timezone=True), nullable=False),
        sa.Column("frames_flagged", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("defect_count", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("avg_quality_score", sa.Float(), nullable=True),
        sa.Column("pass_rate", sa.Float(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.ForeignKeyConstraint(["camera_id"], ["cameras.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("camera_id", "hour_bucket", name="uq_camera_stats_camera_hour"),
    )
    op.create_index("ix_camera_stats_hourly_camera_id", "camera_stats_hourly", ["camera_id"])
    op.create_index("ix_camera_stats_hourly_hour_bucket", "camera_stats_hourly", ["hour_bucket"])


def downgrade() -> None:
    op.drop_index("ix_camera_stats_hourly_hour_bucket", table_name="camera_stats_hourly")
    op.drop_index("ix_camera_stats_hourly_camera_id", table_name="camera_stats_hourly")
    op.drop_table("camera_stats_hourly")

    op.drop_index("ix_quality_thresholds_line_id", table_name="quality_thresholds")
    op.drop_table("quality_thresholds")

    op.drop_index("ix_alerts_created_at", table_name="alerts")
    op.drop_index("ix_alerts_acknowledged", table_name="alerts")
    op.drop_index("ix_alerts_camera_id", table_name="alerts")
    op.drop_table("alerts")

    op.drop_index("ix_defects_type", table_name="defects")
    op.drop_index("ix_defects_inspection_id", table_name="defects")
    op.drop_table("defects")

    op.drop_index("ix_inspection_results_stage", table_name="inspection_results")
    op.drop_index("ix_inspection_results_captured_at", table_name="inspection_results")
    op.drop_index("ix_inspection_results_camera_id", table_name="inspection_results")
    op.drop_table("inspection_results")
