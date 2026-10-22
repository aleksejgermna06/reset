"""Add completed to request_status_enum

Revision ID: 484668c4ece1
Revises: 1d86de587a0b
Create Date: 2026-04-28 07:20:26.158643

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = '484668c4ece1'
down_revision = '1d86de587a0b'
branch_labels = None
depends_on = None


def upgrade():
    # Добавляем новое значение 'completed' в ENUM
    op.execute("ALTER TYPE request_status_enum ADD VALUE 'completed'")

def downgrade():
    # PostgreSQL не позволяет просто удалить значение из ENUM
    # Для отката нужно создать новый тип без 'completed'
    pass

    # ### end Alembic commands ###
