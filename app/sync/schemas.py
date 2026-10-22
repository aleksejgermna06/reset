from flask_restx import fields



crdt_op_model = {
    "field": fields.String(required=True, description="Field key"),
    "value": fields.String(description="String value"),
    "lamport": fields.Integer(required=True),
    "op_type": fields.String(enum=["set", "delete"], default="set"),
}

push_ops_model = {
    "node_id": fields.String(required=True, description="Client replica ID"),
    "operations": fields.List(fields.Nested(crdt_op_model), required=True),
}

create_doc_model = {
    "doc_type": fields.String(
        required=True,
        enum=["diagnosis_draft", "follow_up_draft", "request_draft"],
    ),
    "scope_key": fields.String(required=True, description="e.g. request ID or local draft UUID"),
    "request_id": fields.Integer(description="Associated request ID when applicable"),
}

document_model = {
    "id": fields.String,
    "doc_type": fields.String,
    "scope_key": fields.String,
    "owner_id": fields.Integer,
    "request_id": fields.Integer,
    "merged_state": fields.Raw,
    "values": fields.Raw,
    "version_clock": fields.Integer,
    "finalized_at": fields.String,
}
