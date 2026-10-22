from typing import List, Optional

from app import db
from app.sync.enums import CrdtDocType
from app.sync.model import CrdtDocument, CrdtOperation


class CrdtSyncRepository:

    def find_document(
        self, doc_type: CrdtDocType, scope_key: str
    ) -> Optional[CrdtDocument]:
        return CrdtDocument.query.filter_by(
            doc_type=doc_type.value,
            scope_key=scope_key,
        ).first()

    def get_document(self, doc_id: str) -> Optional[CrdtDocument]:
        return CrdtDocument.query.get(doc_id)

    def create_document(
        self,
        doc_type: CrdtDocType,
        scope_key: str,
        owner_id: int,
        request_id: Optional[int] = None,
    ) -> CrdtDocument:
        doc = CrdtDocument(
            doc_type=doc_type.value,
            scope_key=scope_key,
            owner_id=owner_id,
            request_id=request_id,
            merged_state={},
            version_clock=0,
        )
        db.session.add(doc)
        db.session.flush()
        return doc

    def get_or_create_document(
        self,
        doc_type: CrdtDocType,
        scope_key: str,
        owner_id: int,
        request_id: Optional[int] = None,
    ) -> CrdtDocument:
        doc = self.find_document(doc_type, scope_key)
        if doc:
            return doc
        return self.create_document(doc_type, scope_key, owner_id, request_id)

    def list_operations_after(
        self, document_id: str, after_lamport: int = 0, limit: int = 500
    ) -> List[CrdtOperation]:
        return (
            CrdtOperation.query.filter(
                CrdtOperation.document_id == document_id,
                CrdtOperation.lamport > after_lamport,
            )
            .order_by(CrdtOperation.lamport.asc())
            .limit(limit)
            .all()
        )

    def operation_exists(
        self, document_id: str, node_id: str, lamport: int, field_key: str
    ) -> bool:
        return (
            CrdtOperation.query.filter_by(
                document_id=document_id,
                node_id=node_id,
                lamport=lamport,
                field_key=field_key,
            ).first()
            is not None
        )

    def add_operation(self, op: CrdtOperation) -> CrdtOperation:
        db.session.add(op)
        return op

    def update_document_state(
        self, doc: CrdtDocument, merged_state: dict, version_clock: int
    ) -> CrdtDocument:
        doc.merged_state = merged_state
        doc.version_clock = max(doc.version_clock, version_clock)
        return doc

    def mark_finalized(self, doc: CrdtDocument) -> CrdtDocument:
        from app.utils.time import utc_now

        doc.finalized_at = utc_now()
        return doc

    def list_pending_request_drafts(self, owner_id: int) -> List[CrdtDocument]:
        return (
            CrdtDocument.query.filter_by(
                doc_type=CrdtDocType.REQUEST_DRAFT.value,
                owner_id=owner_id,
            )
            .filter(CrdtDocument.finalized_at.is_(None))
            .order_by(CrdtDocument.updated_at.desc())
            .all()
        )
