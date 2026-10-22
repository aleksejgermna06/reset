"""add_referral_system

Revision ID: 12f03313d1c4
Revises: e4b7d455accc
Create Date: 2026-05-12 07:18:18.457546

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = '12f03313d1c4'
down_revision = 'e4b7d455accc'
branch_labels = None
depends_on = None


def upgrade():
    # ### Создание таблицы referral_profiles ###
    op.create_table('referral_profiles',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('user_id', sa.Integer(), nullable=False),
        sa.Column('referrer_id', sa.Integer(), nullable=True),
        sa.Column('referral_code', sa.String(length=50), nullable=False),
        sa.Column('bonus_balance', sa.Numeric(precision=10, scale=2), nullable=True, server_default='0.00'),
        sa.Column('total_earned', sa.Numeric(precision=10, scale=2), nullable=True, server_default='0.00'),
        sa.Column('total_spent', sa.Numeric(precision=10, scale=2), nullable=True, server_default='0.00'),
        sa.Column('total_clicks', sa.Integer(), nullable=True, server_default='0'),
        sa.Column('total_conversions', sa.Integer(), nullable=True, server_default='0'),
        sa.Column('is_active', sa.Boolean(), nullable=True, server_default='1'),
        sa.Column('commission_percent', sa.Integer(), nullable=True, server_default='10'),
        sa.Column('created_at', sa.DateTime(), nullable=True),
        sa.Column('updated_at', sa.DateTime(), nullable=True),
        sa.ForeignKeyConstraint(['referrer_id'], ['users.id'], ),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('referral_code'),
        sa.UniqueConstraint('user_id')
    )

    # Индексы для referral_profiles
    op.create_index(op.f('ix_referral_profiles_referral_code'), 'referral_profiles', ['referral_code'], unique=True)
    op.create_index(op.f('ix_referral_profiles_user_id'), 'referral_profiles', ['user_id'], unique=False)

    # ### Создание таблицы bonus_transactions ###
    op.create_table('bonus_transactions',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('user_id', sa.Integer(), nullable=False),
        sa.Column('amount', sa.Numeric(precision=10, scale=2), nullable=False),
        sa.Column('balance_after', sa.Numeric(precision=10, scale=2), nullable=False),
        sa.Column('type', sa.String(length=50), nullable=False),
        sa.Column('status', sa.String(length=50), nullable=True, server_default='completed'),
        sa.Column('description', sa.String(length=500), nullable=True),
        sa.Column('reference_id', sa.Integer(), nullable=True),
        sa.Column('metadata', sa.JSON(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=True),
        sa.Column('completed_at', sa.DateTime(), nullable=True),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ),
        sa.PrimaryKeyConstraint('id')
    )

    # Индексы для bonus_transactions
    op.create_index(op.f('ix_bonus_transactions_user_id'), 'bonus_transactions', ['user_id'], unique=False)

    # ### Создание таблицы referral_clicks ###
    op.create_table('referral_clicks',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('referral_code', sa.String(length=50), nullable=False),
        sa.Column('referrer_id', sa.Integer(), nullable=False),
        sa.Column('ip_address', sa.String(length=45), nullable=True),
        sa.Column('user_agent', sa.String(length=500), nullable=True),
        sa.Column('converted', sa.Boolean(), nullable=True, server_default='0'),
        sa.Column('converted_user_id', sa.Integer(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=True),
        sa.ForeignKeyConstraint(['converted_user_id'], ['users.id'], ),
        sa.ForeignKeyConstraint(['referrer_id'], ['users.id'], ),
        sa.PrimaryKeyConstraint('id')
    )

    # Индексы для referral_clicks
    op.create_index(op.f('ix_referral_clicks_referral_code'), 'referral_clicks', ['referral_code'], unique=False)
    op.create_index(op.f('ix_referral_clicks_referrer_id'), 'referral_clicks', ['referrer_id'], unique=False)


def downgrade():
    # ### Удаление таблицы referral_clicks ###
    op.drop_index(op.f('ix_referral_clicks_referrer_id'), table_name='referral_clicks')
    op.drop_index(op.f('ix_referral_clicks_referral_code'), table_name='referral_clicks')
    op.drop_table('referral_clicks')

    # ### Удаление таблицы bonus_transactions ###
    op.drop_index(op.f('ix_bonus_transactions_user_id'), table_name='bonus_transactions')
    op.drop_table('bonus_transactions')

    # ### Удаление таблицы referral_profiles ###
    op.drop_index(op.f('ix_referral_profiles_user_id'), table_name='referral_profiles')
    op.drop_index(op.f('ix_referral_profiles_referral_code'), table_name='referral_profiles')
    op.drop_table('referral_profiles')