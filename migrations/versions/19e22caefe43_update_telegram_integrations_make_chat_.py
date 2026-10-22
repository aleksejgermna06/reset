"""update_telegram_integrations_make_chat_id_nullable

Revision ID: 19e22caefe43
Revises: 12f03313d1c4
Create Date: 2026-05-20 13:55:00.000000

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = '19e22caefe43'
down_revision = '12f03313d1c4'
branch_labels = None
depends_on = None


def upgrade():
    # Только изменения для telegram_integrations
    op.alter_column('telegram_integrations', 'chat_id',
                    existing_type=sa.String(length=50),
                    nullable=True)
    op.alter_column('telegram_integrations', 'is_active',
                    existing_type=sa.Boolean(),
                    server_default='false')


def downgrade():
    op.alter_column('telegram_integrations', 'chat_id',
                    existing_type=sa.String(length=50),
                    nullable=False)
    op.alter_column('telegram_integrations', 'is_active',
                    existing_type=sa.Boolean(),
                    server_default='true')