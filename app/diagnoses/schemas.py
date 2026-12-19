from flask_restx import Namespace, fields

diagnoses_ns = Namespace("diagnoses", description="Операции с диагнозами")

diagnosis_response_model = diagnoses_ns.model(
    "DiagnosisResponse",
    {
        "id": fields.Integer,
        "request_id": fields.Integer,
        "expert_id": fields.Integer,
        "diagnosis_text": fields.String,
        "treatment_text": fields.String,
        "treatment_plan": fields.String,
        "prevention": fields.String,
        "recommendation": fields.String,
        "created_at": fields.DateTime,
        "expert_name": fields.String,
        "expert_avatar": fields.String,
    },
)

tracker_stage_model = diagnoses_ns.model(
    "TrackerStage",
    {
        "id": fields.Integer,
        "stage_number": fields.Integer,
        "photo_url": fields.String,
        "comment": fields.String,
        "status": fields.String,
        "created_at": fields.DateTime,
        "analyzed_at": fields.DateTime,
        "analysis_result": fields.String,
    },
)

request_with_diagnosis_model = diagnoses_ns.model(
    "RequestWithDiagnosis",
    {
        "id": fields.Integer,
        "description": fields.String,
        "care_conditions": fields.Raw,
        "status": fields.String,
        "created_at": fields.DateTime,
        "diagnosis": fields.Nested(diagnosis_response_model),
        "tracker_stages": fields.List(fields.Nested(tracker_stage_model)),
    },
)

follow_up_input_model = diagnoses_ns.model(
    "FollowUpInput",
    {
        "photo_url": fields.String(required=True),
        "comment": fields.String,
    },
)

recovery_tracker_model = diagnoses_ns.model(
    "RecoveryTracker",
    {
        "id": fields.Integer,
        "diagnosis_id": fields.Integer,
        "client_id": fields.Integer,
        "scheduled_date": fields.DateTime,
        "status": fields.String(description="pending/completed/skipped"),
        "follow_up_photos": fields.List(fields.String),
        "created_at": fields.DateTime,
        "updated_at": fields.DateTime,
    },
)

diagnoses_list_model = diagnoses_ns.model(
    "DiagnosesList",
    {
        "items": fields.List(fields.Nested(diagnosis_response_model)),
        "total": fields.Integer,
        "page": fields.Integer,
        "per_page": fields.Integer,
        "total_pages": fields.Integer,
    },
)

complete_tracker_model = diagnoses_ns.model(
    "CompleteTracker",
    {
        "rating": fields.Integer(required=False, min=1, max=5),
        "comment": fields.String(required=False),
    },
)
