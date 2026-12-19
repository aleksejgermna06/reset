from flask_restx import Namespace, fields

response_ns = Namespace("requests_expert", description="Операции с заявками и откликами")

response_input_model = response_ns.model(
    "ExpertResponseInput",
    {
        "cover_letter": fields.String(required=True, description="Сопроводительное письмо эксперта"),
        "price": fields.Float(required=True, description="Цена услуги"),
    },
)

user_model = response_ns.model(
    "User",
    {"id": fields.Integer, "email": fields.String, "username": fields.String, "role": fields.String},
)

diagnosis_input_model = response_ns.model(
    "DiagnosisInput",
    {
        "diagnosis_text": fields.String(required=True, description="Название болезни/вредителя"),
        "treatment_text": fields.String(description="Описание лечения"),
        "treatment_plan": fields.String(required=True, description="Пошаговый план"),
        "prevention": fields.String(description="Меры профилактики"),
        "recommendation": fields.String(description="Дополнительные рекомендации"),
    },
)

create_request_body = response_ns.model(
    "CreateRequest",
    {
        "description": fields.String,
        "care_conditions": fields.Raw,
        "photos": fields.List(fields.String),
    },
)

treatment_update_model = response_ns.model(
    "TreatmentUpdate",
    {
        "comment": fields.String(required=True, description="Комментарий к изменению лечения"),
        "update_plan": fields.String(description="Обновленный план лечения (опционально)")
    }
)

public_profile_model = response_ns.model('PublicProfile', {
    'id': fields.Integer,
    'full_name': fields.String,
    'avatar_url': fields.String,
    'specialization': fields.String,
    'experience_years': fields.Integer,
    'education': fields.String,
    'about': fields.String,
    'rating': fields.Float,
    'reviews_count': fields.Integer,
    'completed_orders': fields.Integer,
    'response_rate': fields.Float,
    'avg_response_time': fields.String,
    'price_from': fields.Float,
    'achievements': fields.List(fields.String),
})

review_model = response_ns.model('ExpertReview', {
    'id': fields.Integer,
    'client_name': fields.String,
    'client_avatar': fields.String,
    'rating': fields.Integer,
    'comment': fields.String,
    'created_at': fields.String,
    'request_title': fields.String,
    'response': fields.String
})