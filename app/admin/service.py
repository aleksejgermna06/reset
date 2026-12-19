from datetime import timedelta
from typing import Any, Dict, Optional

from app.admin.repository import AdminRepository, _enum_val
from app.auth.enums.user_role_enum import UserRole
from app.core.error_handlers.error_code import ErrorCode
from app.core.error_handlers.service_error import ServiceError
from app.expert_moderation.enums.enums import ResponseStatus
from app.models.chat_group import ChatGroup
from app.models.complaint import ComplaintStatus
from app.models.directory_diseases import DirectoryDisease
from app.models.notification import Notification
from app.models.partner_plant import PartnerPlant
from app.models.user import User
from app.profiles.enums.notification_type_enum import NotificationType
from app.requests.enums.statuses import PaymentStatus, RequestStatus
from app.utils.time import utc_now


class AdminService:
    def __init__(self, repository: Optional[AdminRepository] = None):
        self._repo = repository or AdminRepository()

    def ensure_admin(self, admin_id: int) -> User:
        admin = self._repo.get_user(admin_id)
        if not admin:
            raise ServiceError(ErrorCode.USER_NOT_FOUND, status_code=404)
        if _enum_val(admin.role) != UserRole.ADMIN.value:
            raise ServiceError(ErrorCode.FORBIDDEN, "Недостаточно прав", status_code=403)
        return admin

    def _page_payload(self, items, total, page, per_page, mapper) -> Dict[str, Any]:
        page = max(page, 1)
        per_page = min(max(per_page, 1), 100)
        return {
            "items": [mapper(item) for item in items],
            "total": total,
            "page": page,
            "per_page": per_page,
            "total_pages": (total + per_page - 1) // per_page if per_page else 0,
        }

    def serialize_user(self, user: User, with_counts: bool = False) -> Dict[str, Any]:
        payload = user.to_dict()
        payload["created_at"] = user.created_at.isoformat() if user.created_at else None
        payload["blocked_at"] = user.blocked_at.isoformat() if user.blocked_at else None
        payload["block_reason"] = user.block_reason
        payload["muted_until"] = user.muted_until.isoformat() if user.muted_until else None
        if with_counts:
            payload["counts"] = self._repo.user_related_counts(user.id)
        return payload

    def serialize_request(self, item) -> Dict[str, Any]:
        data = item.to_dict()
        client = getattr(item, "client", None)
        data["client_username"] = client.username if client else None
        data["client_email"] = client.email if client else None
        return data

    def serialize_application(self, app) -> Dict[str, Any]:
        expert = getattr(app, "expert", None)
        return {
            "id": app.id,
            "expert_id": app.expert_id,
            "expert_name": expert.username if expert else None,
            "expert_email": expert.email if expert else None,
            "status": _enum_val(app.status),
            "note": app.note,
            "rejection_comment": app.rejection_comment,
            "created_at": app.created_at.isoformat() if app.created_at else None,
        }

    def serialize_disease(self, item: DirectoryDisease) -> Dict[str, Any]:
        return {
            "id": item.id,
            "name": item.name,
            "description": item.description,
            "symptoms": item.symptoms,
            "treatment_general": item.treatment_general,
        }

    def serialize_partner(self, item: PartnerPlant) -> Dict[str, Any]:
        data = item.to_dict()
        data["is_active"] = bool(item.is_active)
        data["created_at"] = item.created_at.isoformat() if item.created_at else None
        return data

    def get_me(self, admin_id: int) -> Dict[str, Any]:
        admin = self.ensure_admin(admin_id)
        return self.serialize_user(admin)

    def get_stats(self, admin_id: int) -> Dict[str, Any]:
        self.ensure_admin(admin_id)
        week = utc_now() - timedelta(days=7)

        from app.models.diagnosis import Diagnosis
        from app.models.request import Request
        from app.satellite.models import SatelliteField, SatelliteReport

        try:
            satellite_fields = SatelliteField.query.count()
            satellite_reports = SatelliteReport.query.filter_by(status="new").count()
        except Exception:
            satellite_fields = 0
            satellite_reports = 0

        try:
            from app.finance.balance_admins.service_admin_finance import AdminFinanceService

            finance = AdminFinanceService().get_statistics()
        except Exception:
            finance = {
                "total_revenue": 0,
                "total_expert_payouts": 0,
                "total_admin_fees": 0,
                "platform_profit": 0,
                "pending_withdrawals": 0,
            }

        return {
            "users": {
                "total": self._repo.count_users(),
                "clients": self._repo.count_users(role=UserRole.CLIENT),
                "experts": self._repo.count_users(role=UserRole.EXPERT),
                "admins": self._repo.count_users(role=UserRole.ADMIN),
                "blocked": self._repo.count_users(is_blocked=True),
                "unverified": self._repo.count_users(is_verified=False),
                "new_week": self._repo.count_since(User, User.created_at, week),
            },
            "requests": {
                "total": Request.query.count(),
                "open": self._repo.request_status_open_count(),
                "by_status": self._repo.group_counts(Request, Request.status),
                "by_payment": self._repo.group_counts(Request, Request.payment_status),
                "new_week": self._repo.count_since(Request, Request.created_at, week),
            },
            "applications_pending": self._repo.pending_applications_count(),
            "complaints_open": self._repo.pending_complaints_count(),
            "withdrawals_pending": self._repo.pending_withdrawals_count(),
            "diagnoses_total": Diagnosis.query.count(),
            "avg_expert_rating": self._repo.avg_rating(),
            "satellite_fields": satellite_fields,
            "satellite_reports_new": satellite_reports,
            "finance": finance,
            "series": {
                "users": self._repo.daily_series(User, User.created_at, 14),
                "requests": self._repo.daily_series(Request, Request.created_at, 14),
            },
        }

    def get_overview(self, admin_id: int) -> Dict[str, Any]:
        stats = self.get_stats(admin_id)
        stats["recent_users"] = [self.serialize_user(u) for u in self._repo.recent_users()]
        stats["recent_requests"] = [self.serialize_request(r) for r in self._repo.recent_requests()]
        stats["recent_applications"] = [
            self.serialize_application(a) for a in self._repo.pending_applications()
        ]
        stats["alerts"] = self._build_alerts(stats)
        return stats

    def _build_alerts(self, stats: Dict[str, Any]) -> list:
        alerts = []
        if stats["applications_pending"]:
            alerts.append(
                {
                    "level": "warning",
                    "title": "Заявки экспертов",
                    "text": f"{stats['applications_pending']} заявок ждут модерации",
                    "section": "applications",
                }
            )
        if stats["complaints_open"]:
            alerts.append(
                {
                    "level": "danger",
                    "title": "Жалобы",
                    "text": f"{stats['complaints_open']} открытых жалоб",
                    "section": "complaints",
                }
            )
        if stats["withdrawals_pending"]:
            alerts.append(
                {
                    "level": "warning",
                    "title": "Выводы средств",
                    "text": f"{stats['withdrawals_pending']} запросов на вывод",
                    "section": "finance",
                }
            )
        if stats["users"]["blocked"]:
            alerts.append(
                {
                    "level": "info",
                    "title": "Блокировки",
                    "text": f"{stats['users']['blocked']} заблокированных аккаунтов",
                    "section": "users",
                }
            )
        if stats.get("satellite_reports_new"):
            alerts.append(
                {
                    "level": "info",
                    "title": "Спутник",
                    "text": f"{stats['satellite_reports_new']} новых сообщений о болезнях полей",
                    "section": "satellite",
                }
            )
        return alerts

    def list_users(self, admin_id: int, **kwargs) -> Dict[str, Any]:
        self.ensure_admin(admin_id)
        items, total = self._repo.list_users(**kwargs)
        return self._page_payload(
            items, total, kwargs["page"], kwargs["per_page"], self.serialize_user
        )

    def get_user(self, admin_id: int, user_id: int) -> Dict[str, Any]:
        self.ensure_admin(admin_id)
        user = self._repo.get_user(user_id)
        if not user:
            raise ServiceError(ErrorCode.USER_NOT_FOUND, status_code=404)
        return self.serialize_user(user, with_counts=True)

    def update_user(self, admin_id: int, user_id: int, data: Dict[str, Any]) -> Dict[str, Any]:
        admin = self.ensure_admin(admin_id)
        user = self._repo.get_user(user_id)
        if not user:
            raise ServiceError(ErrorCode.USER_NOT_FOUND, status_code=404)

        if "role" in data and data["role"]:
            try:
                new_role = UserRole(data["role"])
            except ValueError:
                raise ServiceError(ErrorCode.INVALID_ROLE, "Некорректная роль")
            if user.id == admin.id and new_role != UserRole.ADMIN:
                raise ServiceError(
                    ErrorCode.FORBIDDEN, "Нельзя снять с себя роль администратора", status_code=403
                )
            if (
                _enum_val(user.role) == UserRole.ADMIN.value
                and new_role != UserRole.ADMIN
                and self._repo.count_admins() <= 1
            ):
                raise ServiceError(
                    ErrorCode.FORBIDDEN, "Нельзя удалить последнего администратора", status_code=403
                )
            user.role = new_role

        if "is_verified" in data and data["is_verified"] is not None:
            user.is_verified = bool(data["is_verified"])

        if "is_blocked" in data and data["is_blocked"] is not None:
            self._apply_block(admin, user, bool(data["is_blocked"]), data.get("block_reason"))

        if "block_reason" in data and data.get("is_blocked") is None:
            user.block_reason = data.get("block_reason")

        if "is_muted" in data and data["is_muted"] is not None:
            user.is_muted = bool(data["is_muted"])
            user.muted_until = utc_now() + timedelta(days=7) if user.is_muted else None

        for field in ("full_name", "phone", "bio"):
            if field in data and data[field] is not None:
                setattr(user, field, data[field])

        self._repo.commit()
        return self.serialize_user(user, with_counts=True)

    def _apply_block(self, admin: User, user: User, blocked: bool, reason: Optional[str]) -> None:
        if user.id == admin.id and blocked:
            raise ServiceError(ErrorCode.FORBIDDEN, "Нельзя заблокировать себя", status_code=403)
        user.is_blocked = blocked
        if blocked:
            user.block_reason = reason or user.block_reason or "Нарушение правил платформы"
            user.blocked_at = utc_now()
        else:
            user.block_reason = None
            user.blocked_at = None

    def list_requests(self, admin_id: int, **kwargs) -> Dict[str, Any]:
        self.ensure_admin(admin_id)
        items, total = self._repo.list_requests(**kwargs)
        return self._page_payload(
            items, total, kwargs["page"], kwargs["per_page"], self.serialize_request
        )

    def update_request_status(
        self, admin_id: int, request_id: int, status: str, payment_status: Optional[str] = None
    ) -> Dict[str, Any]:
        self.ensure_admin(admin_id)
        item = self._repo.get_request(request_id)
        if not item:
            raise ServiceError(ErrorCode.REQUEST_NOT_FOUND, status_code=404)
        if status:
            try:
                item.status = RequestStatus(status)
            except ValueError:
                raise ServiceError(ErrorCode.INVALID_REQUEST_STATUS, "Некорректный статус заявки")
        if payment_status:
            try:
                item.payment_status = PaymentStatus(payment_status)
            except ValueError:
                raise ServiceError(ErrorCode.VALIDATION_ERROR, "Некорректный статус оплаты")
        self._repo.commit()
        return self.serialize_request(item)

    def list_diagnoses(self, admin_id: int, q, page, per_page, sort=None, order=None) -> Dict[str, Any]:
        self.ensure_admin(admin_id)
        items, total = self._repo.list_diagnoses(q, page, per_page, sort, order)

        def mapper(item):
            data = item.to_dict()
            data["plant_name"] = item.plant_name
            data["expert_name"] = item.expert.username if item.expert else None
            return data

        return self._page_payload(items, total, page, per_page, mapper)

    def list_applications(
        self, admin_id: int, status, page, per_page, q=None, sort=None, order=None
    ) -> Dict[str, Any]:
        self.ensure_admin(admin_id)
        items, total = self._repo.list_applications(status, page, per_page, q, sort, order)
        return self._page_payload(items, total, page, per_page, self.serialize_application)

    def process_application(
        self, admin_id: int, application_id: int, status: str, reason: Optional[str]
    ) -> Dict[str, Any]:
        self.ensure_admin(admin_id)
        from app.expert_moderation.repository import ExpertModerationRepository
        from app.expert_moderation.service import ExpertModerationService

        mapped = "approved" if status in ("approve", "approved", "accepted") else status
        if mapped in ("reject", "rejected", "decline"):
            mapped = "declined"
        service = ExpertModerationService(ExpertModerationRepository())
        return service.process_application(application_id, admin_id, mapped, reason)

    def list_complaints(
        self, admin_id: int, status, page, per_page, q=None, sort=None, order=None
    ) -> Dict[str, Any]:
        self.ensure_admin(admin_id)
        items, total = self._repo.list_complaints(status, page, per_page, q, sort, order)
        return self._page_payload(items, total, page, per_page, lambda c: c.to_dict())

    def update_complaint(
        self, admin_id: int, complaint_id: int, status: str, response: Optional[str]
    ) -> Dict[str, Any]:
        self.ensure_admin(admin_id)
        allowed = {
            ComplaintStatus.PENDING,
            ComplaintStatus.IN_PROGRESS,
            ComplaintStatus.RESOLVED,
            ComplaintStatus.REJECTED,
        }
        if status not in allowed:
            raise ServiceError(ErrorCode.VALIDATION_ERROR, "Некорректный статус жалобы")
        from app.telegram.service_complaints import ComplaintService

        return ComplaintService.update_status(complaint_id, status, admin_id, response)

    def list_diseases(self, admin_id: int, q, page, per_page, sort=None, order=None) -> Dict[str, Any]:
        self.ensure_admin(admin_id)
        items, total = self._repo.list_diseases(q, page, per_page, sort, order)
        return self._page_payload(items, total, page, per_page, self.serialize_disease)

    def create_disease(self, admin_id: int, data: Dict[str, Any]) -> Dict[str, Any]:
        self.ensure_admin(admin_id)
        required = ("name", "description", "symptoms", "treatment_general")
        if any(not (data.get(key) or "").strip() for key in required):
            raise ServiceError(ErrorCode.VALIDATION_ERROR, "Заполните все поля справочника")
        disease = DirectoryDisease(
            name=data["name"].strip(),
            description=data["description"].strip(),
            symptoms=data["symptoms"].strip(),
            treatment_general=data["treatment_general"].strip(),
        )
        self._repo.add(disease)
        self._repo.commit()
        return self.serialize_disease(disease)

    def update_disease(self, admin_id: int, disease_id: int, data: Dict[str, Any]) -> Dict[str, Any]:
        self.ensure_admin(admin_id)
        disease = self._repo.get_disease(disease_id)
        if not disease:
            raise ServiceError(ErrorCode.NOT_FOUND, "Болезнь не найдена", status_code=404)
        for field in ("name", "description", "symptoms", "treatment_general"):
            if data.get(field):
                setattr(disease, field, data[field].strip())
        self._repo.commit()
        return self.serialize_disease(disease)

    def delete_disease(self, admin_id: int, disease_id: int) -> Dict[str, Any]:
        self.ensure_admin(admin_id)
        disease = self._repo.get_disease(disease_id)
        if not disease:
            raise ServiceError(ErrorCode.NOT_FOUND, "Болезнь не найдена", status_code=404)
        self._repo.delete(disease)
        self._repo.commit()
        return {"message": "Запись удалена"}

    def list_partners(
        self, admin_id: int, q, page, per_page, is_active=None, sort=None, order=None
    ) -> Dict[str, Any]:
        self.ensure_admin(admin_id)
        items, total = self._repo.list_partners(q, page, per_page, is_active, sort, order)
        return self._page_payload(items, total, page, per_page, self.serialize_partner)

    def save_partner(
        self, admin_id: int, data: Dict[str, Any], partner_id: Optional[int] = None
    ) -> Dict[str, Any]:
        self.ensure_admin(admin_id)
        if partner_id:
            partner = self._repo.get_partner(partner_id)
            if not partner:
                raise ServiceError(ErrorCode.NOT_FOUND, "Растение не найдено", status_code=404)
        else:
            slug = (data.get("slug") or "").strip()
            if not slug or not data.get("display_name") or not data.get("species"):
                raise ServiceError(ErrorCode.VALIDATION_ERROR, "Укажите slug, название и вид")
            if self._repo.get_partner_by_slug(slug):
                raise ServiceError(ErrorCode.VALIDATION_ERROR, "Такой slug уже существует")
            partner = PartnerPlant(
                slug=slug,
                display_name=data["display_name"],
                species=data["species"],
            )
            self._repo.add(partner)

        for field in (
            "display_name",
            "species",
            "disease_label",
            "ml_class_label",
            "partner_name",
            "partner_url",
            "image_url",
            "description",
        ):
            if field in data and data[field] is not None:
                setattr(partner, field, data[field])
        if "is_active" in data and data["is_active"] is not None:
            partner.is_active = bool(data["is_active"])
        if data.get("popularity_score") is not None:
            partner.popularity_score = float(data["popularity_score"])
        if data.get("care_profile") is not None:
            partner.care_profile = data["care_profile"]
        self._repo.commit()
        return self.serialize_partner(partner)

    def list_referrals(
        self, admin_id: int, page, per_page, q=None, sort=None, order=None
    ) -> Dict[str, Any]:
        self.ensure_admin(admin_id)
        items, total = self._repo.list_referrals(page, per_page, q, sort, order)

        def mapper(item):
            data = item.to_dict() if hasattr(item, "to_dict") else {
                "id": item.id,
                "user_id": item.user_id,
                "referrer_id": item.referrer_id,
                "referral_code": item.referral_code,
                "bonus_balance": float(item.bonus_balance or 0),
                "total_earned": float(item.total_earned or 0),
                "total_spent": float(item.total_spent or 0),
                "total_clicks": item.total_clicks,
                "total_conversions": item.total_conversions,
                "is_active": item.is_active,
                "commission_percent": item.commission_percent,
            }
            user = getattr(item, "user", None)
            data["username"] = user.username if user else None
            data["email"] = user.email if user else None
            return data

        return self._page_payload(items, total, page, per_page, mapper)

    def list_ml_examples(
        self, admin_id: int, corrected, page, per_page, q=None, trained=None, sort=None, order=None
    ) -> Dict[str, Any]:
        self.ensure_admin(admin_id)
        items, total = self._repo.list_ml_examples(
            corrected, page, per_page, q, trained, sort, order
        )
        return self._page_payload(items, total, page, per_page, lambda x: x.to_dict())

    def get_ml_status(self, admin_id: int) -> Dict[str, Any]:
        self.ensure_admin(admin_id)
        from app.ml.correction_model import load_correction_model

        stats = self._repo.ml_stats()
        model = load_correction_model()
        total = stats["total"]
        stats["correction_rate"] = round(stats["corrected"] / total * 100, 1) if total else 0.0
        stats["ai_accuracy"] = round(100 - stats["correction_rate"], 1) if total else None
        stats["model"] = {
            "trained_at": model.get("trained_at"),
            "examples_count": model.get("examples_count", 0),
            "rules_by_signature": len(model.get("by_signature") or {}),
            "rules_by_top_prediction": len(model.get("by_top_prediction") or {}),
        }
        return stats

    def retrain_ml(self, admin_id: int) -> Dict[str, Any]:
        self.ensure_admin(admin_id)
        from app.tasks.ml_retraining import retrain_correction_model

        try:
            task = retrain_correction_model.delay()
            return {"status": "queued", "task_id": getattr(task, "id", None)}
        except Exception:
            result = retrain_correction_model()
            return {"status": "completed", **result}

    def list_ratings(
        self, admin_id: int, page, per_page, q=None, rating=None, sort=None, order=None
    ) -> Dict[str, Any]:
        self.ensure_admin(admin_id)
        items, total = self._repo.list_ratings(page, per_page, q, rating, sort, order)

        def mapper(item):
            data = item.to_dict()
            data["expert_id"] = item.expert_id
            data["expert_name"] = item.expert.username if item.expert else None
            data["request_id"] = item.request_id
            return data

        return self._page_payload(items, total, page, per_page, mapper)

    def list_finance(
        self, admin_id: int, kind: str, status, page, per_page, sort=None, order=None
    ) -> Dict[str, Any]:
        self.ensure_admin(admin_id)
        if kind == "withdrawals":
            items, total = self._repo.list_withdrawals(status, page, per_page, sort, order)

            def mapper(item):
                data = item.to_dict()
                expert = getattr(item, "expert", None)
                data["expert_name"] = expert.username if expert else None
                data["expert_email"] = expert.email if expert else None
                return data

            return self._page_payload(items, total, page, per_page, mapper)

        items, total = self._repo.list_transactions(status, page, per_page, sort, order)
        return self._page_payload(items, total, page, per_page, lambda x: x.to_dict())

    def process_withdrawal(
        self, admin_id: int, withdrawal_id: int, approve: bool, rejection_reason: Optional[str]
    ) -> Dict[str, Any]:
        self.ensure_admin(admin_id)
        from app.finance.balance_admins.service_admin_finance import AdminFinanceService

        return AdminFinanceService().process_withdrawal(
            withdrawal_id, admin_id, approve, rejection_reason
        )

    def list_chats(self, admin_id: int, page, per_page) -> Dict[str, Any]:
        self.ensure_admin(admin_id)
        from app.models.chat_rooms import ChatRoom
        query = ChatRoom.query.order_by(ChatRoom.updated_at.desc())
        items, total = self._repo.paginate(query, page, per_page)
        return self._page_payload(items, total, page, per_page, lambda x: x.to_dict())

    def list_groups(self, admin_id: int, page, per_page) -> Dict[str, Any]:
        self.ensure_admin(admin_id)
        query = ChatGroup.query.order_by(ChatGroup.updated_at.desc())
        items, total = self._repo.paginate(query, page, per_page)
        return self._page_payload(items, total, page, per_page, lambda x: x.to_dict())

    def list_satellite(self, admin_id: int) -> Dict[str, Any]:
        self.ensure_admin(admin_id)
        from app.satellite.models import SatelliteField, SatelliteReport, SatelliteScan

        fields = (
            SatelliteField.query.order_by(SatelliteField.created_at.desc()).limit(100).all()
        )
        reports = (
            SatelliteReport.query.order_by(SatelliteReport.created_at.desc()).limit(100).all()
        )
        field_items = []
        for field in fields:
            owner = self._repo.get_user(field.user_id)
            last_scan = (
                SatelliteScan.query.filter_by(field_id=field.id)
                .order_by(SatelliteScan.scan_date.desc())
                .first()
            )
            field_items.append(
                {
                    "id": field.id,
                    "name": field.name,
                    "user_id": field.user_id,
                    "owner": owner.username if owner else None,
                    "created_at": field.created_at.isoformat() if field.created_at else None,
                    "ndvi": last_scan.ndvi if last_scan else None,
                    "risk_level": last_scan.risk_level if last_scan else None,
                    "scans": len(field.scans) if field.scans else 0,
                }
            )
        report_items = []
        for report in reports:
            author = self._repo.get_user(report.user_id)
            report_items.append(
                {
                    "id": report.id,
                    "user_id": report.user_id,
                    "author": author.username if author else None,
                    "culture": report.culture,
                    "symptoms": report.symptoms,
                    "text": report.text,
                    "status": report.status,
                    "lat": report.lat,
                    "lng": report.lng,
                    "created_at": report.created_at.isoformat() if report.created_at else None,
                }
            )
        return {"fields": field_items, "reports": report_items}

    def update_satellite_report(self, admin_id: int, report_id: int, status: str) -> Dict[str, Any]:
        self.ensure_admin(admin_id)
        from app.satellite.models import SatelliteReport

        report = SatelliteReport.query.get(report_id)
        if not report:
            raise ServiceError(ErrorCode.NOT_FOUND, "Сообщение не найдено", status_code=404)
        if status not in ("new", "work", "done"):
            raise ServiceError(ErrorCode.VALIDATION_ERROR, "Некорректный статус")
        report.status = status
        report.updated_at = utc_now()
        self._repo.commit()
        return {"id": report.id, "status": report.status}

    def broadcast(self, admin_id: int, audience: str, message: str, n_type: str) -> Dict[str, Any]:
        admin = self.ensure_admin(admin_id)
        text = (message or "").strip()
        if not text:
            raise ServiceError(ErrorCode.VALIDATION_ERROR, "Введите текст уведомления")
        try:
            notification_type = NotificationType(n_type or "in_app")
        except ValueError:
            notification_type = NotificationType.IN_APP

        query = User.query.filter(User.is_blocked.is_(False))
        if audience in ("client", "expert", "admin"):
            query = query.filter(User.role == audience)
        elif audience not in ("all", None, ""):
            raise ServiceError(ErrorCode.VALIDATION_ERROR, "Некорректная аудитория")

        users = query.all()
        created = 0
        for user in users:
            self._repo.add(
                Notification(
                    to_user_id=user.id,
                    from_user_id=admin.id,
                    message=text,
                    notification_type=notification_type,
                )
            )
            created += 1
        self._repo.commit()
        return {"sent": created, "audience": audience or "all"}

    def list_notifications(self, admin_id: int, page, per_page) -> Dict[str, Any]:
        self.ensure_admin(admin_id)
        items, total = self._repo.list_notifications(page, per_page)
        return self._page_payload(items, total, page, per_page, lambda x: x.to_dict())

    def get_system(self, admin_id: int) -> Dict[str, Any]:
        self.ensure_admin(admin_id)
        from app.health.service import HealthService

        health = HealthService()
        db_ok = False
        tables = 0
        try:
            db_ok = health.check_db_connection()
            tables = health.get_tables_count()
        except Exception:
            db_ok = False
        return {
            "database": "ok" if db_ok else "error",
            "tables_count": tables,
            "rate_limits": self._repo.rate_limit_stats(),
            "users_blocked": self._repo.count_users(is_blocked=True),
            "pending_applications": self._repo.pending_applications_count(),
            "pending_withdrawals": self._repo.pending_withdrawals_count(),
            "open_complaints": self._repo.pending_complaints_count(),
        }
