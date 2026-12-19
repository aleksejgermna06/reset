"""add note to expert_applications

Revision ID: a1c3e5f7b9d2
Revises: 66a4e544a11d
Create Date: 2026-12-19 14:00:00
"""
from alembic import op
import sqlalchemy as sa

revision = 'a1c3e5f7b9d2'
down_revision = '66a4e544a11d'
branch_labels = None
depends_on = None


def upgrade():
    op.add_column('expert_applications', sa.Column('note', sa.Text(), nullable=True))


def downgrade():
    op.drop_column('expert_applications', 'note')
