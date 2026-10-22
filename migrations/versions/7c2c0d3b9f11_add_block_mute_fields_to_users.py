"""Add block/mute fields to users

Revision ID: 7c2c0d3b9f11
Revises: b605937a61e4
Create Date: 2026-08-04 00:00:00.000000
"""

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = "7c2c0d3b9f11"
down_revision = "b605937a61e4"
branch_labels = None
depends_on = None


def upgrade():
    with op.batch_alter_table("users", schema=None) as batch_op:
        batch_op.add_column(
            sa.Column(
                "is_blocked",
                sa.Boolean(),
                server_default=sa.text("false"),
                nullable=False,
            )
        )
        batch_op.add_column(sa.Column("block_reason", sa.String(length=500), nullable=True))
        batch_op.add_column(sa.Column("blocked_at", sa.DateTime(), nullable=True))

        batch_op.add_column(
            sa.Column(
                "is_muted",
                sa.Boolean(),
                server_default=sa.text("false"),
                nullable=False,
            )
        )
        batch_op.add_column(sa.Column("muted_until", sa.DateTime(), nullable=True))


def downgrade():
    with op.batch_alter_table("users", schema=None) as batch_op:
        batch_op.drop_column("muted_until")
        batch_op.drop_column("is_muted")
        batch_op.drop_column("blocked_at")
        batch_op.drop_column("block_reason")
        batch_op.drop_column("is_blocked")

