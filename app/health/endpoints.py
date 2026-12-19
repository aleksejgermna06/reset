from flask_restx import Resource
from injector import inject

from app.health.schemas import health_model, health_ns
from app.health.service import HealthService


@health_ns.route("")
class Health(Resource):
    @inject
    def __init__(self, health_service: HealthService, *args, **kwargs):
        self._health = health_service
        super().__init__(*args, **kwargs)

    @health_ns.marshal_with(health_model)
    @health_ns.response(200, "Success", health_model)
    @health_ns.response(500, "Database Error")
    def get(self):
        if not self._health.check_db_connection():
            return {"status": "error", "database": "disconnected"}, 500

        return {
            "status": "ok",
            "database": "ok",
            "tables_count": self._health.get_tables_count(),
        }
