from flask import Blueprint, jsonify
from flask_restx import Namespace, Resource
from sqlalchemy import text
from app import db

health_ns = Namespace('health', description='Проверка статуса сервиса')

@health_ns.route('')
class Health(Resource):
    @health_ns.doc('health_check')
    @health_ns.response(200, 'Сервис работает')
    def get(self):
        try:
            db.session.execute(text('SELECT 1'))

            result = db.session.execute(
                text("SELECT COUNT(*) FROM information_schema.tables WHERE table_schema = 'public'"))
            tables_count = result.scalar()

        except Exception as e:
            return jsonify({
                'status': 'error',
                'database': f'error: {str(e)}'
            }), 500

        return jsonify({
            'status': 'ok',
            'database': 'ok',
            'tables_count': tables_count
        })