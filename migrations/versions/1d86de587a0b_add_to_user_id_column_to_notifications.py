"""Rename user_id to to_user_id in notifications

Revision ID: 1d86de587a0b
Revises: ac80b6d98af4
Create Date: 2026-04-27 11:54:15.580425
"""

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = '1d86de587a0b'
down_revision = 'ac80b6d98af4'
branch_labels = None
depends_on = None


def upgrade():
    op.alter_column('notifications', 'user_id', new_column_name='to_user_id')

    # Переименовываем индекс, если нужно
    op.execute('ALTER INDEX ix_notifications_user_id RENAME TO ix_notifications_to_user_id')

    # Переименовываем внешний ключ (если нужно)
    op.execute('ALTER TABLE notifications RENAME CONSTRAINT notifications_user_id_fkey TO notifications_to_user_id_fkey')


def downgrade():
    # Возвращаем обратно
    op.alter_column('notifications', 'to_user_id', new_column_name='user_id')
    op.execute('ALTER INDEX ix_notifications_to_user_id RENAME TO ix_notifications_user_id')
    op.execute('ALTER TABLE notifications RENAME CONSTRAINT notifications_to_user_id_fkey TO notifications_user_id_fkey')