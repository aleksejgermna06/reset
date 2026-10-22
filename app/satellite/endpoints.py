import json
from functools import wraps

from flask import request
from injector import inject
from werkzeug.datastructures import MultiDict
from flask_jwt_extended import jwt_required, get_jwt_identity
from flask_restx import Resource, Namespace, fields
from pydantic import ValidationError

from app.satellite.schemas import FieldCreate, FieldUpdate, ReportCreate
from app.satellite.service import SatelliteService, field_to_dict, report_to_dict, viewer, _enum_val
from app.requests.service import RequestService
from app.satellite.utils import validate_report_photo

satellite_ns = Namespace('satellite', description='Спутниковый мониторинг')

field_model = satellite_ns.model('FieldCreate', {
    'name': fields.String(required=True),
    'geometry': fields.String(required=True, description='GeoJSON Polygon (строка)')
})
status_model = satellite_ns.model('ReportStatus', {'status': fields.String(required=True)})


def handle_errors(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        try:
            return fn(*args, **kwargs)
        except LookupError:
            return {'message': 'Не найдено'}, 404
        except PermissionError as e:
            return {'message': str(e)}, 403
        except ValidationError:
            return {'message': 'Некорректные данные'}, 400
        except ValueError as e:
            return {'message': str(e)}, 400
    return wrapper


def current_user_id() -> int:
    return int(get_jwt_identity())


def report_with_request(report, req) -> dict:
    data = report_to_dict(report, **viewer(current_user_id()))
    data['request'] = {'id': req.id, 'status': _enum_val(req.status), 'payment_status': _enum_val(req.payment_status)}
    return data


@satellite_ns.route('/fields')
class SatelliteFields(Resource):
    @jwt_required()
    @handle_errors
    def get(self):
        return [field_to_dict(f) for f in SatelliteService().get_user_fields(current_user_id())]

    @jwt_required()
    @satellite_ns.expect(field_model)
    @handle_errors
    def post(self):
        field = SatelliteService().create_field(current_user_id(), FieldCreate(**(request.get_json(silent=True) or {})))
        return field_to_dict(field), 201


@satellite_ns.route('/fields/<int:field_id>')
class SatelliteFieldItem(Resource):
    @jwt_required()
    @handle_errors
    def get(self, field_id):
        return field_to_dict(SatelliteService().get_field(current_user_id(), field_id))

    @jwt_required()
    @handle_errors
    def patch(self, field_id):
        data = FieldUpdate(**(request.get_json(silent=True) or {}))
        return field_to_dict(SatelliteService().update_field(current_user_id(), field_id, data))

    @jwt_required()
    @handle_errors
    def delete(self, field_id):
        SatelliteService().delete_field(current_user_id(), field_id)
        return '', 204


@satellite_ns.route('/fields/<int:field_id>/passport')
class FieldPassport(Resource):
    @jwt_required()
    @handle_errors
    def get(self, field_id):
        return SatelliteService().get_field_passport(current_user_id(), field_id)


@satellite_ns.route('/fields/<int:field_id>/risk')
class FieldRisk(Resource):
    @jwt_required()
    @handle_errors
    def get(self, field_id):
        return SatelliteService().get_field_risk(current_user_id(), field_id).dict()


@satellite_ns.route('/fields/<int:field_id>/weather')
class FieldWeather(Resource):
    @jwt_required()
    @handle_errors
    def post(self, field_id):
        weather = SatelliteService().refresh_weather(current_user_id(), field_id)
        return {
            'temperature': weather.temperature,
            'precipitation': weather.precipitation,
            'humidity': weather.humidity,
            'wind_speed': weather.wind_speed,
            'recorded_at': weather.recorded_at.isoformat()
        }


@satellite_ns.route('/reports')
class SatelliteReports(Resource):
    @inject
    def __init__(self, request_service: RequestService, *args, **kwargs):
        self._requests = request_service
        super().__init__(*args, **kwargs)

    @jwt_required()
    @handle_errors
    def get(self):
        return SatelliteService().list_reports_for(current_user_id())

    @jwt_required()
    @handle_errors
    def post(self):
        # фронт шлёт multipart: поле data (JSON) + необязательный файл photo; JSON тоже поддерживается.
        # Создаётся заявка в вашем сервисе заявок и точка на карте, привязанная к ней.
        if (request.content_type or '').startswith('multipart/'):
            payload = json.loads(request.form.get('data', '{}'))
            photo = request.files.get('photo')
        else:
            payload = request.get_json(silent=True) or {}
            photo = None

        data = ReportCreate(**payload)
        # в заявку уходит только проверенное фото под ключом photo
        files = MultiDict([('photo', photo)]) if validate_report_photo(photo) else None
        report, req = SatelliteService().create_report(current_user_id(), data, self._requests, files)
        return report_with_request(report, req), 201


@satellite_ns.route('/reports/<int:report_id>/request')
class SatelliteReportRequest(Resource):
    @jwt_required()
    @handle_errors
    def post(self, report_id):
        """Привязать случай к своей заявке: диагноз эксперта появится в паспорте поля."""
        request_id = (request.get_json(silent=True) or {}).get('request_id')
        report = SatelliteService().link_report_request(current_user_id(), report_id, request_id)
        return report_to_dict(report, **viewer(current_user_id()))


@satellite_ns.route('/reports/<int:report_id>/call-expert')
class SatelliteReportCallExpert(Resource):
    @inject
    def __init__(self, request_service: RequestService, *args, **kwargs):
        self._requests = request_service
        super().__init__(*args, **kwargs)

    @jwt_required()
    @handle_errors
    def post(self, report_id):
        """Создать заявку для экспертов из случая на карте."""
        report, req = SatelliteService().call_expert(current_user_id(), report_id, self._requests)
        return report_with_request(report, req), 201


@satellite_ns.route('/reports/<int:report_id>')
class SatelliteReportItem(Resource):
    @jwt_required()
    @satellite_ns.expect(status_model)
    @handle_errors
    def patch(self, report_id):
        status = (request.get_json(silent=True) or {}).get('status', '')
        report = SatelliteService().set_report_status(current_user_id(), report_id, status)
        return report_to_dict(report, **viewer(current_user_id()))