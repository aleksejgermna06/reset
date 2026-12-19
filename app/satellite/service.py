import json
import logging
from datetime import datetime, timezone

from app import db
from app.satellite.models import SatelliteField, SatelliteScan, SatelliteWeather, SatelliteReport
from app.satellite.schemas import FieldCreate, FieldUpdate, ReportCreate, RiskResponse, WeatherResponse
from app.satellite.tasks import scan_field_ndvi
from app.satellite.utils import get_weather, extract_geometry_center, validate_field_geometry, to_geojson

logger = logging.getLogger(__name__)

MAX_FIELDS_PER_USER = 50
REPORT_STATUSES = {'new', 'work', 'done'}


def _clean_name(name: str) -> str:
    name = (name or '').strip()
    if not name or len(name) > 100:
        raise ValueError('Название поля: от 1 до 100 символов')
    return name

REQUEST_OWNER_ATTR = 'client_id'

EXPERT_ROLES = {'expert', 'admin'}


def _user_names(ids) -> dict:
    ids = {i for i in ids if i}
    if not ids:
        return {}
    user_cls = _model('User')
    return {u.id: u.username for u in user_cls.query.filter(user_cls.id.in_(ids)).all()}


def _user_label(user_id, names: dict = None):
    if not user_id:
        return None
    if names is not None and user_id in names:
        return names[user_id]
    return _user_names({user_id}).get(user_id) or f'Пользователь #{user_id}'


def _enum_val(v):
    return getattr(v, 'value', v)


def _is_expert(user_id: int) -> bool:
    user = db.session.get(_model('User'), user_id)
    return bool(user) and str(_enum_val(user.role)).lower() in EXPERT_ROLES


def _notify(to_user_id, from_user_id, message: str) -> None:
    """Уведомление в приложении. Ошибка уведомления не должна ломать основное действие."""
    if not to_user_id or to_user_id == from_user_id:
        return
    try:
        db.session.add(_model('Notification')(to_user_id=to_user_id, from_user_id=from_user_id, message=message))
        db.session.commit()
    except Exception:
        db.session.rollback()
        logger.exception('Не удалось создать уведомление для пользователя %s', to_user_id)


def _model(name: str):
    """Модель из реестра SQLAlchemy по имени, чтобы не зависеть от путей импорта."""
    cls = db.Model.registry._class_registry.get(name)
    if cls is None:
        raise RuntimeError(f'Модель {name} не найдена: импортируйте её в приложении')
    return cls


def _user_owns_request(user_id: int, request_id: int) -> bool:
    request_cls = _model('Request')
    owner = getattr(request_cls, REQUEST_OWNER_ATTR, None)
    if owner is None:
        raise RuntimeError(f'У модели Request нет поля {REQUEST_OWNER_ATTR}')
    return db.session.query(request_cls.id).filter(request_cls.id == request_id, owner == user_id).first() is not None


def _photo_urls(request_ids) -> dict:
    """request_id -> публичная ссылка на главное фото заявки (одним запросом)."""
    ids = {i for i in request_ids if i}
    if not ids:
        return {}
    try:
        from app.utils.s3_storage import build_public_url_from_s3_url
        photo_cls = _model('RequestPhoto')
        rows = (photo_cls.query.filter(photo_cls.diagnostic_request_id.in_(ids))
                .order_by(photo_cls.is_main.desc(), photo_cls.uploaded_at).all())
        urls = {}
        for p in rows:
            urls.setdefault(p.diagnostic_request_id, build_public_url_from_s3_url(p.s3_url))
        return urls
    except Exception:
        logger.exception('Не удалось получить фото заявок %s', ids)
        return {}


def diagnosis_to_dict(d, names: dict = None) -> dict:
    t = getattr(d, 'tracker', None)
    return {
        'id': d.id,
        'plant_name': d.plant_name,
        'diagnosis_text': d.diagnosis_text,
        'treatment_text': d.treatment_text,
        'treatment_plan': d.treatment_plan,
        'prevention': d.prevention,
        'recommendation': d.recommendation,
        'expert': _user_label(d.expert_id, names),
        'created_at': d.created_at.isoformat(),
        'tracker': {
            'scheduled_date': t.scheduled_date.isoformat(),
            'status': _enum_val(t.status),
            'follow_up_photos': len(t.follow_up_photos or []),
        } if t else None,
    }


