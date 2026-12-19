from flask import request
from flask_jwt_extended import jwt_required
from flask_restx import Namespace, Resource

from app.seasonal.service import SeasonalOutbreakService

seasonal_ns = Namespace("seasonal", description="Сезонные вспышки и риск болезней")
home_ns = Namespace("home", description="Контент главной страницы")


def _to_float_or_none(value):
    if value is None:
        return None
    try:
        return float(value)
    except Exception:
        return None


@seasonal_ns.route("/forecast")
class SeasonalForecastResource(Resource):
    @jwt_required(optional=True)
    def get(self):
        service = SeasonalOutbreakService()
        top = request.args.get("top", default=5, type=int)
        temp_c = _to_float_or_none(request.args.get("temp_c"))
        humidity_pct = _to_float_or_none(request.args.get("humidity_pct"))

        result = service.get_forecast(
            top_n=max(1, min(top, 10)),
            temperature_c=temp_c,
            humidity_pct=humidity_pct,
        )
        return result, 200


@seasonal_ns.route("/trends")
class SeasonalTrendsResource(Resource):
    @jwt_required(optional=True)
    def get(self):
        service = SeasonalOutbreakService()
        top = request.args.get("top", default=5, type=int)
        result = service.get_trends(top_n=max(1, min(top, 10)))
        return result, 200


@home_ns.route("/news")
class HomeNewsResource(Resource):
    @jwt_required(optional=True)
    def get(self):
        service = SeasonalOutbreakService()
        limit = request.args.get("limit", default=8, type=int)
        temp_c = _to_float_or_none(request.args.get("temp_c"))
        humidity_pct = _to_float_or_none(request.args.get("humidity_pct"))

        result = service.get_home_news(
            limit=max(1, min(limit, 12)),
            temperature_c=temp_c,
            humidity_pct=humidity_pct,
        )
        return result, 200

