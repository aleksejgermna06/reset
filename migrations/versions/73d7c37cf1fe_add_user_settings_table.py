"""Add user_settings table

Revision ID: 73d7c37cf1fe
Revises: b3e4f5a6c7d8
Create Date: 2026-07-07 08:33:29.052735

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision = '73d7c37cf1fe'
down_revision = 'b3e4f5a6c7d8'
branch_labels = None
depends_on = None

def upgrade():
    # Создаем таблицу user_settings
    op.create_table('user_settings',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('user_id', sa.Integer(), nullable=False),
        sa.Column('voice_notifications', sa.Boolean(), server_default='1', nullable=False),
        sa.Column('text_notifications', sa.Boolean(), server_default='1', nullable=False),
        sa.Column('quiet_hours_enabled', sa.Boolean(), server_default='0', nullable=False),
        sa.Column('quiet_hours_start', sa.Integer(), server_default='22', nullable=False),
        sa.Column('quiet_hours_end', sa.Integer(), server_default='8', nullable=False),
        sa.Column('voice_language', sa.String(length=2), server_default='ru', nullable=False),
        sa.Column('voice_speed', sa.String(length=10), server_default='normal', nullable=False),
        sa.Column('notification_types', sa.JSON(),
                 server_default='{"status_change": true, "new_message": true, "payment": true, "reminder": true, "promotion": false}',
                 nullable=False),
        sa.Column('created_at', sa.DateTime(), server_default=sa.text('now()'), nullable=False),
        sa.Column('updated_at', sa.DateTime(), server_default=sa.text('now()'), nullable=False),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], name='user_settings_user_id_fkey'),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('user_id', name='user_settings_user_id_key')
    )

def downgrade():
    # Удаляем таблицу user_settings
    op.drop_table('user_settings')