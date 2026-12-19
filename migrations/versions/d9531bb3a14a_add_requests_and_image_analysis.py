"""Add requests and image analysis

Revision ID: d9531bb3a14a
Revises: 9040432874c8
Create Date: 2026-03-31 10:49:47.377554

"""
import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision = "d9531bb3a14a"
down_revision = "9040432874c8"
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "requests",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("client_id", sa.Integer(), nullable=False),
        sa.Column(
            "status",
            sa.Enum(
                "new",
                "proposals_received",
                "expert_selected",
                "in_progress",
                "diagnosed",
                "closed",
                "follow_up_needed",
                name="request_status_enum",
            ),
            nullable=False,
        ),
        sa.Column("description", sa.Text(), nullable=False),
        sa.Column(
            "care_conditions", postgresql.JSONB(astext_type=sa.Text()), nullable=False
        ),
        sa.Column(
            "payment_status",
            sa.Enum("paid", "unpaid", "refunded", name="payment_status_enum"),
            nullable=False,
        ),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.Column("updated_at", sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(["client_id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    with op.batch_alter_table("requests", schema=None) as batch_op:
        batch_op.create_index(
            batch_op.f("ix_requests_client_id"), ["client_id"], unique=False
        )
        batch_op.create_index(
            batch_op.f("ix_requests_payment_status"), ["payment_status"], unique=False
        )
        batch_op.create_index(
            batch_op.f("ix_requests_status"), ["status"], unique=False
        )

    op.create_table(
        "request_photos",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("request_id", sa.Integer(), nullable=False),
        sa.Column("s3_url", sa.String(length=500), nullable=False),
        sa.Column("thumbnail_url", sa.String(length=500), nullable=True),
        sa.Column("is_main", sa.Boolean(), nullable=False),
        sa.Column("uploaded_at", sa.DateTime(), nullable=False),
        sa.Column(
            "ml_status",
            sa.Enum(
                "pending",
                "processing",
                "done",
                "failed",
                name="request_photo_ml_status_enum",
            ),
            nullable=False,
        ),
        sa.Column(
            "primary_diseases", postgresql.JSONB(astext_type=sa.Text()), nullable=True
        ),
        sa.Column("analysis_report", sa.Text(), nullable=True),
        sa.ForeignKeyConstraint(["request_id"], ["requests.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    with op.batch_alter_table("request_photos", schema=None) as batch_op:
        batch_op.create_index(
            batch_op.f("ix_request_photos_is_main"), ["is_main"], unique=False
        )
        batch_op.create_index(
            batch_op.f("ix_request_photos_ml_status"), ["ml_status"], unique=False
        )
        batch_op.create_index(
            batch_op.f("ix_request_photos_request_id"), ["request_id"], unique=False
        )
        batch_op.create_index(
            batch_op.f("ix_request_photos_s3_url"), ["s3_url"], unique=False
        )

def downgrade():
    with op.batch_alter_table("request_photos", schema=None) as batch_op:
        batch_op.drop_index(batch_op.f("ix_request_photos_s3_url"))
        batch_op.drop_index(batch_op.f("ix_request_photos_request_id"))
        batch_op.drop_index(batch_op.f("ix_request_photos_ml_status"))
        batch_op.drop_index(batch_op.f("ix_request_photos_is_main"))

    op.drop_table("request_photos")
    with op.batch_alter_table("requests", schema=None) as batch_op:
        batch_op.drop_index(batch_op.f("ix_requests_status"))
        batch_op.drop_index(batch_op.f("ix_requests_payment_status"))
        batch_op.drop_index(batch_op.f("ix_requests_client_id"))

    op.drop_table("requests")
