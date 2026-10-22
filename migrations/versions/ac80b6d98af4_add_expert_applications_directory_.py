"""Add expert_applications, directory_diseases, expert_rating_transaction tables

Revision ID: ac80b6d98af4
Revises: 2ffcb8cb43a7
Create Date: 2026-04-14 12:56:43.768481

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = 'ac80b6d98af4'
down_revision = '2ffcb8cb43a7'
branch_labels = None
depends_on = None


def upgrade():
    op.create_table('directory_diseases',
                    sa.Column('id', sa.Integer(), nullable=False),
                    sa.Column('name', sa.String(length=255), nullable=False),
                    sa.Column('description', sa.Text(), nullable=False),
                    sa.Column('symptoms', sa.Text(), nullable=False),
                    sa.Column('treatment_general', sa.Text(), nullable=False),
                    sa.PrimaryKeyConstraint('id'),
                    sa.UniqueConstraint('name')
                    )

    op.create_table('expert_applications',
                    sa.Column('id', sa.Integer(), nullable=False),
                    sa.Column('expert_id', sa.Integer(), nullable=False),
                    sa.Column('admin_id', sa.Integer(), nullable=True),
                    sa.Column('status', sa.Enum('pending', 'approved', 'declined', name='application_status_enum'),
                              nullable=False),  # ← новое имя
                    sa.Column('rejection_comment', sa.Text(), nullable=True),
                    sa.Column('created_at', sa.DateTime(), nullable=True),
                    sa.ForeignKeyConstraint(['admin_id'], ['users.id'], ondelete='SET NULL'),
                    sa.ForeignKeyConstraint(['expert_id'], ['users.id'], ondelete='CASCADE'),
                    sa.PrimaryKeyConstraint('id')
                    )

    op.create_table('expert_ratings',
                    sa.Column('id', sa.Integer(), nullable=False),
                    sa.Column('client_id', sa.Integer(), nullable=False),
                    sa.Column('expert_id', sa.Integer(), nullable=False),
                    sa.Column('request_id', sa.Integer(), nullable=False),
                    sa.Column('rating', sa.Integer(), nullable=False),
                    sa.Column('comment', sa.Text(), nullable=True),
                    sa.Column('created_at', sa.DateTime(), nullable=True),
                    sa.CheckConstraint('rating >= 1 AND rating <= 5', name='check_rating_range'),
                    sa.ForeignKeyConstraint(['client_id'], ['users.id'], ondelete='CASCADE'),
                    sa.ForeignKeyConstraint(['expert_id'], ['users.id'], ondelete='CASCADE'),
                    sa.ForeignKeyConstraint(['request_id'], ['requests.id'], ondelete='CASCADE'),
                    sa.PrimaryKeyConstraint('id'),
                    sa.UniqueConstraint('request_id')
                    )

    with op.batch_alter_table('expert_ratings', schema=None) as batch_op:
        batch_op.create_index(batch_op.f('ix_expert_ratings_expert_id'), ['expert_id'], unique=False)

    # Для транзакций тоже новые имена
    op.create_table('transactions',
                    sa.Column('id', sa.Integer(), nullable=False),
                    sa.Column('expert_id', sa.Integer(), nullable=False),
                    sa.Column('request_id', sa.Integer(), nullable=True),
                    sa.Column('amount', sa.Numeric(precision=10, scale=2), nullable=False),
                    sa.Column('type', sa.Enum('income', 'withdrawal', 'refund', name='transaction_type_enum_new'),
                              nullable=False),  # ← новое имя
                    sa.Column('status', sa.Enum('pending', 'completed', 'refunded', name='transaction_status_enum_new'),
                              nullable=False),  # ← новое имя
                    sa.Column('created_at', sa.DateTime(), nullable=True),
                    sa.ForeignKeyConstraint(['expert_id'], ['users.id'], ondelete='CASCADE'),
                    sa.ForeignKeyConstraint(['request_id'], ['requests.id'], ondelete='SET NULL'),
                    sa.PrimaryKeyConstraint('id')
                    )

    with op.batch_alter_table('transactions', schema=None) as batch_op:
        batch_op.create_index(batch_op.f('ix_transactions_expert_id'), ['expert_id'], unique=False)
        batch_op.create_index(batch_op.f('ix_transactions_status'), ['status'], unique=False)
        batch_op.create_index(batch_op.f('ix_transactions_type'), ['type'], unique=False)


def downgrade():
    with op.batch_alter_table('transactions', schema=None) as batch_op:
        batch_op.drop_index(batch_op.f('ix_transactions_type'))
        batch_op.drop_index(batch_op.f('ix_transactions_status'))
        batch_op.drop_index(batch_op.f('ix_transactions_expert_id'))

    op.drop_table('transactions')

    with op.batch_alter_table('expert_ratings', schema=None) as batch_op:
        batch_op.drop_index(batch_op.f('ix_expert_ratings_expert_id'))

    op.drop_table('expert_ratings')
    op.drop_table('expert_applications')
    op.drop_table('directory_diseases')