"""add_transcription_to_complaints

Revision ID: 0ce239a97990
Revises: 7f1073b59900
Create Date: 2026-05-22 07:29:29.608803

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = '0ce239a97990'
down_revision = '7f1073b59900'
branch_labels = None
depends_on = None


def upgrade():
    with op.batch_alter_table('complaints', schema=None) as batch_op:
        batch_op.add_column(sa.Column('transcription', sa.Text(), nullable=True))


def downgrade():
    with op.batch_alter_table('complaints', schema=None) as batch_op:
        batch_op.drop_column('transcription')