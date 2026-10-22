from flask import request
from flask_jwt_extended import jwt_required, get_jwt_identity
from flask_restx import Resource, Namespace
from injector import inject

from app.sync.service import CrdtSyncService
from flask_restx import fields

sync_ns = Namespace("sync", description="CRDT offline synchronization")

crdt_op_model = sync_ns.model("CrdtOperation", {
    "field": fields.String(required=True, description="Field key"),
    "value": fields.String(description="String value"),
    "lamport": fields.Integer(required=True),
    "op_type": fields.String(enum=["set", "delete"], default="set"),
})

push_ops_model = sync_ns.model("CrdtPushOps", {
    "node_id": fields.String(required=True, description="Client replica ID"),
    "operations": fields.List(fields.Nested(crdt_op_model), required=True),
})

create_doc_model = sync_ns.model("CrdtCreateDocument", {
    "doc_type": fields.String(
        required=True,
        enum=["diagnosis_draft", "follow_up_draft", "request_draft"],
    ),
    "scope_key": fields.String(required=True, description="e.g. request ID or local draft UUID"),
    "request_id": fields.Integer(description="Associated request ID when applicable"),
})

document_model = sync_ns.model("CrdtDocument", {
    "id": fields.String,
    "doc_type": fields.String,
    "scope_key": fields.String,
    "owner_id": fields.Integer,
    "request_id": fields.Integer,
    "merged_state": fields.Raw,
    "values": fields.Raw,
    "version_clock": fields.Integer,
    "finalized_at": fields.String,
})

def _current_user_id() -> int:
    return int(get_jwt_identity())


@sync_ns.route("/documents")
class CrdtDocuments(Resource):
    @inject
    def __init__(self, sync_service: CrdtSyncService, **kwargs):
        super().__init__(**kwargs)
        self._service = sync_service

    @jwt_required()
    @sync_ns.expect(create_doc_model, validate=True)
    @sync_ns.response(200, "Document", document_model)
    def post(self):
        """Get or create a CRDT document for offline sync."""
        data = request.get_json() or {}
        result = self._service.get_or_create_document(
            user_id=_current_user_id(),
            doc_type=data["doc_type"],
            scope_key=data["scope_key"],
            request_id=data.get("request_id"),
        )
        return result, 200


@sync_ns.route("/documents/<string:doc_id>")
class CrdtDocumentDetail(Resource):
    @inject
    def __init__(self, sync_service: CrdtSyncService, **kwargs):
        super().__init__(**kwargs)
        self._service = sync_service

    @jwt_required()
    @sync_ns.response(200, "Document", document_model)
    def get(self, doc_id):
        """Fetch merged CRDT document state."""
        return self._service.get_document(_current_user_id(), doc_id), 200


@sync_ns.route("/documents/<string:doc_id>/ops")
class CrdtDocumentOps(Resource):
    @inject
    def __init__(self, sync_service: CrdtSyncService, **kwargs):
        super().__init__(**kwargs)
        self._service = sync_service

    @jwt_required()
    def get(self, doc_id):
        """Pull operations after lamport clock (for incremental sync)."""
        after = request.args.get("after_lamport", 0, type=int)
        return self._service.pull_operations(_current_user_id(), doc_id, after), 200

    @jwt_required()
    @sync_ns.expect(push_ops_model, validate=True)
    def post(self, doc_id):
        """Push local CRDT operations to server."""
        data = request.get_json() or {}
        return self._service.push_operations(
            user_id=_current_user_id(),
            doc_id=doc_id,
            node_id=data["node_id"],
            operations=data.get("operations", []),
        ), 200


@sync_ns.route("/documents/<string:doc_id>/finalize/diagnosis")
class CrdtFinalizeDiagnosis(Resource):
    @inject
    def __init__(self, sync_service: CrdtSyncService, **kwargs):
        super().__init__(**kwargs)
        self._service = sync_service

    @jwt_required()
    def post(self, doc_id):
        """Merge CRDT draft and create official diagnosis (expert only)."""
        result = self._service.finalize_diagnosis_draft(_current_user_id(), doc_id)
        return result, 201
