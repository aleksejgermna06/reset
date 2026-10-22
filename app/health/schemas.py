from flask_restx import Namespace, fields

health_ns = Namespace("health", description="Проверка статуса сервиса")

health_model = health_ns.model(
    "HealthStatus",
    {
        "status": fields.String(example="ok"),
        "database": fields.String(example="ok"),
        "tables_count": fields.Integer(example=15),
    },
)
