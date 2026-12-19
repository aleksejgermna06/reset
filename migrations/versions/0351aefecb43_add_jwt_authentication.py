"""Add JWT authentication

Revision ID: 0351aefecb43
Revises: 6d927c6b78a4
Create Date: 2026-03-30 14:45:59.170431

"""
import sqlalchemy as sa
from alembic import op

revision = "0351aefecb43"
down_revision = "6d927c6b78a4"
branch_labels = None
depends_on = None


def upgrade():
    with op.batch_alter_table("users", schema=None) as batch_op:
        batch_op.drop_column("avg_rating")

def downgrade():
    with op.batch_alter_table("users", schema=None) as batch_op:
        batch_op.add_column(
            sa.Column(
                "avg_rating",
                sa.DOUBLE_PRECISION(precision=53),
                autoincrement=False,
                nullable=True,
            )
        )
