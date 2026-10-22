"""add moderation fields to users

Revision ID: f199de69e33f
Revises: 3f4d5e6a7b88
Create Date: 2026-08-04 10:57:01.250957

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = 'f199de69e33f'
down_revision = '3f4d5e6a7b88'
branch_labels = None
depends_on = None


def upgrade():
    from alembic import op
    from sqlalchemy import inspect

    inspector = inspect(op.get_bind())
    if 'ml_training_examples' not in inspector.get_table_names():
        op.create_table('ml_training_examples',
                    sa.Column('id', sa.Integer(), nullable=False),
                    sa.Column('request_id', sa.Integer(), nullable=False),
                    sa.Column('photo_id', sa.Integer(), nullable=False),
                    sa.Column('ai_prediction', sa.JSON(), nullable=False),
                    sa.Column('expert_diagnosis', sa.String(), nullable=False),
                    sa.Column('was_corrected', sa.Boolean(), nullable=True, server_default='false'),
                    sa.Column('created_at', sa.DateTime(), nullable=True, server_default=sa.text('now()')),
                    sa.Column('used_for_training', sa.Boolean(), nullable=True, server_default='false'),
                    sa.Column('used_at', sa.DateTime(), nullable=True),
                    sa.ForeignKeyConstraint(['request_id'], ['requests.id'], name='fk_ml_training_examples_request_id'),
                    sa.ForeignKeyConstraint(['photo_id'], ['request_photos.id'],
                                            name='fk_ml_training_examples_photo_id'),
                    sa.PrimaryKeyConstraint('id')
                    )

    # Индексы
    op.create_index('ix_ml_training_examples_request_id', 'ml_training_examples', ['request_id'])
    op.create_index('ix_ml_training_examples_photo_id', 'ml_training_examples', ['photo_id'])
    op.create_index('ix_ml_training_examples_used_for_training', 'ml_training_examples', ['used_for_training'])
    op.create_index('ix_ml_training_examples_was_corrected', 'ml_training_examples', ['was_corrected'])

    with op.batch_alter_table('users', schema=None) as batch_op:
        batch_op.add_column(sa.Column('is_blocked', sa.Boolean(), nullable=True, server_default='false'))
        batch_op.add_column(sa.Column('block_reason', sa.Text(), nullable=True))
        batch_op.add_column(sa.Column('blocked_at', sa.DateTime(), nullable=True))
        batch_op.add_column(sa.Column('is_muted', sa.Boolean(), nullable=True, server_default='false'))
        batch_op.add_column(sa.Column('muted_until', sa.DateTime(), nullable=True))


def downgrade():
    with op.batch_alter_table('users', schema=None) as batch_op:
        batch_op.drop_column('muted_until')
        batch_op.drop_column('is_muted')
        batch_op.drop_column('blocked_at')
        batch_op.drop_column('block_reason')
        batch_op.drop_column('is_blocked')

    op.drop_index('ix_ml_training_examples_was_corrected', 'ml_training_examples')
    op.drop_index('ix_ml_training_examples_used_for_training', 'ml_training_examples')
    op.drop_index('ix_ml_training_examples_photo_id', 'ml_training_examples')
    op.drop_index('ix_ml_training_examples_request_id', 'ml_training_examples')
    op.drop_table('ml_training_examples')