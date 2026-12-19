from flask import Blueprint, render_template
from flask_jwt_extended import jwt_required, get_jwt_identity

satellite_bp = Blueprint('satellite', __name__, template_folder='templates')


@satellite_bp.route('/')
@jwt_required(optional=True)
def satellite_dashboard():
    """Страница спутникового мониторинга"""
    return render_template('satellite.html')

@satellite_bp.route('/passport/<int:field_id>')
@jwt_required(optional=True)
def field_passport(field_id):
    """Паспорт поля. Данные страница сама берёт из API, id читает из адреса."""
    return render_template('satellite_passport.html')