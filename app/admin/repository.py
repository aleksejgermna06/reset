from datetime import timedelta
from typing import Any, Dict, List, Optional, Tuple

from sqlalchemy import asc, desc, false, func, or_

from app import db
from app.auth.enums.user_role_enum import UserRole
from app.expert_moderation.enums.enums import ResponseStatus
from app.models.complaint import Complaint
from app.models.diagnosis import Diagnosis
from app.models.directory_diseases import DirectoryDisease
from app.models.expert_applications import ExpertApplication
from app.models.expert_rating import ExpertRating
from app.models.financial_transactions import FinancialTransaction
from app.models.ml_training_example import MlTrainingExample
from app.models.notification import Notification
from app.models.partner_plant import PartnerPlant
from app.models.rate_limit_logs import RateLimitLog
from app.models.referral_profile import ReferralProfile
from app.models.request import Request
from app.models.user import User
from app.models.withdrawal_requests import WithdrawalRequest
from app.requests.enums.statuses import PaymentStatus, RequestStatus
from app.utils.time import utc_now


def _enum_val(value: Any) -> Any:
    return value.value if hasattr(value, "value") else value


def _coerce_enum(enum_cls, value):
    try:
        return enum_cls(value), True
    except ValueError:
        return None, False


def _apply_sort(query, model, sort, order, allowed, default):
    column = allowed.get(sort) if sort else None
    if column is None:
        column, direction = default
    else:
        direction = "asc" if str(order).lower() == "asc" else "desc"
    ordering = asc(column) if direction == "asc" else desc(column)
    return query.order_by(ordering, desc(model.id))


