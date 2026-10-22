from pydantic import BaseModel
from datetime import datetime
from typing import Optional, List


class FieldCreate(BaseModel):
    name: str
    geometry: str  # GeoJSON-строка (WKT тоже принимается и конвертируется)


class FieldUpdate(BaseModel):
    name: Optional[str] = None
    geometry: Optional[str] = None


class FieldResponse(BaseModel):
    id: int
    name: str
    geometry: str
    created_at: datetime


class ReportCreate(BaseModel):
    culture: str
    symptoms: List[str] = []
    text: str = ''
    lat: float
    lng: float
    field_id: Optional[int] = None


class WeatherResponse(BaseModel):
    temperature: float
    precipitation: float
    humidity: float
    wind_speed: float
    recorded_at: str


class RiskResponse(BaseModel):
    field_id: int
    field_name: str
    ndvi: Optional[float] = None
    risk_level: str
    weather: Optional[WeatherResponse] = None
    last_scan: Optional[str] = None