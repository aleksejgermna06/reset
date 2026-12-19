from typing import List, Dict, Any, Optional, Union
from app.models.request import Request
from app.utils.s3_storage import build_public_url_from_s3_url


class RequestMapper:

    @staticmethod
    def to_response(request_obj: Union[Request, Any]) -> Dict[str, Any]:

        if hasattr(request_obj, 'model_dump'):
            data = request_obj.model_dump(mode='json')
            if 'photos' not in data:
                data['photos'] = []
            if 'updated_at' not in data:
                data['updated_at'] = None
            return data

        return {
            "id": request_obj.id,
            "client_id": request_obj.client_id,
            "description": request_obj.description,
            "care_conditions": request_obj.care_conditions or {},
            "status": request_obj.status.value if hasattr(request_obj.status, 'value') else request_obj.status,
            "created_at": request_obj.created_at.isoformat() if request_obj.created_at else None,
            "updated_at": request_obj.updated_at.isoformat() if request_obj.updated_at else None,
            "photos": [RequestMapper._photo_to_dict(photo) for photo in request_obj.photos]
        }

    @staticmethod
    def _photo_to_dict(photo_obj: Any) -> Dict[str, Any]:

        if hasattr(photo_obj, 'model_dump'):
            return photo_obj.model_dump(mode='json')

        return {
            "id": photo_obj.id,
            "diagnostic_request_id": photo_obj.diagnostic_request_id,
            "s3_url": "s3://...",
            "thumbnail_url": "http://...",
            "url": build_public_url_from_s3_url(photo_obj.s3_url),
            "is_main": photo_obj.is_main,
            "uploaded_at": photo_obj.uploaded_at.isoformat() if photo_obj.uploaded_at else None,
            "ml_status": photo_obj.ml_status.value if hasattr(photo_obj.ml_status, 'value') else photo_obj.ml_status,
            "primary_diseases": photo_obj.primary_diseases,
            "analysis_report": photo_obj.analysis_report
        }

    @staticmethod
    def to_list_response(
            requests_list: List[Union[Request, Any]],
            total: int,
            page: int,
            per_page: int = 10
    ) -> Dict[str, Any]:
        return {
            "items": [RequestMapper.to_response(req) for req in requests_list],
            "total": total,
            "page": page,
            "per_page": per_page,
            "total_pages": (total + per_page - 1) // per_page if total > 0 else 0
        }

    @staticmethod
    def to_photo_response(photo_obj: Any) -> Dict[str, Any]:
        return RequestMapper._photo_to_dict(photo_obj)

    @staticmethod
    def to_photos_list_response(
            photos_list: List[Any],
            request_id: Optional[int] = None
    ) -> Dict[str, Any]:
        result = {
            "photos": [RequestMapper._photo_to_dict(photo) for photo in photos_list],
            "total": len(photos_list)
        }
        if request_id:
            result["request_id"] = request_id
        return result

    @staticmethod
    def to_available_response(request: Request) -> Dict[str, Any]:
        """Сериализация доступной заявки для эксперта"""
        return {
            "id": request.id,
            "title": getattr(request, 'title', 'Заявка на диагностику'),
            "description": request.description,
            "client_name": request.client.username if request.client else None,
            "created_at": request.created_at.isoformat() if request.created_at else None,
            "plant_type": getattr(request, 'plant_type', None),
            "photos_count": len(request.photos),
            "care_conditions": request.care_conditions,
            "urgency": getattr(request, 'urgent', False)
        }