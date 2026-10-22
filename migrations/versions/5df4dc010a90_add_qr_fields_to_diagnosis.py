"""add_qr_fields_to_diagnosis

Revision ID: 5df4dc010a90
Revises: 0ce239a97990
Create Date: 2026-05-22 08:59:40.104691

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = '5df4dc010a90'
down_revision = '0ce239a97990'
branch_labels = None
depends_on = None


def upgrade():
    # Только добавление полей в diagnoses
    with op.batch_alter_table('diagnoses', schema=None) as batch_op:
        batch_op.add_column(sa.Column('qr_token', sa.String(length=64), nullable=True))
        batch_op.add_column(sa.Column('plant_name', sa.String(length=200), nullable=True))
        batch_op.create_unique_constraint('uq_diagnoses_qr_token', ['qr_token'])


def downgrade():
    with op.batch_alter_table('diagnoses', schema=None) as batch_op:
        batch_op.drop_constraint('uq_diagnoses_qr_token', type_='unique')
        batch_op.drop_column('plant_name')
        batch_op.drop_column('qr_token')