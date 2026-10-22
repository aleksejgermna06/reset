"""add_crdt_sync_tables

Revision ID: f8a2c1d90e3b
Revises: a1b2c3d4e5f6
Create Date: 2026-05-29 12:00:00.000000

"""
from alembic import op
import sqlalchemy as sa


revision = "f8a2c1d90e3b"
down_revision = "a1b2c3d4e5f6"
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "crdt_documents",
        sa.Column("id", sa.String(length=36), nullable=False),
        sa.Column("doc_type", sa.String(length=32), nullable=False),
        sa.Column("scope_key", sa.String(length=128), nullable=False),
        sa.Column("owner_id", sa.Integer(), nullable=False),
        sa.Column("request_id", sa.Integer(), nullable=True),
        sa.Column("merged_state", sa.JSON(), nullable=False),
        sa.Column("version_clock", sa.BigInteger(), nullable=False),
        sa.Column("finalized_at", sa.DateTime(), nullable=True),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.Column("updated_at", sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(["owner_id"], ["users.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["request_id"], ["requests.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("doc_type", "scope_key", name="uq_crdt_doc_type_scope"),
    )
    with op.batch_alter_table("crdt_documents", schema=None) as batch_op:
        batch_op.create_index("ix_crdt_documents_doc_type", ["doc_type"], unique=False)
        batch_op.create_index("ix_crdt_documents_scope_key", ["scope_key"], unique=False)
        batch_op.create_index("ix_crdt_documents_owner_id", ["owner_id"], unique=False)
        batch_op.create_index("ix_crdt_documents_request_id", ["request_id"], unique=False)

    op.create_table(
        "crdt_operations",
        sa.Column("id", sa.String(length=36), nullable=False),
        sa.Column("document_id", sa.String(length=36), nullable=False),
        sa.Column("actor_id", sa.Integer(), nullable=False),
        sa.Column("node_id", sa.String(length=64), nullable=False),
        sa.Column("lamport", sa.BigInteger(), nullable=False),
        sa.Column("op_type", sa.String(length=16), nullable=False),
        sa.Column("field_key", sa.String(length=128), nullable=False),
        sa.Column("value", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(["document_id"], ["crdt_documents.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint(
            "document_id", "node_id", "lamport", "field_key",
            name="uq_crdt_op_replica",
        ),
    )
    with op.batch_alter_table("crdt_operations", schema=None) as batch_op:
        batch_op.create_index("ix_crdt_operations_document_id", ["document_id"], unique=False)
        batch_op.create_index("ix_crdt_operations_actor_id", ["actor_id"], unique=False)
        batch_op.create_index("ix_crdt_ops_doc_lamport", ["document_id", "lamport"], unique=False)


def downgrade():
    op.drop_table("crdt_operations")
    op.drop_table("crdt_documents")
