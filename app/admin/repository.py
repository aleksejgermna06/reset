from datetime import timedelta
from typing import Any, Dict, List, Optional, Tuple

from sqlalchemy import func, or_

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
from app.requests.enums.statuses import RequestStatus
from app.utils.time import utc_now


def _enum_val(value: Any) -> Any:
    return value.value if hasattr(value, "value") else value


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
    ) -> Tuple[List[User], int]:
        query = User.query.order_by(User.created_at.desc())
        if q:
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
            query = query.filter(User.role == role)
        if is_blocked is not None:
            query = query.filter(User.is_blocked == is_blocked)
        if is_verified is not None:
            query = query.filter(User.is_verified == is_verified)
        return self.paginate(query, page, per_page)

    def list_requests(
        self,
        q: Optional[str],
        status: Optional[str],
        payment_status: Optional[str],
        page: int,
        per_page: int,
    ) -> Tuple[List[Request], int]:
        query = Request.query.order_by(Request.created_at.desc())
        if status:
            query = query.filter(Request.status == status)
        if payment_status:
            query = query.filter(Request.payment_status == payment_status)
        if q:
            like = f"%{q.strip()}%"
            query = query.outerjoin(User, User.id == Request.client_id).filter(
                or_(
                    Request.description.ilike(like),
                    User.email.ilike(like),
                    User.username.ilike(like),
                )
            )
        return self.paginate(query, page, per_page)

    def get_request(self, request_id: int) -> Optional[Request]:
        return db.session.get(Request, request_id)

    def list_diagnoses(self, q: Optional[str], page: int, per_page: int):
        query = Diagnosis.query.order_by(Diagnosis.created_at.desc())
        if q:
            like = f"%{q.strip()}%"
            query = query.filter(
                or_(
                    Diagnosis.diagnosis_text.ilike(like),
                    Diagnosis.plant_name.ilike(like),
                )
            )
        return self.paginate(query, page, per_page)

    def list_applications(self, status: Optional[str], page: int, per_page: int):
        query = ExpertApplication.query.order_by(ExpertApplication.created_at.desc())
        if status:
            query = query.filter(ExpertApplication.status == status)
        return self.paginate(query, page, per_page)

    def list_complaints(self, status: Optional[str], page: int, per_page: int):
        query = Complaint.query.order_by(Complaint.created_at.desc())
        if status:
            query = query.filter(Complaint.status == status)
        return self.paginate(query, page, per_page)

    def get_complaint(self, complaint_id: int) -> Optional[Complaint]:
        return db.session.get(Complaint, complaint_id)

    def list_diseases(self, q: Optional[str], page: int, per_page: int):
        query = DirectoryDisease.query.order_by(DirectoryDisease.name.asc())
        if q:
            like = f"%{q.strip()}%"
            query = query.filter(
                or_(
                    DirectoryDisease.name.ilike(like),
                    DirectoryDisease.symptoms.ilike(like),
                )
            )
        return self.paginate(query, page, per_page)

    def get_disease(self, disease_id: int) -> Optional[DirectoryDisease]:
        return db.session.get(DirectoryDisease, disease_id)

    def list_partners(self, q: Optional[str], page: int, per_page: int):
        query = PartnerPlant.query.order_by(PartnerPlant.created_at.desc())
        if q:
            like = f"%{q.strip()}%"
            query = query.filter(
                or_(
                    PartnerPlant.display_name.ilike(like),
                    PartnerPlant.species.ilike(like),
                    PartnerPlant.slug.ilike(like),
                )
            )
        return self.paginate(query, page, per_page)

    def get_partner(self, partner_id: int) -> Optional[PartnerPlant]:
        return db.session.get(PartnerPlant, partner_id)

    def get_partner_by_slug(self, slug: str) -> Optional[PartnerPlant]:
        return PartnerPlant.query.filter_by(slug=slug).first()

    def list_referrals(self, page: int, per_page: int):
        query = ReferralProfile.query.order_by(ReferralProfile.total_earned.desc())
        return self.paginate(query, page, per_page)

    def list_ml_examples(self, corrected: Optional[bool], page: int, per_page: int):
        query = MlTrainingExample.query.order_by(MlTrainingExample.created_at.desc())
        if corrected is not None:
            query = query.filter(MlTrainingExample.was_corrected == corrected)
        return self.paginate(query, page, per_page)

    def list_ratings(self, page: int, per_page: int):
        query = ExpertRating.query.order_by(ExpertRating.created_at.desc())
        return self.paginate(query, page, per_page)

    def list_withdrawals(self, status: Optional[str], page: int, per_page: int):
        query = WithdrawalRequest.query.order_by(WithdrawalRequest.created_at.desc())
        if status:
            query = query.filter(WithdrawalRequest.status == status)
        return self.paginate(query, page, per_page)

    def list_transactions(self, status: Optional[str], page: int, per_page: int):
        query = FinancialTransaction.query.order_by(FinancialTransaction.created_at.desc())
        if status:
            query = query.filter(FinancialTransaction.status == status)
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
