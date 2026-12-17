"""Create telegram_integrations table

Revision ID: 9be7e9f0fe35
Revises: 12f03313d1c4
Create Date: 2026-05-20 09:57:24.493704

"""
from alembic import op
import sqlalchemy as sa


revision = '9be7e9f0fe35'
down_revision = '12f03313d1c4'
branch_labels = None
depends_on = None


def upgrade():
    op.create_table('telegram_integrations',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('user_id', sa.Integer(), nullable=False),
        sa.Column('chat_id', sa.String(length=50), nullable=False),
        sa.Column('is_active', sa.Boolean(), nullable=True, default=True),
        sa.Column('verification_code', sa.String(length=10), nullable=True),
        sa.Column('verification_expires_at', sa.DateTime(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=True, server_default=sa.text('CURRENT_TIMESTAMP')),
        sa.Column('verified_at', sa.DateTime(), nullable=True),
        sa.Column('updated_at', sa.DateTime(), nullable=True, onupdate=sa.text('CURRENT_TIMESTAMP')),
        sa.Column('notifications_sent', sa.Integer(), nullable=True, default=0),
        sa.Column('notifications_failed', sa.Integer(), nullable=True, default=0),
        sa.Column('last_notification_at', sa.DateTime(), nullable=True),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('user_id'),
        sa.UniqueConstraint('chat_id')
    )
    op.create_index('ix_telegram_integrations_user_id', 'telegram_integrations', ['user_id'])
    op.create_index('ix_telegram_integrations_chat_id', 'telegram_integrations', ['chat_id'])
    op.create_index('ix_telegram_integrations_is_active', 'telegram_integrations', ['is_active'])


def downgrade():
    op.drop_index('ix_telegram_integrations_is_active', table_name='telegram_integrations')
    op.drop_index('ix_telegram_integrations_chat_id', table_name='telegram_integrations')
    op.drop_index('ix_telegram_integrations_user_id', table_name='telegram_integrations')
    op.drop_table('telegram_integrations')