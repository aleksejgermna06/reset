import uuid

from app import db
from app.sync.enums import CrdtDocType
from app.utils.time import utc_now


def _new_doc_id() -> str:
    return str(uuid.uuid4())


class CrdtDocument(db.Model):
    __tablename__ = "crdt_documents"

    id = db.Column(db.String(36), primary_key=True, default=_new_doc_id)
    doc_type = db.Column(db.String(32), nullable=False, index=True)
    scope_key = db.Column(db.String(128), nullable=False, index=True)
    owner_id = db.Column(
        db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    request_id = db.Column(
        db.Integer, db.ForeignKey("requests.id", ondelete="CASCADE"), nullable=True, index=True
    )
    merged_state = db.Column(db.JSON, nullable=False, default=dict)
    version_clock = db.Column(db.BigInteger, nullable=False, default=0)
    finalized_at = db.Column(db.DateTime, nullable=True)
    created_at = db.Column(db.DateTime, default=utc_now, nullable=False)
    updated_at = db.Column(db.DateTime, default=utc_now, onupdate=utc_now, nullable=False)

    operations = db.relationship(
        "CrdtOperation",
        back_populates="document",
        cascade="all, delete-orphan",
        order_by="CrdtOperation.lamport.asc()",
    )

    __table_args__ = (
        db.UniqueConstraint("doc_type", "scope_key", name="uq_crdt_doc_type_scope"),
    )

    @property
    def doc_type_enum(self) -> CrdtDocType:
        return CrdtDocType(self.doc_type)

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "doc_type": self.doc_type,
            "scope_key": self.scope_key,
            "owner_id": self.owner_id,
            "request_id": self.request_id,
            "merged_state": self.merged_state or {},
            "version_clock": self.version_clock,
            "finalized_at": self.finalized_at.isoformat() if self.finalized_at else None,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }


class CrdtOperation(db.Model):
    __tablename__ = "crdt_operations"

    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    document_id = db.Column(
        db.String(36),
        db.ForeignKey("crdt_documents.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    actor_id = db.Column(db.Integer, nullable=False, index=True)
    node_id = db.Column(db.String(64), nullable=False)
    lamport = db.Column(db.BigInteger, nullable=False)
    op_type = db.Column(db.String(16), nullable=False, default="set")
    field_key = db.Column(db.String(128), nullable=False)
    value = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=utc_now, nullable=False)

    document = db.relationship("CrdtDocument", back_populates="operations")

    __table_args__ = (
        db.UniqueConstraint(
            "document_id", "node_id", "lamport", "field_key",
            name="uq_crdt_op_replica",
        ),
        db.Index("ix_crdt_ops_doc_lamport", "document_id", "lamport"),
    )

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "document_id": self.document_id,
            "actor_id": self.actor_id,
            "node_id": self.node_id,
            "lamport": self.lamport,
            "op_type": self.op_type,
            "field": self.field_key,
            "field_key": self.field_key,
            "value": self.value,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }
