import qrcode
import uuid
from io import BytesIO
import base64
from app import db
from app.models.diagnosis import Diagnosis
from flask import current_app


class QRCodeService:

    @staticmethod
    def generate_qr_for_diagnosis(diagnosis_id: int, user_id: int, plant_name: str = None) -> dict:
        diagnosis = Diagnosis.query.get(diagnosis_id)
        if not diagnosis:
            raise Exception("Диагноз не найден")

        if diagnosis.request.client_id != user_id:
            raise Exception("Нет доступа")

        if not diagnosis.qr_token:
            diagnosis.qr_token = uuid.uuid4().hex
            diagnosis.plant_name = plant_name or f"Растение #{diagnosis.request_id}"
            db.session.commit()

        return QRCodeService.get_qr_data(diagnosis)

    @staticmethod
    def get_qr_data(diagnosis: Diagnosis) -> dict:
        base_url = current_app.config.get('BASE_URL', 'https://your-domain.com')

        return {
            "diagnosis_id": diagnosis.id,
            "request_id": diagnosis.request_id,
            "plant_name": diagnosis.plant_name,
            "qr_token": diagnosis.qr_token,
            "qr_url": f"{base_url}/qr/{diagnosis.qr_token}",
            "created_at": diagnosis.created_at.isoformat()
        }

    @staticmethod
    def generate_qr_image(qr_token: str) -> str:
        base_url = current_app.config.get('BASE_URL', 'https://your-domain.com')
        qr_url = f"{base_url}/qr/{qr_token}"

        qr = qrcode.QRCode(version=1, box_size=10, border=4)
        qr.add_data(qr_url)
        qr.make(fit=True)

        img = qr.make_image(fill_color="#2e7d32", back_color="white")

        buffered = BytesIO()
        img.save(buffered, format="PNG")
        img_base64 = base64.b64encode(buffered.getvalue()).decode()

        return f"data:image/png;base64,{img_base64}"

    @staticmethod
    def get_diagnosis_by_token(token: str) -> dict:
        diagnosis = Diagnosis.query.filter_by(qr_token=token).first()
        if not diagnosis:
            return None

        return {
            "id": diagnosis.id,
            "plant_name": diagnosis.plant_name,
            "diagnosis_text": diagnosis.diagnosis_text,
            "treatment_plan": diagnosis.treatment_plan,
            "recommendation": diagnosis.recommendation,
            "created_at": diagnosis.created_at.isoformat() if diagnosis.created_at else None,
            "expert_name": diagnosis.expert.username if diagnosis.expert else None
        }