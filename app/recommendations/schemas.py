from flask_restx import Namespace, fields

recommendations_ns = Namespace(
    "recommendations",
    description="Hybrid recommendation system (CB + CF + contextual)",
)

feedback_model = recommendations_ns.model("RecommendationFeedback", {
    "item_type": fields.String(required=True, enum=["plant", "treatment", "expert", "checklist"]),
    "item_id": fields.String(required=True),
    "feedback": fields.Integer(required=True, description="1 = 👍, -1 = 👎"),
    "session_id": fields.String,
    "request_id": fields.Integer,
    "algorithm": fields.String,
    "ab_variant": fields.String,
})

rec_item = recommendations_ns.model("RecommendationItem", {
    "id": fields.Raw,
    "score": fields.Float,
    "algorithm": fields.String,
})

hybrid_response = recommendations_ns.model("HybridRecommendations", {
    "ab_variant": fields.String,
    "algorithm": fields.String,
    "session_id": fields.String,
    "similar_plants": fields.List(fields.Raw),
    "treatments": fields.List(fields.Raw),
    "experts": fields.List(fields.Raw),
    "checklists": fields.List(fields.Raw),
})