def field_to_dict(f: SatelliteField) -> dict:
    return {
        'id': f.id,
        'name': f.name,
        'geometry': to_geojson(f.geometry),
        'created_at': f.created_at.isoformat() if f.created_at else None,
    }

def report_to_dict(r: SatelliteReport, names: dict = None, viewer_id: int = None,
                   viewer_is_expert: bool = False, photos: dict = None) -> dict:
    if photos is None:
        photos = _photo_urls([r.request_id])
    data = {
        'id': r.id,
        'field_id': r.field_id,
        'request_id': r.request_id,
        'culture': r.culture,
        'symptoms': json.loads(r.symptoms or '[]'),
        'text': r.text,
        'lat': r.lat,
        'lng': r.lng,
        'photo': photos.get(r.request_id) or r.photo_path,
        'status': r.status,
        'author': _user_label(r.user_id, names),
        'expert': _user_label(r.expert_id, names),
        'ts': int(r.created_at.replace(tzinfo=timezone.utc).timestamp() * 1000),
    }
    if viewer_id is not None:
        data['mine'] = r.user_id == viewer_id
        data['can_manage'] = viewer_is_expert
    return data


def viewer(user_id: int) -> dict:
    """Параметры report_to_dict для текущего пользователя."""
    return {'viewer_id': user_id, 'viewer_is_expert': _is_expert(user_id)}


