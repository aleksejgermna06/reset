import json
import math

import numpy as np
import rasterio
from rasterio.mask import mask
from shapely import wkt
from shapely.geometry import shape, mapping, Point

MAX_FIELD_KM2 = 500.0
MIN_FIELD_KM2 = 0.00001  # ~10 м²
PHOTO_EXT = {'jpg', 'jpeg', 'png', 'webp'}


def parse_geometry(raw: str):
    """GeoJSON (Geometry или Feature) -> shapely; если не JSON, пробуем WKT."""
    try:
        data = json.loads(raw)
    except (TypeError, ValueError):
        return wkt.loads(raw)
    if isinstance(data, dict) and data.get('type') == 'Feature':
        data = data.get('geometry')
    return shape(data)


def validate_field_geometry(raw: str) -> str:
    """Проверяет контур поля и возвращает нормализованный GeoJSON (строка)."""
    try:
        geom = parse_geometry(raw)
    except Exception:
        raise ValueError('Не удалось прочитать контур поля')

    if geom.geom_type not in ('Polygon', 'MultiPolygon') or geom.is_empty:
        raise ValueError('Контур поля должен быть полигоном')

    minx, miny, maxx, maxy = geom.bounds
    if minx < -180 or maxx > 180 or miny < -90 or maxy > 90:
        raise ValueError('Координаты вне допустимого диапазона')
    if not geom.is_valid:
        raise ValueError('Контур поля самопересекается, поправьте точки')

    area_km2 = geom.area * (111.32 ** 2) * math.cos(math.radians(geom.centroid.y))
    if area_km2 > MAX_FIELD_KM2:
        raise ValueError(f'Поле слишком большое (максимум {int(MAX_FIELD_KM2)} км²)')
    if area_km2 < MIN_FIELD_KM2:
        raise ValueError('Поле слишком маленькое')

    return json.dumps(mapping(geom))


def to_geojson(raw: str) -> str:
    """Для старых записей (WKT): отдать фронту GeoJSON. Если не вышло, вернуть как есть."""
    try:
        return json.dumps(mapping(parse_geometry(raw)))
    except Exception:
        return raw


def extract_geometry_center(geometry: str) -> dict:
    centroid = parse_geometry(geometry).centroid
    return {'lat': centroid.y, 'lon': centroid.x}


def validate_report_photo(file_storage) -> bool:
    """Проверяет фото случая. Хранение (S3) и ML-анализ делает сервис заявок."""
    if not file_storage or not file_storage.filename:
        return False
    ext = file_storage.filename.rsplit('.', 1)[-1].lower()
    if ext not in PHOTO_EXT:
        raise ValueError('Фото: допустимы jpg, png или webp')
    return True


def calculate_ndvi(tiff_path: str, lat: float, lon: float) -> float:
    with rasterio.open(tiff_path) as src:
        geom = [{'type': 'Point', 'coordinates': [lon, lat]}]
        try:
            out_image, _ = mask(src, geom, crop=True, nodata=0)
            bands = src.indexes
            red_index = None
            nir_index = None
            for idx in bands:
                if src.band_description(idx) == 'B4':
                    red_index = idx
                if src.band_description(idx) == 'B8':
                    nir_index = idx
            if red_index is None or nir_index is None:
                return None
            red = out_image[red_index - 1].astype(float)
            nir = out_image[nir_index - 1].astype(float)
            ndvi = (nir - red) / (nir + red + 1e-10)
            return float(np.nanmean(ndvi))
        except (rasterio.errors.RasterioIOError, ValueError, IndexError) as e:
            print(f"NDVI calculation failed: {e}")
            return None


def get_weather(lat: float, lon: float) -> dict:
    import httpx
    params = {
        'latitude': lat,
        'longitude': lon,
        'current': 'temperature_2m,relative_humidity_2m,wind_speed_10m,precipitation',
        'timezone': 'auto',
    }
    response = httpx.get("https://api.open-meteo.com/v1/forecast", params=params, timeout=10)
    response.raise_for_status()
    return response.json()