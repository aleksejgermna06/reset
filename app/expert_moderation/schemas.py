from flask_restx import Namespace, fields

moderation_ns = Namespace("moderation", description="Модерация экспертов")

apply_expert_model = moderation_ns.model(
    "ApplyExpert",
    {
        "note": fields.String(
            required=True,
            min_length=30,
            max_length=1000,
            description="Сопроводительное письмо: образование, опыт, специализация",
        )
    }
)

moderation_action_model = moderation_ns.model(
    "ModerationAction",
    {
        "status": fields.String(required=True, enum=['approved', 'declined'], description="Решение"),
        "reason": fields.String(description="Причина отказа (обязательно при declined)")
    }
)

success_response_model = moderation_ns.model(
    "SuccessResponse",
    {
        "message": fields.String,
        "application_id": fields.Integer,
        "status": fields.String,
    }
)