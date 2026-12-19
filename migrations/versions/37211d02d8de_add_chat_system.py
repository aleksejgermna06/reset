"""Add chat system

Revision ID: 37211d02d8de
Revises: 67cf55b8210a
Create Date: 2026-05-05 14:07:53.730489

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision = '37211d02d8de'
down_revision = '67cf55b8210a'
branch_labels = None
depends_on = None


def upgrade():
    op.create_table('chat_rooms',
    sa.Column('id', sa.Integer(), nullable=False),
    sa.Column('request_id', sa.Integer(), nullable=False),
    sa.Column('client_id', sa.Integer(), nullable=False),
    sa.Column('expert_id', sa.Integer(), nullable=False),
    sa.Column('status', sa.String(length=20), nullable=True),
    sa.Column('last_message', sa.String(length=200), nullable=True),
    sa.Column('last_message_at', sa.DateTime(), nullable=True),
    sa.Column('last_message_sender_id', sa.Integer(), nullable=True),
    sa.Column('client_unread', sa.Integer(), nullable=True),
    sa.Column('expert_unread', sa.Integer(), nullable=True),
    sa.Column('created_at', sa.DateTime(), nullable=True),
    sa.Column('updated_at', sa.DateTime(), nullable=True),
    sa.ForeignKeyConstraint(['client_id'], ['users.id'], ),
    sa.ForeignKeyConstraint(['expert_id'], ['users.id'], ),
    sa.ForeignKeyConstraint(['last_message_sender_id'], ['users.id'], ),
    sa.ForeignKeyConstraint(['request_id'], ['requests.id'], ),
    sa.PrimaryKeyConstraint('id'),
    sa.UniqueConstraint('request_id')
    )
    with op.batch_alter_table('chat_rooms', schema=None) as batch_op:
        batch_op.create_index('idx_chat_rooms_client', ['client_id'], unique=False)
        batch_op.create_index('idx_chat_rooms_expert', ['expert_id'], unique=False)
        batch_op.create_index('idx_chat_rooms_request', ['request_id'], unique=False)
        batch_op.create_index('idx_chat_rooms_status', ['status'], unique=False)
        batch_op.create_index('idx_chat_rooms_updated', ['updated_at'], unique=False)

    op.create_table('messages',
    sa.Column('id', sa.Integer(), nullable=False),
    sa.Column('room_id', sa.Integer(), nullable=False),
    sa.Column('sender_id', sa.Integer(), nullable=False),
    sa.Column('message_type', sa.String(length=20), nullable=True),
    sa.Column('content', sa.Text(), nullable=False),
    sa.Column('meta_data', sa.JSON(), nullable=True),
    sa.Column('is_read', sa.Boolean(), nullable=True),
    sa.Column('is_deleted', sa.Boolean(), nullable=True),
    sa.Column('is_edited', sa.Boolean(), nullable=True),
    sa.Column('read_at', sa.DateTime(), nullable=True),
    sa.Column('edited_at', sa.DateTime(), nullable=True),
    sa.Column('created_at', sa.DateTime(), nullable=True),
    sa.ForeignKeyConstraint(['room_id'], ['chat_rooms.id'], ),
    sa.ForeignKeyConstraint(['sender_id'], ['users.id'], ),
    sa.PrimaryKeyConstraint('id')
    )
    with op.batch_alter_table('messages', schema=None) as batch_op:
        batch_op.create_index('idx_messages_created', ['created_at'], unique=False)
        batch_op.create_index('idx_messages_room', ['room_id'], unique=False)
        batch_op.create_index('idx_messages_room_created', ['room_id', 'created_at'], unique=False)
        batch_op.create_index('idx_messages_sender', ['sender_id'], unique=False)
        batch_op.create_index(batch_op.f('ix_messages_created_at'), ['created_at'], unique=False)


def downgrade():
    with op.batch_alter_table('messages', schema=None) as batch_op:
        batch_op.drop_index(batch_op.f('ix_messages_created_at'))
        batch_op.drop_index('idx_messages_sender')
        batch_op.drop_index('idx_messages_room_created')
        batch_op.drop_index('idx_messages_room')
        batch_op.drop_index('idx_messages_created')

    op.drop_table('messages')

    with op.batch_alter_table('chat_rooms', schema=None) as batch_op:
        batch_op.drop_index('idx_chat_rooms_updated')
        batch_op.drop_index('idx_chat_rooms_status')
        batch_op.drop_index('idx_chat_rooms_request')
        batch_op.drop_index('idx_chat_rooms_expert')
        batch_op.drop_index('idx_chat_rooms_client')

    op.drop_table('chat_rooms')