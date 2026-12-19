from flask import request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from flask_restx import Resource, Namespace
from app.qr.service import QRCodeService

qr_ns = Namespace('qr', description='QR-коды для диагнозов')


@qr_ns.route('/generate/<int:diagnosis_id>')
class GenerateQR(Resource):
    @jwt_required()
    def post(self, diagnosis_id):
        """Сгенерировать QR-код для диагноза"""
        user_id = get_jwt_identity()
        data = request.get_json() or {}
        plant_name = data.get('plant_name')

        try:
            qr_data = QRCodeService.generate_qr_for_diagnosis(
                diagnosis_id=diagnosis_id,
                user_id=user_id,
                plant_name=plant_name
            )
            qr_image = QRCodeService.generate_qr_image(qr_data['qr_token'])
            qr_data['qr_image'] = qr_image

            return qr_data, 200
        except Exception as e:
            return {'error': str(e)}, 400


@qr_ns.route('/<string:token>')
class QRRedirect(Resource):
    def get(self, token):
        """Получить диагноз по QR-токену"""
        diagnosis = QRCodeService.get_diagnosis_by_token(token)
        if not diagnosis:
            return {'error': 'QR-код недействителен'}, 404
        return diagnosis, 200