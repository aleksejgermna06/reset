"""add satellite tables

Revision ID: 5c2f3181df51
Revises: f199de69e33f
Create Date: 2026-08-27 12:29:24.243367

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = '5c2f3181df51'
down_revision = 'f199de69e33f'
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        'satellite_fields',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('user_id', sa.Integer(), nullable=False),
        sa.Column('name', sa.String(length=100), nullable=False),
        sa.Column('geometry', sa.Text(), nullable=False),
        sa.Column('created_at', sa.DateTime(), nullable=True),
        sa.Column('updated_at', sa.DateTime(), nullable=True),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ),
        sa.PrimaryKeyConstraint('id')
    )

    op.create_table(
        'satellite_scans',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('field_id', sa.Integer(), nullable=False),
        sa.Column('ndvi', sa.Float(), nullable=True),
        sa.Column('ndre', sa.Float(), nullable=True),
        sa.Column('evi', sa.Float(), nullable=True),
        sa.Column('cloud_cover', sa.Float(), nullable=True),
        sa.Column('risk_level', sa.String(length=20), nullable=True),
        sa.Column('scan_date', sa.DateTime(), nullable=False),
        sa.Column('created_at', sa.DateTime(), nullable=True),
        sa.ForeignKeyConstraint(['field_id'], ['satellite_fields.id'], ),
        sa.PrimaryKeyConstraint('id')
    )

    op.create_table(
        'satellite_weather',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('field_id', sa.Integer(), nullable=False),
        sa.Column('temperature', sa.Float(), nullable=True),
        sa.Column('precipitation', sa.Float(), nullable=True),
        sa.Column('humidity', sa.Float(), nullable=True),
        sa.Column('wind_speed', sa.Float(), nullable=True),
        sa.Column('recorded_at', sa.DateTime(), nullable=True),
        sa.ForeignKeyConstraint(['field_id'], ['satellite_fields.id'], ),
        sa.PrimaryKeyConstraint('id')
    )

    op.create_index('ix_satellite_scans_field_id', 'satellite_scans', ['field_id'])
    op.create_index('ix_satellite_weather_field_id', 'satellite_weather', ['field_id'])


def downgrade():
    op.drop_table('satellite_weather')
    op.drop_table('satellite_scans')
    op.drop_table('satellite_fields')
