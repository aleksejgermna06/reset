from flask_restx import Namespace, fields

admin_ns = Namespace("admin", description="Панель администратора")

pagination_parser_desc = "page, per_page, q, status, role"

user_patch_model = admin_ns.model(
    "AdminUserPatch",
    {
        "role": fields.String(required=False, description="client|expert|admin"),
        "is_verified": fields.Boolean(required=False),
        "is_blocked": fields.Boolean(required=False),
        "block_reason": fields.String(required=False),
        "is_muted": fields.Boolean(required=False),
        "full_name": fields.String(required=False),
        "phone": fields.String(required=False),
        "bio": fields.String(required=False),
    },
)

status_model = admin_ns.model(
    "AdminStatusBody",
    {
        "status": fields.String(required=True),
        "reason": fields.String(required=False),
        "comment": fields.String(required=False),
    },
)

broadcast_model = admin_ns.model(
    "AdminBroadcast",
    {
        "audience": fields.String(required=True, description="all|client|expert|admin"),
        "message": fields.String(required=True),
        "notification_type": fields.String(required=False, default="in_app"),
    },
)

disease_model = admin_ns.model(
    "AdminDisease",
    {
        "name": fields.String(required=True),
        "description": fields.String(required=True),
        "symptoms": fields.String(required=True),
        "treatment_general": fields.String(required=True),
    },
)

partner_model = admin_ns.model(
    "AdminPartnerPlant",
    {
        "slug": fields.String(required=True),
        "display_name": fields.String(required=True),
        "species": fields.String(required=True),
        "disease_label": fields.String(required=False),
        "ml_class_label": fields.String(required=False),
        "partner_name": fields.String(required=False),
        "partner_url": fields.String(required=False),
        "image_url": fields.String(required=False),
        "description": fields.String(required=False),
        "is_active": fields.Boolean(required=False),
        "popularity_score": fields.Float(required=False),
        "care_profile": fields.Raw(required=False),
    },
)

complaint_update_model = admin_ns.model(
    "AdminComplaintUpdate",
    {
        "status": fields.String(required=True),
        "response": fields.String(required=False),
    },
)

withdrawal_process_model = admin_ns.model(
    "AdminWithdrawalProcess",
    {
        "approve": fields.Boolean(required=True),
        "rejection_reason": fields.String(required=False),
    },
)
