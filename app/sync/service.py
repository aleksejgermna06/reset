import json
import logging
from typing import Any, Dict, List, Optional

from injector import inject

from app import db
from app.auth.enums.user_role_enum import UserRole
from app.auth.user_repository import UserRepository
from app.core.error_handlers.error_code import ErrorCode
from app.core.error_handlers.service_error import ServiceError
from app.diagnoses.service import DiagnosisService
from app.expert.dto import DiagnosisInput
from app.requests.repository import RequestRepository
from app.sync.crdt import LwwMap
from app.sync.enums import CrdtDocType
from app.sync.model import CrdtDocument, CrdtOperation
from app.sync.repository import CrdtSyncRepository

logger = logging.getLogger(__name__)

DIAGNOSIS_DRAFT_FIELDS = frozenset({
    "diagnosis_text",
    "treatment_text",
    "treatment_plan",
    "prevention",
    "recommendation",
    "plant_name",
})

FOLLOW_UP_DRAFT_FIELDS = frozenset({"comment", "photos_json"})

REQUEST_DRAFT_FIELDS = frozenset({
    "description",
    "care_conditions_json",
    "plant_type",
})


class CrdtSyncService:
    @inject
    def __init__(
        self,
        repository: CrdtSyncRepository,
        user_repository: UserRepository,
        request_repository: RequestRepository,
        diagnosis_service: DiagnosisService,
    ):
        self._repo = repository
        self._users = user_repository
        self._requests = request_repository
        self._diagnosis_service = diagnosis_service

    def get_or_create_document(
        self,
        user_id: int,
        doc_type: str,
        scope_key: str,
        request_id: Optional[int] = None,
    ) -> dict:
        dtype = self._parse_doc_type(doc_type)
        self._validate_scope_access(user_id, dtype, scope_key, request_id)

        doc = self._repo.get_or_create_document(
            doc_type=dtype,
            scope_key=scope_key,
            owner_id=user_id,
            request_id=request_id,
        )
        db.session.commit()
        return self._document_payload(doc)

    def get_document(self, user_id: int, doc_id: str) -> dict:
        doc = self._require_document(doc_id)
        self._ensure_can_read(user_id, doc)
        return self._document_payload(doc)

    def pull_operations(
        self, user_id: int, doc_id: str, after_lamport: int = 0
    ) -> dict:
        doc = self._require_document(doc_id)
        self._ensure_can_read(user_id, doc)
        ops = self._repo.list_operations_after(doc.id, after_lamport=after_lamport)
        return {
            "document": self._document_payload(doc),
            "operations": [op.to_dict() for op in ops],
            "after_lamport": after_lamport,
            "has_more": len(ops) >= 500,
        }

    def push_operations(
        self,
        user_id: int,
        doc_id: str,
        node_id: str,
        operations: List[dict],
    ) -> dict:
        if not node_id or len(node_id) > 64:
            raise ServiceError(
                code=ErrorCode.VALIDATION_ERROR,
                message="node_id is required (max 64 chars)",
            )

        doc = self._require_document(doc_id)
        self._ensure_can_write(user_id, doc)

        crdt = LwwMap(doc.merged_state or {})
        max_seen = doc.version_clock
        stored = 0
        allowed = self._allowed_fields(doc.doc_type_enum)

        for raw in operations:
            field = str(raw.get("field") or raw.get("field_key") or "")
            if not field or (allowed and field not in allowed):
                continue

            lamport = int(raw.get("lamport", 0))
            op_type = raw.get("op_type", "set")
            value = raw.get("value")
            if value is not None and not isinstance(value, str):
                value = json.dumps(value, ensure_ascii=False)

            if self._repo.operation_exists(doc.id, node_id, lamport, field):
                continue

            deleted = op_type == "delete"
            crdt.apply_op(
                field=field,
                value=value,
                lamport=lamport,
                node_id=node_id,
                deleted=deleted,
            )

            op = CrdtOperation(
                document_id=doc.id,
                actor_id=user_id,
                node_id=node_id,
                lamport=lamport,
                op_type=op_type,
                field_key=field,
                value=None if deleted else value,
            )
            self._repo.add_operation(op)
            stored += 1
            max_seen = max(max_seen, lamport)

        self._repo.update_document_state(doc, crdt.to_dict(), max_seen)
        db.session.commit()

        return {
            "document": self._document_payload(doc),
            "stored_operations": stored,
            "version_clock": doc.version_clock,
        }

    def finalize_diagnosis_draft(
        self, user_id: int, doc_id: str
    ) -> dict:
        doc = self._require_document(doc_id)
        if doc.doc_type != CrdtDocType.DIAGNOSIS_DRAFT.value:
            raise ServiceError(
                code=ErrorCode.VALIDATION_ERROR,
                message="Document is not a diagnosis draft",
            )
        self._ensure_can_write(user_id, doc)

        if doc.finalized_at:
            raise ServiceError(
                code=ErrorCode.VALIDATION_ERROR,
                message="Draft already finalized",
            )

        if doc.request_id:
            existing = self._diagnosis_service._diagnoses.get_diagnosis_by_request_id(
                doc.request_id
            )
            if existing:
                self._repo.mark_finalized(doc)
                db.session.commit()
                return {
                    "message": "Diagnosis already exists for request",
                    "diagnosis_id": existing.id,
                    "request_id": doc.request_id,
                    "document_id": doc.id,
                }

        if not doc.request_id:
            raise ServiceError(
                code=ErrorCode.VALIDATION_ERROR,
                message="Diagnosis draft requires request_id",
            )

        values = LwwMap(doc.merged_state or {}).visible_values()
        diagnosis_text = (values.get("diagnosis_text") or "").strip()
        treatment_text = (values.get("treatment_text") or "").strip()

        if not diagnosis_text or not treatment_text:
            raise ServiceError(
                code=ErrorCode.VALIDATION_ERROR,
                message="diagnosis_text and treatment_text are required to finalize",
            )

        data = DiagnosisInput(
            diagnosis_text=diagnosis_text,
            treatment_text=treatment_text,
            treatment_plan=values.get("treatment_plan") or "",
            prevention=values.get("prevention"),
            recommendation=values.get("recommendation"),
        )

        diagnosis = self._diagnosis_service.send_diagnosis(
            expert_id=user_id,
            request_id=doc.request_id,
            data=data,
        )
        self._repo.mark_finalized(doc)
        db.session.commit()

        return {
            "message": "Diagnosis finalized from CRDT draft",
            "diagnosis_id": diagnosis.id,
            "request_id": doc.request_id,
            "document_id": doc.id,
        }

    def get_merged_values(self, user_id: int, doc_id: str) -> Dict[str, Any]:
        doc = self._require_document(doc_id)
        self._ensure_can_read(user_id, doc)
        return LwwMap(doc.merged_state or {}).visible_values()

    def _document_payload(self, doc: CrdtDocument) -> dict:
        crdt = LwwMap(doc.merged_state or {})
        return {
            **doc.to_dict(),
            "values": crdt.visible_values(),
        }

    def _parse_doc_type(self, raw: str) -> CrdtDocType:
        try:
            return CrdtDocType(raw)
        except ValueError as exc:
            raise ServiceError(
                code=ErrorCode.VALIDATION_ERROR,
                message=f"Invalid doc_type: {raw}",
            ) from exc

    def _allowed_fields(self, doc_type: CrdtDocType) -> Optional[frozenset]:
        if doc_type == CrdtDocType.DIAGNOSIS_DRAFT:
            return DIAGNOSIS_DRAFT_FIELDS
        if doc_type == CrdtDocType.FOLLOW_UP_DRAFT:
            return FOLLOW_UP_DRAFT_FIELDS
        if doc_type == CrdtDocType.REQUEST_DRAFT:
            return REQUEST_DRAFT_FIELDS
        return None

    def _require_document(self, doc_id: str) -> CrdtDocument:
        doc = self._repo.get_document(doc_id)
        if not doc:
            raise ServiceError(code=ErrorCode.NOT_FOUND, message="CRDT document not found")
        return doc

    def _ensure_can_read(self, user_id: int, doc: CrdtDocument) -> None:
        user = self._users.find_by_id(user_id)
        if not user:
            raise ServiceError(code=ErrorCode.USER_NOT_FOUND)
        if doc.owner_id == user_id or user.role == UserRole.ADMIN:
            return
        if doc.request_id:
            req = self._requests.get_by_id(doc.request_id)
            if req and req.client_id == user_id:
                return
        raise ServiceError(code=ErrorCode.FORBIDDEN, message="Access denied to CRDT document")

    def _ensure_can_write(self, user_id: int, doc: CrdtDocument) -> None:
        if doc.finalized_at:
            raise ServiceError(
                code=ErrorCode.VALIDATION_ERROR,
                message="Cannot modify finalized document",
            )
        user = self._users.find_by_id(user_id)
        if not user:
            raise ServiceError(code=ErrorCode.USER_NOT_FOUND)
        if doc.owner_id == user_id:
            return
        if user.role == UserRole.ADMIN:
            return
        raise ServiceError(code=ErrorCode.FORBIDDEN, message="Write access denied")

    def _validate_scope_access(
        self,
        user_id: int,
        doc_type: CrdtDocType,
        scope_key: str,
        request_id: Optional[int],
    ) -> None:
        user = self._users.find_by_id(user_id)
        if not user:
            raise ServiceError(code=ErrorCode.USER_NOT_FOUND)

        if doc_type == CrdtDocType.DIAGNOSIS_DRAFT:
            if user.role != UserRole.EXPERT:
                raise ServiceError(code=ErrorCode.EXPERT_ONLY)
            rid = request_id or self._scope_as_request_id(scope_key)
            if not rid:
                raise ServiceError(
                    code=ErrorCode.VALIDATION_ERROR,
                    message="request_id required for diagnosis draft",
                )
            req = self._requests.get_by_id(rid)
            if not req:
                raise ServiceError(code=ErrorCode.REQUEST_NOT_FOUND)

        elif doc_type == CrdtDocType.FOLLOW_UP_DRAFT:
            rid = request_id or self._scope_as_request_id(scope_key)
            if not rid:
                raise ServiceError(
                    code=ErrorCode.VALIDATION_ERROR,
                    message="request_id required for follow-up draft",
                )
            req = self._requests.get_by_id(rid)
            if not req or req.client_id != user_id:
                raise ServiceError(code=ErrorCode.FORBIDDEN)

        elif doc_type == CrdtDocType.REQUEST_DRAFT:
            if user.role not in (UserRole.CLIENT, UserRole.ADMIN):
                raise ServiceError(code=ErrorCode.FORBIDDEN)

    @staticmethod
    def _scope_as_request_id(scope_key: str) -> Optional[int]:
        if scope_key.isdigit():
            return int(scope_key)
        if scope_key.startswith("request:"):
            tail = scope_key.split(":", 1)[-1]
            return int(tail) if tail.isdigit() else None
        return None
