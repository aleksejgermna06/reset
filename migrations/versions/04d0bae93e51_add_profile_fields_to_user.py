"""add profile fields to user

Revision ID: 04d0bae93e51
Revises: ca88f2902a12
Create Date: 2026-04-07 08:30:52.157509

"""
import sqlalchemy as sa
from alembic import op

revision = "04d0bae93e51"
down_revision = "ca88f2902a12"
branch_labels = None
depends_on = None


def upgrade():
    op.drop_table("profiles")

    with op.batch_alter_table("request_photos", schema=None) as batch_op:
        batch_op.add_column(
            sa.Column("diagnostic_request_id", sa.Integer(), nullable=True)
        )
    op.execute("UPDATE request_photos SET diagnostic_request_id = request_id")

    with op.batch_alter_table("request_photos", schema=None) as batch_op:
        batch_op.alter_column("diagnostic_request_id", nullable=False)

        batch_op.drop_index(batch_op.f("ix_request_photos_request_id"))
        batch_op.create_index(
            batch_op.f("ix_request_photos_diagnostic_request_id"),
            ["diagnostic_request_id"],
            unique=False,
        )
        batch_op.drop_constraint(
            batch_op.f("request_photos_request_id_fkey"), type_="foreignkey"
        )
        batch_op.create_foreign_key(
            None, "requests", ["diagnostic_request_id"], ["id"], ondelete="CASCADE"
        )
        batch_op.drop_column("request_id")

    with op.batch_alter_table("users", schema=None) as batch_op:
        batch_op.add_column(
            sa.Column("full_name", sa.String(length=255), nullable=True)
        )
        batch_op.add_column(sa.Column("phone", sa.String(length=50), nullable=True))
        batch_op.add_column(sa.Column("avatar", sa.String(length=500), nullable=True))
        batch_op.add_column(sa.Column("bio", sa.Text(), nullable=True))

def downgrade():
    with op.batch_alter_table("users", schema=None) as batch_op:
        batch_op.drop_column("bio")
        batch_op.drop_column("avatar")
        batch_op.drop_column("phone")
        batch_op.drop_column("full_name")

    with op.batch_alter_table("request_photos", schema=None) as batch_op:
        batch_op.add_column(
            sa.Column("request_id", sa.INTEGER(), autoincrement=False, nullable=False)
        )
        batch_op.drop_constraint(None, type_="foreignkey")
        batch_op.create_foreign_key(
            batch_op.f("request_photos_request_id_fkey"),
            "requests",
            ["request_id"],
            ["id"],
            ondelete="CASCADE",
        )
        batch_op.drop_index(batch_op.f("ix_request_photos_diagnostic_request_id"))
        batch_op.create_index(
            batch_op.f("ix_request_photos_request_id"), ["request_id"], unique=False
        )
        batch_op.drop_column("diagnostic_request_id")

    op.create_table(
        "profiles",
        sa.Column("id", sa.INTEGER(), autoincrement=True, nullable=False),
        sa.Column("user_id", sa.INTEGER(), autoincrement=False, nullable=False),
        sa.Column(
            "full_name", sa.VARCHAR(length=255), autoincrement=False, nullable=True
        ),
        sa.Column("phone", sa.VARCHAR(length=50), autoincrement=False, nullable=True),
        sa.Column("avatar", sa.VARCHAR(length=500), autoincrement=False, nullable=True),
        sa.Column("bio", sa.TEXT(), autoincrement=False, nullable=True),
        sa.ForeignKeyConstraint(
            ["user_id"],
            ["users.id"],
            name=op.f("profiles_user_id_fkey"),
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("profiles_pkey")),
        sa.UniqueConstraint("user_id", name=op.f("profiles_user_id_key")),
    )
