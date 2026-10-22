LEVELS = ('low', 'medium', 'high')

NDVI_OK = 0.60
NDVI_WEAK = 0.40
DROP_STRONG = 0.15
DROP_NOTICEABLE = 0.08
PATCHY_STD = 0.15
MAX_GAP_DAYS = 30

SEASON_NORTH = (4, 10)
SEASON_SOUTH = (10, 4)


def in_growing_season(month: int, lat: float) -> bool:
    a, b = SEASON_NORTH if lat >= 0 else SEASON_SOUTH
    return a <= month <= b if a <= b else (month >= a or month <= b)


def classify_risk(ndvi, prev_ndvi=None, ndvi_std=None, month=None, lat=0.0) -> str:
    if ndvi is None:
        return 'unknown'
    if month is not None and not in_growing_season(month, lat):
        return 'unknown'

    level = 0 if ndvi >= NDVI_OK else 1 if ndvi >= NDVI_WEAK else 2

    if prev_ndvi is not None:
        drop = prev_ndvi - ndvi
        if drop >= DROP_STRONG:
            level = min(2, level + 1)
        elif drop >= DROP_NOTICEABLE:
            level = max(level, 1)

    if ndvi_std is not None and ndvi >= NDVI_WEAK and ndvi_std >= PATCHY_STD:
        level = max(level, 1)

    return LEVELS[level]