class SatelliteService:
    def _owned_field(self, user_id: int, field_id: int) -> SatelliteField:
        field = SatelliteField.query.filter_by(id=field_id, user_id=user_id).first()
        if not field:
            raise LookupError('Field not found')
        return field

    def create_field(self, user_id: int, data: FieldCreate) -> SatelliteField:
        name = _clean_name(data.name)
        geometry = validate_field_geometry(data.geometry)
        if SatelliteField.query.filter_by(user_id=user_id).count() >= MAX_FIELDS_PER_USER:
            raise ValueError(f'Лимит полей: {MAX_FIELDS_PER_USER}')

        field = SatelliteField(user_id=user_id, name=name, geometry=geometry)
        db.session.add(field)
        db.session.commit()

        try:
            scan_field_ndvi.delay(field.id)
        except Exception:
            logger.exception('Не удалось поставить скан поля %s в очередь', field.id)
        return field

    def get_user_fields(self, user_id: int) -> list:
        return (SatelliteField.query.filter_by(user_id=user_id)
                .order_by(SatelliteField.created_at.desc()).all())

    def get_field(self, user_id: int, field_id: int) -> SatelliteField:
        return self._owned_field(user_id, field_id)

    def update_field(self, user_id: int, field_id: int, data: FieldUpdate) -> SatelliteField:
        field = self._owned_field(user_id, field_id)
        if data.name is not None:
            field.name = _clean_name(data.name)
        if data.geometry is not None:
            field.geometry = validate_field_geometry(data.geometry)
        db.session.commit()
        return field

    def delete_field(self, user_id: int, field_id: int) -> None:
        field = self._owned_field(user_id, field_id)
        SatelliteScan.query.filter_by(field_id=field.id).delete()
        SatelliteWeather.query.filter_by(field_id=field.id).delete()
        SatelliteReport.query.filter_by(field_id=field.id).update({'field_id': None})
        db.session.delete(field)
        db.session.commit()

    def get_field_passport(self, user_id: int, field_id: int) -> dict:
        """Всё по полю одним ответом для страницы «Паспорт поля»."""
        field = self._owned_field(user_id, field_id)
        scans = (SatelliteScan.query.filter_by(field_id=field.id)
                 .order_by(SatelliteScan.scan_date.desc()).limit(90).all())[::-1]
        weather = (SatelliteWeather.query.filter_by(field_id=field.id)
                   .order_by(SatelliteWeather.recorded_at.desc()).first())
        reports = (SatelliteReport.query.filter_by(field_id=field.id)
                   .order_by(SatelliteReport.created_at.desc()).limit(50).all())
        last = scans[-1] if scans else None

        request_ids = [r.request_id for r in reports if r.request_id]
        diagnosis_rows = []
        if request_ids:
            diagnosis_cls = _model('Diagnosis')
            diagnosis_rows = diagnosis_cls.query.filter(diagnosis_cls.request_id.in_(request_ids)).all()
        names = _user_names({r.user_id for r in reports} | {r.expert_id for r in reports}
                            | {d.expert_id for d in diagnosis_rows})
        diagnoses = {d.request_id: diagnosis_to_dict(d, names) for d in diagnosis_rows}
        photos = _photo_urls(request_ids)
        reports_out = []
        for r in reports:
            item = report_to_dict(r, names, viewer_id=user_id, photos=photos)
            item['diagnosis'] = diagnoses.get(r.request_id)
            reports_out.append(item)

        return {
            'field': field_to_dict(field),
            'risk': {
                'ndvi': last.ndvi, 'ndre': last.ndre, 'evi': last.evi,
                'cloud_cover': last.cloud_cover, 'risk_level': last.risk_level,
                'scan_date': last.scan_date.isoformat(),
            } if last else None,
            'weather': {
                'temperature': weather.temperature, 'precipitation': weather.precipitation,
                'humidity': weather.humidity, 'wind_speed': weather.wind_speed,
                'recorded_at': weather.recorded_at.isoformat(),
            } if weather else None,
            'history': [{'date': x.scan_date.isoformat(), 'ndvi': x.ndvi, 'risk_level': x.risk_level} for x in scans],
            'reports': reports_out,
        }

    def get_field_risk(self, user_id: int, field_id: int) -> RiskResponse:
        field = self._owned_field(user_id, field_id)

        latest_scan = (SatelliteScan.query.filter_by(field_id=field.id)
                       .order_by(SatelliteScan.scan_date.desc()).first())
        latest_weather = (SatelliteWeather.query.filter_by(field_id=field.id)
                          .order_by(SatelliteWeather.recorded_at.desc()).first())

        weather_response = None
        if latest_weather:
            weather_response = WeatherResponse(
                temperature=latest_weather.temperature or 0.0,
                precipitation=latest_weather.precipitation or 0.0,
                humidity=latest_weather.humidity or 0.0,
                wind_speed=latest_weather.wind_speed or 0.0,
                recorded_at=latest_weather.recorded_at.isoformat()
            )

        return RiskResponse(
            field_id=field.id,
            field_name=field.name,
            ndvi=latest_scan.ndvi if latest_scan else None,
            risk_level=latest_scan.risk_level if latest_scan else 'unknown',
            weather=weather_response,
            last_scan=latest_scan.scan_date.isoformat() if latest_scan else None
        )

    def refresh_weather(self, user_id: int, field_id: int) -> SatelliteWeather:
        field = self._owned_field(user_id, field_id)
        center = extract_geometry_center(field.geometry)
        cur = get_weather(center['lat'], center['lon']).get('current', {})

        weather = SatelliteWeather(
            field_id=field.id,
            temperature=cur.get('temperature_2m'),
            precipitation=cur.get('precipitation'),
            humidity=cur.get('relative_humidity_2m'),
            wind_speed=cur.get('wind_speed_10m'),
            recorded_at=datetime.utcnow()
        )
        db.session.add(weather)
        db.session.commit()
        return weather

    def _request_payload(self, culture: str, symptoms: list, text: str, lat: float, lng: float, field_id):
        """Описание и условия для заявки: всё, что эксперту нужно, чтобы начать без уточнений."""
        satellite = {'source': 'satellite_map', 'culture': culture, 'symptoms': symptoms,
                     'location': {'lat': lat, 'lng': lng}}
        lines = [f'{culture}. Симптомы: {", ".join(symptoms) or "не указаны"}.']
        field = db.session.get(SatelliteField, field_id) if field_id else None
        if field:
            lines.append(f'Поле: {field.name}.')
            satellite['field'] = {'id': field.id, 'name': field.name}
            scan = (SatelliteScan.query.filter_by(field_id=field.id)
                    .order_by(SatelliteScan.scan_date.desc()).first())
            weather = (SatelliteWeather.query.filter_by(field_id=field.id)
                       .order_by(SatelliteWeather.recorded_at.desc()).first())
            if scan:
                satellite['field'].update(ndvi=scan.ndvi, risk_level=scan.risk_level,
                                          scan_date=scan.scan_date.isoformat())
            if weather:
                satellite['weather'] = {'temperature': weather.temperature, 'humidity': weather.humidity,
                                        'precipitation': weather.precipitation}
        if text and text != 'Без описания':
            lines.append(text)
        return '\n'.join(lines), {'satellite': satellite}

    def create_report(self, user_id: int, data: ReportCreate, request_service, files=None):
        """
        «Сообщить о болезни» = настоящая заявка. Заявку и фото (S3, ML-анализ, уведомление экспертов)
        создаёт ваш RequestService, а SatelliteReport остаётся точкой на карте, привязанной к заявке.
        """
        culture = (data.culture or '').strip()[:50]
        if not culture:
            raise ValueError('Укажите культуру')
        text = (data.text or '').strip()
        if len(text) > 2000:
            raise ValueError('Описание: не больше 2000 символов')
        if not (-90 <= data.lat <= 90 and -180 <= data.lng <= 180):
            raise ValueError('Некорректные координаты')
        if data.field_id is not None:
            self._owned_field(user_id, data.field_id)
        symptoms = [s.strip()[:40] for s in data.symptoms if s and s.strip()][:10]

        description, care_conditions = self._request_payload(culture, symptoms, text, data.lat, data.lng, data.field_id)
        request_obj = request_service.create_request_with_photos(
            user_id=user_id, description=description, care_conditions=care_conditions, files=files)

        try:
            report = SatelliteReport(
                user_id=user_id, field_id=data.field_id, culture=culture,
                symptoms=json.dumps(symptoms, ensure_ascii=False), text=text,
                lat=data.lat, lng=data.lng, request_id=request_obj.id, status='new',
            )
            db.session.add(report)
            db.session.commit()
        except Exception:
            db.session.rollback()
            logger.exception('Заявка %s создана, но точка на карте не сохранилась: откатываем заявку', request_obj.id)
            try:
                request_service.delete_request(request_obj.id, user_id)
            except Exception:
                logger.exception('Не удалось удалить заявку %s', request_obj.id)
            raise
        return report, request_obj

    def link_report_request(self, user_id: int, report_id: int, request_id) -> SatelliteReport:
        """Привязать случай к своей заявке (или отвязать, если request_id пустой)."""
        report = SatelliteReport.query.filter_by(id=report_id, user_id=user_id).first()
        if not report:
            raise LookupError('Report not found')
        if request_id in (None, ''):
            report.request_id = None
        else:
            try:
                request_id = int(request_id)
            except (TypeError, ValueError):
                raise ValueError('Номер заявки должен быть числом')
            if not _user_owns_request(user_id, request_id):
                raise ValueError('Заявка не найдена среди ваших')
            report.request_id = request_id
        db.session.commit()
        return report

    def list_reports(self, limit: int = 200) -> list:
        return SatelliteReport.query.order_by(SatelliteReport.created_at.desc()).limit(limit).all()

    def list_reports_for(self, user_id: int) -> list:
        reports = self.list_reports()
        names = _user_names({r.user_id for r in reports} | {r.expert_id for r in reports})
        v = viewer(user_id)
        photos = _photo_urls([r.request_id for r in reports])
        return [report_to_dict(r, names, photos=photos, **v) for r in reports]

    def call_expert(self, user_id: int, report_id: int, request_service):
        """Для старых случаев без заявки: создаёт заявку (без фото) и привязывает к случаю."""
        report = SatelliteReport.query.filter_by(id=report_id, user_id=user_id).first()
        if not report:
            raise LookupError('Report not found')
        if report.request_id:
            raise ValueError(f'Заявка уже создана: №{report.request_id}')

        symptoms = json.loads(report.symptoms or '[]')
        description, care_conditions = self._request_payload(
            report.culture, symptoms, report.text, report.lat, report.lng, report.field_id)
        request_obj = request_service.create_request_with_photos(
            user_id=user_id, description=description, care_conditions=care_conditions)
        report.request_id = request_obj.id
        db.session.commit()
        return report, request_obj

    def set_report_status(self, user_id: int, report_id: int, status: str) -> SatelliteReport:
        if status not in REPORT_STATUSES:
            raise ValueError('Статус: new, work или done')
        if not _is_expert(user_id):
            raise PermissionError('Менять статус могут только эксперты')
        report = db.session.get(SatelliteReport, report_id)
        if not report:
            raise LookupError('Report not found')
        report.status = status
        if status == 'work':
            report.expert_id = user_id
        db.session.commit()

        if status == 'work':
            _notify(report.user_id, user_id, f'Эксперт взял в работу ваш случай: {report.culture}')
        elif status == 'done':
            _notify(report.user_id, user_id, f'Случай отмечен как вылеченный: {report.culture}')
        return report