class AdminRepository:
    def paginate(self, query, page: int, per_page: int) -> Tuple[list, int]:
        page = max(page, 1)
        per_page = min(max(per_page, 1), 100)
        total = query.count()
        items = query.offset((page - 1) * per_page).limit(per_page).all()
        return items, total

    def get_user(self, user_id: int) -> Optional[User]:
        return db.session.get(User, user_id)

    def count_users(self, **filters) -> int:
        query = User.query
        if "role" in filters and filters["role"] is not None:
            query = query.filter(User.role == filters["role"])
        if filters.get("is_blocked") is not None:
            query = query.filter(User.is_blocked == filters["is_blocked"])
        if filters.get("is_verified") is not None:
            query = query.filter(User.is_verified == filters["is_verified"])
        return query.count()

    def count_since(self, model, field, since) -> int:
        return db.session.query(func.count(model.id)).filter(field >= since).scalar() or 0

    def group_counts(self, model, column) -> Dict[str, int]:
        rows = db.session.query(column, func.count(model.id)).group_by(column).all()
        return {_enum_val(key) or "unknown": int(count) for key, count in rows}

    def daily_series(self, model, field, days: int = 14) -> List[Dict[str, Any]]:
        start = utc_now() - timedelta(days=days - 1)
        rows = (
            db.session.query(func.date(field), func.count(model.id))
            .filter(field >= start.date())
            .group_by(func.date(field))
            .order_by(func.date(field))
            .all()
        )
        mapped = {str(day): int(count) for day, count in rows}
        series = []
        for i in range(days):
            day = (start + timedelta(days=i)).date().isoformat()
            series.append({"date": day, "count": mapped.get(day, 0)})
        return series

    def list_users(
        self,
        q: Optional[str],
        role: Optional[str],
        is_blocked: Optional[bool],
        is_verified: Optional[bool],
        page: int,
        per_page: int,
        sort: Optional[str] = None,
        order: Optional[str] = None,
    ) -> Tuple[List[User], int]:
        query = User.query
        if q and q.strip():
            like = f"%{q.strip()}%"
            query = query.filter(
                or_(
                    User.email.ilike(like),
                    User.username.ilike(like),
                    User.full_name.ilike(like),
                    User.phone.ilike(like),
                )
            )
        if role:
            role_value, ok = _coerce_enum(UserRole, role)
            query = query.filter(User.role == role_value) if ok else query.filter(false())
        if is_blocked is not None:
            query = query.filter(User.is_blocked == is_blocked)
        if is_verified is not None:
            query = query.filter(User.is_verified == is_verified)
        query = _apply_sort(
            query,
            User,
            sort,
            order,
            {
                "id": User.id,
                "username": User.username,
                "email": User.email,
                "role": User.role,
                "created_at": User.created_at,
                "is_blocked": User.is_blocked,
                "is_verified": User.is_verified,
            },
            (User.created_at, "desc"),
        )
        return self.paginate(query, page, per_page)

    def list_requests(
        self,
        q: Optional[str],
        status: Optional[str],
        payment_status: Optional[str],
        page: int,
        per_page: int,
        sort: Optional[str] = None,
        order: Optional[str] = None,
    ) -> Tuple[List[Request], int]:
        query = Request.query.outerjoin(User, User.id == Request.client_id)
        if status:
            value, ok = _coerce_enum(RequestStatus, status)
            query = query.filter(Request.status == value) if ok else query.filter(false())
        if payment_status:
            value, ok = _coerce_enum(PaymentStatus, payment_status)
            query = query.filter(Request.payment_status == value) if ok else query.filter(false())
        if q and q.strip():
            like = f"%{q.strip()}%"
            query = query.filter(
                or_(
                    Request.description.ilike(like),
                    User.email.ilike(like),
                    User.username.ilike(like),
                )
            )
        query = _apply_sort(
            query,
            Request,
            sort,
            order,
            {
                "id": Request.id,
                "client": User.username,
                "status": Request.status,
                "payment_status": Request.payment_status,
                "created_at": Request.created_at,
            },
            (Request.created_at, "desc"),
        )
        return self.paginate(query, page, per_page)

    def get_request(self, request_id: int) -> Optional[Request]:
        return db.session.get(Request, request_id)

    def list_diagnoses(
        self,
        q: Optional[str],
        page: int,
        per_page: int,
        sort: Optional[str] = None,
        order: Optional[str] = None,
    ):
        query = Diagnosis.query.outerjoin(User, User.id == Diagnosis.expert_id)
        if q and q.strip():
            like = f"%{q.strip()}%"
            query = query.filter(
                or_(
                    Diagnosis.diagnosis_text.ilike(like),
                    Diagnosis.plant_name.ilike(like),
                    User.username.ilike(like),
                )
            )
        query = _apply_sort(
            query,
            Diagnosis,
            sort,
            order,
            {
                "id": Diagnosis.id,
                "request_id": Diagnosis.request_id,
                "expert": User.username,
                "plant_name": Diagnosis.plant_name,
                "created_at": Diagnosis.created_at,
            },
            (Diagnosis.created_at, "desc"),
        )
        return self.paginate(query, page, per_page)

    def list_applications(
        self,
        status: Optional[str],
        page: int,
        per_page: int,
        q: Optional[str] = None,
        sort: Optional[str] = None,
        order: Optional[str] = None,
    ):
        query = ExpertApplication.query.outerjoin(User, User.id == ExpertApplication.expert_id)
        if status:
            value, ok = _coerce_enum(ResponseStatus, status)
            if not ok:
                query = query.filter(false())
            elif value in (ResponseStatus.APPROVED, ResponseStatus.ACCEPTED):
                query = query.filter(
                    ExpertApplication.status.in_([ResponseStatus.APPROVED, ResponseStatus.ACCEPTED])
                )
            else:
                query = query.filter(ExpertApplication.status == value)
        if q and q.strip():
            like = f"%{q.strip()}%"
            query = query.filter(or_(User.username.ilike(like), User.email.ilike(like)))
        query = _apply_sort(
            query,
            ExpertApplication,
            sort,
            order,
            {
                "id": ExpertApplication.id,
                "expert": User.username,
                "status": ExpertApplication.status,
                "created_at": ExpertApplication.created_at,
            },
            (ExpertApplication.created_at, "desc"),
        )
        return self.paginate(query, page, per_page)

    def list_complaints(
        self,
        status: Optional[str],
        page: int,
        per_page: int,
        q: Optional[str] = None,
        sort: Optional[str] = None,
        order: Optional[str] = None,
    ):
        query = Complaint.query.outerjoin(User, User.id == Complaint.user_id)
        if status:
            query = query.filter(Complaint.status == status)
        if q and q.strip():
            like = f"%{q.strip()}%"
            query = query.filter(
                or_(
                    Complaint.text.ilike(like),
                    Complaint.transcription.ilike(like),
                    Complaint.complaint_type.ilike(like),
                    User.username.ilike(like),
                    User.email.ilike(like),
                )
            )
        query = _apply_sort(
            query,
            Complaint,
            sort,
            order,
            {
                "id": Complaint.id,
                "user": User.username,
                "complaint_type": Complaint.complaint_type,
                "status": Complaint.status,
                "created_at": Complaint.created_at,
            },
            (Complaint.created_at, "desc"),
        )
        return self.paginate(query, page, per_page)

    def get_complaint(self, complaint_id: int) -> Optional[Complaint]:
        return db.session.get(Complaint, complaint_id)

    def list_diseases(
        self,
        q: Optional[str],
        page: int,
        per_page: int,
        sort: Optional[str] = None,
        order: Optional[str] = None,
    ):
        query = DirectoryDisease.query
        if q and q.strip():
            like = f"%{q.strip()}%"
            query = query.filter(
                or_(
                    DirectoryDisease.name.ilike(like),
                    DirectoryDisease.symptoms.ilike(like),
                )
            )
        query = _apply_sort(
            query,
            DirectoryDisease,
            sort,
            order,
            {"id": DirectoryDisease.id, "name": DirectoryDisease.name},
            (DirectoryDisease.name, "asc"),
        )
        return self.paginate(query, page, per_page)

    def get_disease(self, disease_id: int) -> Optional[DirectoryDisease]:
        return db.session.get(DirectoryDisease, disease_id)

    def list_partners(
        self,
        q: Optional[str],
        page: int,
        per_page: int,
        is_active: Optional[bool] = None,
        sort: Optional[str] = None,
        order: Optional[str] = None,
    ):
        query = PartnerPlant.query
        if q and q.strip():
            like = f"%{q.strip()}%"
            query = query.filter(
                or_(
                    PartnerPlant.display_name.ilike(like),
                    PartnerPlant.species.ilike(like),
                    PartnerPlant.slug.ilike(like),
                    PartnerPlant.partner_name.ilike(like),
                )
            )
        if is_active is not None:
            query = query.filter(PartnerPlant.is_active == is_active)
        query = _apply_sort(
            query,
            PartnerPlant,
            sort,
            order,
            {
                "id": PartnerPlant.id,
                "display_name": PartnerPlant.display_name,
                "partner_name": PartnerPlant.partner_name,
                "is_active": PartnerPlant.is_active,
                "popularity_score": PartnerPlant.popularity_score,
                "created_at": PartnerPlant.created_at,
            },
            (PartnerPlant.created_at, "desc"),
        )
        return self.paginate(query, page, per_page)

    def get_partner(self, partner_id: int) -> Optional[PartnerPlant]:
        return db.session.get(PartnerPlant, partner_id)

    def get_partner_by_slug(self, slug: str) -> Optional[PartnerPlant]:
        return PartnerPlant.query.filter_by(slug=slug).first()

    def list_referrals(
        self,
        page: int,
        per_page: int,
        q: Optional[str] = None,
        sort: Optional[str] = None,
        order: Optional[str] = None,
    ):
        query = ReferralProfile.query.outerjoin(User, User.id == ReferralProfile.user_id)
        if q and q.strip():
            like = f"%{q.strip()}%"
            query = query.filter(
                or_(
                    ReferralProfile.referral_code.ilike(like),
                    User.username.ilike(like),
                    User.email.ilike(like),
                )
            )
        query = _apply_sort(
            query,
            ReferralProfile,
            sort,
            order,
            {
                "user": User.username,
                "referral_code": ReferralProfile.referral_code,
                "total_clicks": ReferralProfile.total_clicks,
                "total_conversions": ReferralProfile.total_conversions,
                "total_earned": ReferralProfile.total_earned,
                "bonus_balance": ReferralProfile.bonus_balance,
            },
            (ReferralProfile.total_earned, "desc"),
        )
        return self.paginate(query, page, per_page)

    def list_ml_examples(
        self,
        corrected: Optional[bool],
        page: int,
        per_page: int,
        q: Optional[str] = None,
        trained: Optional[bool] = None,
        sort: Optional[str] = None,
        order: Optional[str] = None,
    ):
        query = MlTrainingExample.query
        if corrected is not None:
            query = query.filter(MlTrainingExample.was_corrected == corrected)
        if trained is not None:
            if trained:
                query = query.filter(MlTrainingExample.trained_at.isnot(None))
            else:
                query = query.filter(MlTrainingExample.trained_at.is_(None))
        if q and q.strip():
            like = f"%{q.strip()}%"
            query = query.filter(
                or_(
                    MlTrainingExample.ai_top_prediction.ilike(like),
                    MlTrainingExample.expert_label.ilike(like),
                )
            )
        query = _apply_sort(
            query,
            MlTrainingExample,
            sort,
            order,
            {
                "id": MlTrainingExample.id,
                "request_id": MlTrainingExample.request_id,
                "ai_top_prediction": MlTrainingExample.ai_top_prediction,
                "expert_label": MlTrainingExample.expert_label,
                "was_corrected": MlTrainingExample.was_corrected,
                "created_at": MlTrainingExample.created_at,
                "trained_at": MlTrainingExample.trained_at,
            },
            (MlTrainingExample.created_at, "desc"),
        )
        return self.paginate(query, page, per_page)

    def ml_stats(self) -> Dict[str, Any]:
        total = MlTrainingExample.query.count()
        corrected = MlTrainingExample.query.filter(MlTrainingExample.was_corrected.is_(True)).count()
        pending = MlTrainingExample.query.filter(MlTrainingExample.trained_at.is_(None)).count()
        last_trained = db.session.query(func.max(MlTrainingExample.trained_at)).scalar()
        confusion_count = func.count(MlTrainingExample.id)
        confusions = (
            db.session.query(
                MlTrainingExample.ai_top_prediction,
                MlTrainingExample.expert_label,
                confusion_count,
            )
            .filter(MlTrainingExample.was_corrected.is_(True))
            .group_by(MlTrainingExample.ai_top_prediction, MlTrainingExample.expert_label)
            .order_by(desc(confusion_count))
            .limit(8)
            .all()
        )
        return {
            "total": total,
            "corrected": corrected,
            "pending": pending,
            "last_trained_at": last_trained.isoformat() if last_trained else None,
            "top_confusions": [
                {"ai": ai or "—", "expert": expert, "count": int(cnt)}
                for ai, expert, cnt in confusions
            ],
        }

    def list_ratings(
        self,
        page: int,
        per_page: int,
        q: Optional[str] = None,
        rating: Optional[int] = None,
        sort: Optional[str] = None,
        order: Optional[str] = None,
    ):
        query = ExpertRating.query.outerjoin(User, User.id == ExpertRating.expert_id)
        if rating:
            query = query.filter(ExpertRating.rating == rating)
        if q and q.strip():
            like = f"%{q.strip()}%"
            query = query.filter(
                or_(ExpertRating.comment.ilike(like), User.username.ilike(like))
            )
        query = _apply_sort(
            query,
            ExpertRating,
            sort,
            order,
            {
                "id": ExpertRating.id,
                "expert": User.username,
                "rating": ExpertRating.rating,
                "created_at": ExpertRating.created_at,
            },
            (ExpertRating.created_at, "desc"),
        )
        return self.paginate(query, page, per_page)

    def list_withdrawals(
        self,
        status: Optional[str],
        page: int,
        per_page: int,
        sort: Optional[str] = None,
        order: Optional[str] = None,
    ):
        query = WithdrawalRequest.query
        if status:
            query = query.filter(WithdrawalRequest.status == status)
        query = _apply_sort(
            query,
            WithdrawalRequest,
            sort,
            order,
            {
                "id": WithdrawalRequest.id,
                "amount": WithdrawalRequest.amount,
                "status": WithdrawalRequest.status,
                "created_at": WithdrawalRequest.created_at,
            },
            (WithdrawalRequest.created_at, "desc"),
        )
        return self.paginate(query, page, per_page)

    def list_transactions(
        self,
        status: Optional[str],
        page: int,
        per_page: int,
        sort: Optional[str] = None,
        order: Optional[str] = None,
    ):
        query = FinancialTransaction.query
        if status:
            query = query.filter(FinancialTransaction.status == status)
        query = _apply_sort(
            query,
            FinancialTransaction,
            sort,
            order,
            {
                "id": FinancialTransaction.id,
                "amount": FinancialTransaction.amount,
                "admin_fee": FinancialTransaction.admin_fee,
                "status": FinancialTransaction.status,
                "created_at": FinancialTransaction.created_at,
            },
            (FinancialTransaction.created_at, "desc"),
        )
        return self.paginate(query, page, per_page)

    def recent_users(self, limit: int = 8) -> List[User]:
        return User.query.order_by(User.created_at.desc()).limit(limit).all()

    def recent_requests(self, limit: int = 8) -> List[Request]:
        return Request.query.order_by(Request.created_at.desc()).limit(limit).all()

    def pending_applications(self, limit: int = 8) -> List[ExpertApplication]:
        return (
            ExpertApplication.query.filter_by(status=ResponseStatus.PENDING)
            .order_by(ExpertApplication.created_at.desc())
            .limit(limit)
            .all()
        )

    def pending_complaints_count(self) -> int:
        return Complaint.query.filter(Complaint.status.in_(["pending", "in_progress"])).count()

    def pending_withdrawals_count(self) -> int:
        return WithdrawalRequest.query.filter_by(status="pending").count()

    def pending_applications_count(self) -> int:
        return ExpertApplication.query.filter_by(status=ResponseStatus.PENDING).count()

    def avg_rating(self) -> float:
        value = db.session.query(func.avg(ExpertRating.rating)).scalar()
        return round(float(value), 2) if value else 0.0

    def user_related_counts(self, user_id: int) -> Dict[str, int]:
        return {
            "requests": Request.query.filter_by(client_id=user_id).count(),
            "diagnoses": Diagnosis.query.filter_by(expert_id=user_id).count(),
            "complaints": Complaint.query.filter_by(user_id=user_id).count(),
            "ratings": ExpertRating.query.filter_by(expert_id=user_id).count(),
        }

    def list_notifications(self, page: int, per_page: int):
        query = Notification.query.order_by(Notification.created_at.desc())
        return self.paginate(query, page, per_page)

    def rate_limit_stats(self) -> Dict[str, int]:
        week_ago = utc_now() - timedelta(days=7)
        total = RateLimitLog.query.filter(RateLimitLog.timestamp >= week_ago).count()
        blocked = RateLimitLog.query.filter(
            RateLimitLog.timestamp >= week_ago, RateLimitLog.blocked.is_(True)
        ).count()
        return {"week_total": total, "week_blocked": blocked}

    def request_status_open_count(self) -> int:
        closed = [RequestStatus.CLOSED, RequestStatus.COMPLETED]
        return Request.query.filter(~Request.status.in_(closed)).count()

    def count_admins(self) -> int:
        return User.query.filter(User.role == UserRole.ADMIN).count()

    def commit(self) -> None:
        db.session.commit()

    def add(self, obj) -> None:
        db.session.add(obj)

    def delete(self, obj) -> None:
        db.session.delete(obj)
