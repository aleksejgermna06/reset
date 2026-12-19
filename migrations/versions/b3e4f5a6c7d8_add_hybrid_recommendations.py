"""add_hybrid_recommendations

Revision ID: b3e4f5a6c7d8
Revises: f8a2c1d90e3b
Create Date: 2026-05-29 14:00:00.000000

"""
from alembic import op
import sqlalchemy as sa


revision = "b3e4f5a6c7d8"
down_revision = "f8a2c1d90e3b"
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "partner_plants",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("slug", sa.String(length=128), nullable=False),
        sa.Column("display_name", sa.String(length=255), nullable=False),
        sa.Column("species", sa.String(length=128), nullable=False),
        sa.Column("disease_label", sa.String(length=255), nullable=True),
        sa.Column("ml_class_label", sa.String(length=255), nullable=True),
        sa.Column("care_profile", sa.JSON(), nullable=False),
        sa.Column("partner_name", sa.String(length=128), nullable=True),
        sa.Column("partner_url", sa.String(length=512), nullable=True),
        sa.Column("image_url", sa.String(length=512), nullable=True),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("is_active", sa.Boolean(), nullable=False),
        sa.Column("popularity_score", sa.Float(), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("slug"),
    )
    with op.batch_alter_table("partner_plants", schema=None) as batch_op:
        batch_op.create_index("ix_partner_plants_species", ["species"], unique=False)
        batch_op.create_index("ix_partner_plants_disease_label", ["disease_label"], unique=False)
        batch_op.create_index("ix_partner_plants_ml_class_label", ["ml_class_label"], unique=False)

    op.create_table(
        "treatment_checklists",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("title", sa.String(length=255), nullable=False),
        sa.Column("disease_label", sa.String(length=255), nullable=False),
        sa.Column("species", sa.String(length=128), nullable=True),
        sa.Column("steps", sa.JSON(), nullable=False),
        sa.Column("context_tags", sa.JSON(), nullable=False),
        sa.Column("success_rate", sa.Float(), nullable=False),
        sa.Column("source_cases", sa.Integer(), nullable=False),
        sa.Column("is_active", sa.Boolean(), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.PrimaryKeyConstraint("id"),
    )

    op.create_table(
        "recommendation_feedback",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("user_id", sa.Integer(), nullable=True),
        sa.Column("session_id", sa.String(length=64), nullable=True),
        sa.Column("item_type", sa.String(length=32), nullable=False),
        sa.Column("item_id", sa.String(length=128), nullable=False),
        sa.Column("feedback", sa.SmallInteger(), nullable=False),
        sa.Column("algorithm", sa.String(length=32), nullable=False),
        sa.Column("ab_variant", sa.String(length=16), nullable=False),
        sa.Column("request_id", sa.Integer(), nullable=True),
        sa.Column("context", sa.JSON(), nullable=True),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="SET NULL"),
        sa.PrimaryKeyConstraint("id"),
    )

    op.create_table(
        "recommendation_impressions",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("user_id", sa.Integer(), nullable=True),
        sa.Column("session_id", sa.String(length=64), nullable=True),
        sa.Column("ab_variant", sa.String(length=16), nullable=False),
        sa.Column("request_id", sa.Integer(), nullable=True),
        sa.Column("payload", sa.JSON(), nullable=True),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.PrimaryKeyConstraint("id"),
    )

    op.create_table(
        "recommendation_interactions",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("user_id", sa.Integer(), nullable=False),
        sa.Column("item_id", sa.String(length=128), nullable=False),
        sa.Column("item_type", sa.String(length=32), nullable=False),
        sa.Column("weight", sa.Float(), nullable=False),
        sa.Column("event_time", sa.DateTime(), nullable=False),
        sa.Column("request_id", sa.Integer(), nullable=True),
        sa.Column("meta", sa.JSON(), nullable=True),
        sa.PrimaryKeyConstraint("id"),
    )


def downgrade():
    op.drop_table("recommendation_interactions")
    op.drop_table("recommendation_impressions")
    op.drop_table("recommendation_feedback")
    op.drop_table("treatment_checklists")
    op.drop_table("partner_plants")
