"""add satellite reports table

Revision ID: a4cdbe281ab4
Revises: 5c2f3181df51
Create Date: 2026-10-05 09:03:48.700190

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = 'a4cdbe281ab4'
down_revision = '5c2f3181df51'
branch_labels = None
depends_on = None


def upgrade():
    op.create_table('satellite_reports',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('user_id', sa.Integer(), nullable=False),
        sa.Column('field_id', sa.Integer(), nullable=True),
        sa.Column('culture', sa.String(length=50), nullable=False),
        sa.Column('symptoms', sa.Text(), nullable=False, server_default='[]'),
        sa.Column('text', sa.Text(), nullable=False, server_default=''),
        sa.Column('lat', sa.Float(), nullable=False),
        sa.Column('lng', sa.Float(), nullable=False),
        sa.Column('photo_path', sa.String(length=255), nullable=True),
        sa.Column('status', sa.String(length=20), nullable=False, server_default='new'),
        sa.Column('expert_id', sa.Integer(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=True),
        sa.Column('updated_at', sa.DateTime(), nullable=True),
        sa.ForeignKeyConstraint(['expert_id'], ['users.id']),
        sa.ForeignKeyConstraint(['field_id'], ['satellite_fields.id']),
        sa.ForeignKeyConstraint(['user_id'], ['users.id']),
        sa.PrimaryKeyConstraint('id')
    )


def downgrade():
    op.drop_table('satellite_reports')
    # ### end Alembic commands ###
