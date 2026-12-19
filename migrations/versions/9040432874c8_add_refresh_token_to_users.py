"""Add refresh_token to users

Revision ID: 9040432874c8
Revises: 0351aefecb43
Create Date: 2026-03-30 16:01:06.698419

"""
import sqlalchemy as sa
from alembic import op

revision = "9040432874c8"
down_revision = "0351aefecb43"
branch_labels = None
depends_on = None


def upgrade():
    with op.batch_alter_table("users", schema=None) as batch_op:
        batch_op.add_column(
            sa.Column("refresh_token", sa.String(length=500), nullable=True)
        )
        batch_op.create_unique_constraint(None, ["refresh_token"])

def downgrade():
    with op.batch_alter_table("users", schema=None) as batch_op:
        batch_op.drop_constraint(None, type_="unique")
        batch_op.drop_column("refresh_token")
