import logging
from datetime import datetime, timedelta

from app import db
from app.celery_app import celery
from app.satellite.copernicus import (
    CopernicusError, CopernicusNotConfigured, CopernicusTemporaryError, fetch_field_indices)
from app.satellite.models import SatelliteField, SatelliteScan
from app.satellite.risk import MAX_GAP_DAYS, classify_risk
from app.satellite.utils import extract_geometry_center

logger = logging.getLogger(__name__)

LOOKBACK_DAYS = 45
MAX_CLOUD_PCT = 40.0


@celery.task(bind=True, autoretry_for=(CopernicusTemporaryError,),
             retry_backoff=60, retry_backoff_max=900, retry_kwargs={'max_retries': 4})
def scan_field_ndvi(self, field_id: int):
    """Реальный скан поля по Sentinel-2 L2A (Copernicus). Сохраняет новые безоблачные снимки."""
    field = db.session.get(SatelliteField, field_id)
    if not field:
        return {'error': 'Field not found'}

    try:
        observations = fetch_field_indices(field.geometry, LOOKBACK_DAYS)
    except CopernicusNotConfigured as e:
        logger.error('Скан поля %s не выполнен: %s', field_id, e)
        return {'field_id': field_id, 'status': 'not_configured'}
    except CopernicusTemporaryError:
        raise
    except CopernicusError as e:
        logger.error('Скан поля %s не выполнен: %s', field_id, e)
        return {'field_id': field_id, 'status': 'error', 'error': str(e)}

    usable = [o for o in observations if o['ndvi'] is not None and o['cloud_pct'] <= MAX_CLOUD_PCT]
    if not usable:
        logger.info('Поле %s: нет пригодных снимков (найдено дат: %s)', field_id, len(observations))
        return {'field_id': field_id, 'status': 'no_clear_images', 'checked': len(observations)}

    lat = extract_geometry_center(field.geometry)['lat']
    existing = SatelliteScan.query.filter_by(field_id=field.id).order_by(SatelliteScan.scan_date).all()
    known = {s.scan_date for s in existing}
    timeline = [(s.scan_date, s.ndvi) for s in existing if s.ndvi is not None]

    added = []
    for o in usable:
        if o['date'] in known:
            continue
        before = [t for t in timeline if t[0] < o['date']]
        prev = max(before, key=lambda t: t[0]) if before else None
        prev_ndvi = prev[1] if prev and o['date'] - prev[0] <= timedelta(days=MAX_GAP_DAYS) else None

        scan = SatelliteScan(
            field_id=field.id,
            ndvi=round(o['ndvi'], 4),
            ndre=round(o['ndre'], 4) if o['ndre'] is not None else None,
            evi=round(o['evi'], 4) if o['evi'] is not None else None,
            cloud_cover=o['cloud_pct'],
            risk_level=classify_risk(o['ndvi'], prev_ndvi, o['ndvi_std'], o['date'].month, lat),
            scan_date=o['date'],
        )
        db.session.add(scan)
        timeline.append((o['date'], o['ndvi']))
        added.append(scan)

    if added:
        db.session.commit()
    latest = added[-1] if added else None
    logger.info('Поле %s: новых снимков %s', field_id, len(added))
    return {
        'field_id': field_id,
        'status': 'ok' if added else 'up_to_date',
        'new_scans': len(added),
        'ndvi': latest.ndvi if latest else None,
        'risk_level': latest.risk_level if latest else None,
        'scan_date': latest.scan_date.isoformat() if latest else None,
    }


@celery.task
def scan_all_fields():
    """Для celery beat: раз в сутки проверяет все поля, растягивая запросы по времени."""
    ids = [row.id for row in SatelliteField.query.with_entities(SatelliteField.id).all()]
    for i, field_id in enumerate(ids):
        scan_field_ndvi.apply_async((field_id,), countdown=i * 3)
    return {'queued': len(ids)}