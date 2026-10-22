"""add_telegram_stars_fields

Revision ID: 41233e376d3d
Revises: 9be7e9f0fe35
Create Date: 2026-05-21 11:29:17.952478

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = '41233e376d3d'
down_revision = '9be7e9f0fe35'
branch_labels = None
depends_on = None


def upgrade():
    # Только добавление полей в financial_transactions
    with op.batch_alter_table('financial_transactions', schema=None) as batch_op:
        batch_op.add_column(sa.Column('telegram_charge_id', sa.String(length=255), nullable=True))
        batch_op.add_column(sa.Column('telegram_stars_amount', sa.Integer(), nullable=True))


def downgrade():
    with op.batch_alter_table('financial_transactions', schema=None) as batch_op:
        batch_op.drop_column('telegram_stars_amount')
        batch_op.drop_column('telegram_charge_id')