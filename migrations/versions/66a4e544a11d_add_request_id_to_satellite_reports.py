"""add request_id to satellite_reports

Revision ID: 66a4e544a11d
Revises: a4cdbe281ab4
Create Date: 2026-10-06 09:36:10.723354

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision = '66a4e544a11d'
down_revision = 'a4cdbe281ab4'
branch_labels = None
depends_on = None


def upgrade():
    with op.batch_alter_table('satellite_reports', schema=None) as batch_op:
        batch_op.add_column(sa.Column('request_id', sa.Integer(), nullable=True))
        batch_op.create_index(
            batch_op.f('ix_satellite_reports_request_id'),
            ['request_id'],
            unique=False
        )
        batch_op.create_foreign_key(
            'fk_satellite_reports_request_id',
            'requests',
            ['request_id'],
            ['id'],
            ondelete='SET NULL'
        )

def downgrade():
    with op.batch_alter_table('satellite_reports', schema=None) as batch_op:
        batch_op.drop_constraint('fk_satellite_reports_request_id', type_='foreignkey')
        batch_op.drop_index(batch_op.f('ix_satellite_reports_request_id'))
        batch_op.drop_column('request_id')
