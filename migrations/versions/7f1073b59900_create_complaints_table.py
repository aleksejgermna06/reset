"""create_complaints_table

Revision ID: 7f1073b59900
Revises: 874555ca1004
Create Date: 2026-05-22 06:35:44.543840

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = '7f1073b59900'
down_revision = '874555ca1004'
branch_labels = None
depends_on = None


def upgrade():
    # Создаём таблицу complaints
    op.create_table('complaints',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('user_id', sa.Integer(), nullable=False),
        sa.Column('complaint_type', sa.String(length=50), nullable=False),
        sa.Column('target_id', sa.Integer(), nullable=True),
        sa.Column('text', sa.Text(), nullable=True),
        sa.Column('voice_note_url', sa.String(length=500), nullable=True),
        sa.Column('voice_note_duration', sa.Integer(), nullable=True),
        sa.Column('status', sa.String(length=50), nullable=True),
        sa.Column('admin_response', sa.Text(), nullable=True),
        sa.Column('resolved_at', sa.DateTime(), nullable=True),
        sa.Column('resolved_by', sa.Integer(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=True),
        sa.Column('updated_at', sa.DateTime(), nullable=True),
        sa.ForeignKeyConstraint(['resolved_by'], ['users.id'], ),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_complaints_status'), 'complaints', ['status'], unique=False)


def downgrade():
    op.drop_index(op.f('ix_complaints_status'), table_name='complaints')
    op.drop_table('complaints')