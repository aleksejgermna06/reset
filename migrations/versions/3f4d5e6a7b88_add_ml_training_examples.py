"""Add ml_training_examples table

Revision ID: 3f4d5e6a7b88
Revises: 7c2c0d3b9f11
Create Date: 2026-08-04 00:00:00.000000
"""

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql


revision = "3f4d5e6a7b88"
down_revision = "7c2c0d3b9f11"
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "ml_training_examples",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("request_id", sa.Integer(), nullable=False),
        sa.Column("photo_id", sa.Integer(), nullable=False),
        sa.Column('used_for_training', sa.Boolean(), nullable=True),
        sa.Column("diagnosis_id", sa.Integer(), nullable=False),
        sa.Column("expert_id", sa.Integer(), nullable=False),
        sa.Column("image_url", sa.String(length=500), nullable=True),
        sa.Column("ai_predictions", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("ai_top_prediction", sa.String(length=255), nullable=True),
        sa.Column("expert_label", sa.String(length=255), nullable=False),
        sa.Column("was_corrected", sa.Boolean(), server_default=sa.text("false"), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.Column("trained_at", sa.DateTime(), nullable=True),
        sa.ForeignKeyConstraint(["diagnosis_id"], ["diagnoses.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["expert_id"], ["users.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["photo_id"], ["request_photos.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["request_id"], ["requests.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_ml_training_examples_request_id", "ml_training_examples", ["request_id"])
    op.create_index("ix_ml_training_examples_photo_id", "ml_training_examples", ["photo_id"])
    op.create_index("ix_ml_training_examples_diagnosis_id", "ml_training_examples", ["diagnosis_id"])
    op.create_index("ix_ml_training_examples_expert_id", "ml_training_examples", ["expert_id"])
    op.create_index("ix_ml_training_examples_ai_top_prediction", "ml_training_examples", ["ai_top_prediction"])
    op.create_index("ix_ml_training_examples_expert_label", "ml_training_examples", ["expert_label"])
    op.create_index("ix_ml_training_examples_was_corrected", "ml_training_examples", ["was_corrected"])
    op.create_index("ix_ml_training_examples_trained_at", "ml_training_examples", ["trained_at"])


def downgrade():
    op.drop_index("ix_ml_training_examples_trained_at", table_name="ml_training_examples")
    op.drop_index("ix_ml_training_examples_was_corrected", table_name="ml_training_examples")
    op.drop_index("ix_ml_training_examples_expert_label", table_name="ml_training_examples")
    op.drop_index("ix_ml_training_examples_ai_top_prediction", table_name="ml_training_examples")
    op.drop_index("ix_ml_training_examples_expert_id", table_name="ml_training_examples")
    op.drop_index("ix_ml_training_examples_diagnosis_id", table_name="ml_training_examples")
    op.drop_index("ix_ml_training_examples_photo_id", table_name="ml_training_examples")
    op.drop_index("ix_ml_training_examples_request_id", table_name="ml_training_examples")
    op.drop_table("ml_training_examples")

