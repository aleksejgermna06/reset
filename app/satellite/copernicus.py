import logging
import math
import os
import time
from datetime import datetime, timedelta

import httpx

logger = logging.getLogger(__name__)

TOKEN_URL = 'https://identity.dataspace.copernicus.eu/auth/realms/CDSE/protocol/openid-connect/token'
STATS_URL = 'https://sh.dataspace.copernicus.eu/statistics/v1'
MAX_RASTER_PX = 1500
MIN_VALID_PIXELS = 5


class CopernicusError(Exception):
    """Постоянная ошибка (повторять бессмысленно)."""


class CopernicusTemporaryError(CopernicusError):
    """Сеть, 429, 5xx: имеет смысл повторить позже."""


class CopernicusNotConfigured(CopernicusError):
    """Не заданы CDSE_CLIENT_ID / CDSE_CLIENT_SECRET."""

EVALSCRIPT = """
//VERSION=3
function setup() {
  return {
    input: [{ bands: ["B02", "B04", "B05", "B08", "SCL", "dataMask"] }],
    output: [
      { id: "veg", bands: ["ndvi", "ndre", "evi"], sampleType: "FLOAT32" },
      { id: "cloud", bands: 1, sampleType: "FLOAT32" },
      { id: "dataMask", bands: ["veg", "cloud"] }
    ]
  };
}
function clamp(x, a, b) { return Math.max(a, Math.min(b, x)); }
function evaluatePixel(s) {
  var scl = s.SCL;
  var bad = (scl == 0 || scl == 1 || scl == 3 || scl == 8 || scl == 9 || scl == 10 || scl == 11) ? 1 : 0;
  var water = (scl == 6) ? 1 : 0;
  var sumRed = s.B08 + s.B04;
  var sumRe = s.B08 + s.B05;
  var eviDen = s.B08 + 6 * s.B04 - 7.5 * s.B02 + 1;
  var ok = (s.dataMask == 1 && bad == 0 && water == 0 && sumRed > 0 && sumRe > 0 && eviDen != 0) ? 1 : 0;
  return {
    veg: [
      (s.B08 - s.B04) / (sumRed || 1),
      (s.B08 - s.B05) / (sumRe || 1),
      clamp(2.5 * (s.B08 - s.B04) / (eviDen || 1), -1, 2)
    ],
    cloud: [bad],
    dataMask: [ok, s.dataMask]
  };
}
"""

_token = {'value': None, 'exp': 0.0}


def _get_token(force: bool = False) -> str:
    client_id = os.environ.get('CDSE_CLIENT_ID')
    secret = os.environ.get('CDSE_CLIENT_SECRET')
    if not client_id or not secret:
        raise CopernicusNotConfigured('Не заданы CDSE_CLIENT_ID / CDSE_CLIENT_SECRET')
    if not force and _token['value'] and time.time() < _token['exp'] - 30:
        return _token['value']
    try:
        r = httpx.post(TOKEN_URL, timeout=20, data={
            'grant_type': 'client_credentials', 'client_id': client_id, 'client_secret': secret})
    except httpx.HTTPError as e:
        raise CopernicusTemporaryError(f'Сервис авторизации недоступен: {e}') from e
    if r.status_code >= 500:
        raise CopernicusTemporaryError(f'Авторизация: HTTP {r.status_code}')
    if r.status_code != 200:
        raise CopernicusError('Не удалось получить токен: проверьте CDSE_CLIENT_ID и CDSE_CLIENT_SECRET')
    data = r.json()
    _token.update(value=data['access_token'], exp=time.time() + data.get('expires_in', 300))
    return _token['value']


def build_request(geometry: str, date_from: datetime, date_to: datetime) -> dict:
    from shapely.geometry import mapping
    from app.satellite.utils import parse_geometry

    geom = parse_geometry(geometry)
    minx, miny, maxx, maxy = geom.bounds
    res_y = 10 / 111320
    res_x = res_y / max(math.cos(math.radians((miny + maxy) / 2)), 0.01)
    k = max(1.0, (maxx - minx) / res_x / MAX_RASTER_PX, (maxy - miny) / res_y / MAX_RASTER_PX)
    iso = '%Y-%m-%dT%H:%M:%SZ'
    return {
        'input': {
            'bounds': {
                'geometry': mapping(geom),
                'properties': {'crs': 'http://www.opengis.net/def/crs/EPSG/0/4326'},
            },
            'data': [{'type': 'sentinel-2-l2a', 'dataFilter': {'mosaickingOrder': 'leastCC'}}],
        },
        'aggregation': {
            'timeRange': {'from': date_from.strftime(iso), 'to': date_to.strftime(iso)},
            'aggregationInterval': {'of': 'P1D'},
            'evalscript': EVALSCRIPT,
            'resx': res_x * k,
            'resy': res_y * k,
        },
    }


def _num(v):
    try:
        f = float(v)
    except (TypeError, ValueError):
        return None
    return None if math.isnan(f) else f


def parse_intervals(payload: dict) -> list:
    """Ответ Statistical API -> список наблюдений (только дни, где был снимок над полем)."""
    result = []
    for item in payload.get('data', []):
        try:
            outs = item['outputs']
            bands = outs['veg']['bands']
            ndvi_s = bands['ndvi']['stats']
            cloud_s = outs['cloud']['bands']['B0']['stats']
            if cloud_s['sampleCount'] == cloud_s['noDataCount']:
                continue  # в этот день над полем снимка нет
            cloud = _num(cloud_s.get('mean'))
            n_valid = ndvi_s['sampleCount'] - ndvi_s['noDataCount']
            if cloud is None:
                continue
            ndvi = _num(ndvi_s.get('mean')) if n_valid >= MIN_VALID_PIXELS else None
            result.append({
                'date': datetime.strptime(item['interval']['from'], '%Y-%m-%dT%H:%M:%SZ'),
                'cloud_pct': round(cloud * 100, 1),
                'n_valid': n_valid,
                'ndvi': ndvi,
                'ndvi_std': _num(ndvi_s.get('stDev')) if ndvi is not None else None,
                'ndre': _num(bands['ndre']['stats'].get('mean')) if ndvi is not None else None,
                'evi': _num(bands['evi']['stats'].get('mean')) if ndvi is not None else None,
            })
        except (KeyError, TypeError):
            logger.warning('Неожиданный формат интервала Statistical API: %s', item)
    return sorted(result, key=lambda o: o['date'])


def fetch_field_indices(geometry: str, lookback_days: int = 45, now: datetime = None) -> list:
    now = now or datetime.utcnow()
    start = (now - timedelta(days=lookback_days)).replace(hour=0, minute=0, second=0, microsecond=0)
    end = (now + timedelta(days=1)).replace(hour=0, minute=0, second=0, microsecond=0)
    body = build_request(geometry, start, end)

    for attempt in (1, 2):
        token = _get_token(force=attempt == 2)
        try:
            r = httpx.post(STATS_URL, json=body, timeout=120, headers={
                'Authorization': f'Bearer {token}', 'Accept': 'application/json'})
        except httpx.HTTPError as e:
            raise CopernicusTemporaryError(f'Statistical API недоступен: {e}') from e
        if r.status_code == 401 and attempt == 1:
            continue
        if r.status_code == 429 or r.status_code >= 500:
            raise CopernicusTemporaryError(f'Statistical API: HTTP {r.status_code}')
        if r.status_code != 200:
            raise CopernicusError(f'Statistical API: HTTP {r.status_code}: {r.text[:300]}')
        return parse_intervals(r.json())
    raise CopernicusError('Не удалось авторизоваться в Copernicus')