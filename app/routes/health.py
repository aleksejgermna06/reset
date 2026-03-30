from flask import Blueprint, jsonify
from app import db
from sqlalchemy import text

health_bp = Blueprint('health', __name__)

@health_bp.route('/health', methods=['GET'])
def health():
    try:
        db.session.execute(text('SELECT 1'))

        result = db.session.execute(
            text("SELECT COUNT(*) FROM information_schema.tables WHERE table_schema = 'public'"))
        tables_count = result.scalar()

        return jsonify({
            'status': 'ok',
            'database': 'ok',
            'tables_count': tables_count
        })
    except Exception as e:
        return jsonify({
            'status': 'error',
            'database': f'error: {str(e)}'
        }), 500