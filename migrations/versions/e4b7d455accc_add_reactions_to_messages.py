"""Add reactions to messages

Revision ID: e4b7d455accc
Revises: 37211d02d8de
Create Date: 2026-05-06 11:55:59.467387

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = 'e4b7d455accc'
down_revision = '37211d02d8de'
branch_labels = None
depends_on = None


def upgrade():
    # ### только добавление reactions ###
    with op.batch_alter_table('messages', schema=None) as batch_op:
        batch_op.add_column(sa.Column('reactions', postgresql.JSONB(astext_type=sa.Text()), nullable=True))


def downgrade():
    # ### только удаление reactions ###
    with op.batch_alter_table('messages', schema=None) as batch_op:
        batch_op.drop_column('reactions')