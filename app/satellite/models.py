from app import db
from datetime import datetime


class SatelliteField(db.Model):
    __tablename__ = 'satellite_fields'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    name = db.Column(db.String(100), nullable=False)
    geometry = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class SatelliteScan(db.Model):
    __tablename__ = 'satellite_scans'

    id = db.Column(db.Integer, primary_key=True)
    field_id = db.Column(db.Integer, db.ForeignKey('satellite_fields.id'), nullable=False)
    ndvi = db.Column(db.Float, nullable=True)
    ndre = db.Column(db.Float, nullable=True)
    evi = db.Column(db.Float, nullable=True)
    cloud_cover = db.Column(db.Float, nullable=True)
    risk_level = db.Column(db.String(20), default='unknown')
    scan_date = db.Column(db.DateTime, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    field = db.relationship('SatelliteField', backref='scans')


class SatelliteWeather(db.Model):
    __tablename__ = 'satellite_weather'

    id = db.Column(db.Integer, primary_key=True)
    field_id = db.Column(db.Integer, db.ForeignKey('satellite_fields.id'), nullable=False)
    temperature = db.Column(db.Float)
    precipitation = db.Column(db.Float)
    humidity = db.Column(db.Float)
    wind_speed = db.Column(db.Float)
    recorded_at = db.Column(db.DateTime, default=datetime.utcnow)

    field = db.relationship('SatelliteField', backref='weather_records')


class SatelliteReport(db.Model):
    """
    «Сообщить о проблеме»: запись о болезни растения на карте.
    По сути комментарий для общего понимания: видна всем, эксперты меняют статус.
    """
    __tablename__ = 'satellite_reports'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    field_id = db.Column(db.Integer, db.ForeignKey('satellite_fields.id'), nullable=True)
    culture = db.Column(db.String(50), nullable=False)
    symptoms = db.Column(db.Text, nullable=False, default='[]')
    text = db.Column(db.Text, nullable=False, default='')
    lat = db.Column(db.Float, nullable=False)
    lng = db.Column(db.Float, nullable=False)
    photo_path = db.Column(db.String(255), nullable=True)
    status = db.Column(db.String(20), nullable=False, default='new')  # new / work / done
    expert_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    request_id = db.Column(db.Integer, db.ForeignKey('requests.id', ondelete='SET NULL'), nullable=True, index=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)