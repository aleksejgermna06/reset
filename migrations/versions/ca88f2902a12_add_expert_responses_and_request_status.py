"""add expert responses and request status

Revision ID: ca88f2902a12
Revises: d9531bb3a14a
Create Date: 2026-04-03 08:04:14.122891

"""
import sqlalchemy as sa
from alembic import op

revision = "ca88f2902a12"
down_revision = "d9531bb3a14a"
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "expert_responses",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("request_id", sa.Integer(), nullable=False),
        sa.Column("expert_id", sa.Integer(), nullable=False),
        sa.Column("cover_letter", sa.Text(), nullable=False),
        sa.Column("price", sa.Numeric(precision=10, scale=2), nullable=False),
        sa.Column(
            "status",
            sa.Enum("pending", "accepted", "declined", name="response_status_enum"),
            nullable=False,
        ),
        sa.Column("created_at", sa.DateTime(), nullable=True),
        sa.ForeignKeyConstraint(["expert_id"], ["users.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["request_id"], ["requests.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )


def downgrade():
    op.drop_table("expert_responses")
