from typing import Optional, Tuple
from sqlalchemy import desc
from app import db
from app.models import ExpertApplication, User
from app.auth.enums.user_role_enum import UserRole
from app.requests.enums.statuses import ResponseStatus


class ExpertModerationRepository:

    def get_user_by_id(self, user_id: int) -> Optional[User]:
        return User.query.get(user_id)

    def get_pending_application(self, expert_id: int) -> Optional[ExpertApplication]:
        return ExpertApplication.query.filter_by(
            expert_id=expert_id,
            status=ResponseStatus.PENDING
        ).first()

    def get_latest_application(self, expert_id: int) -> Optional[ExpertApplication]:
        return ExpertApplication.query.filter_by(expert_id=expert_id) \
            .order_by(desc(ExpertApplication.created_at), desc(ExpertApplication.id)) \
            .first()

    def create_application(self, expert_id: int, note: str) -> ExpertApplication:
        application = ExpertApplication(expert_id=expert_id, note=note)
        db.session.add(application)
        db.session.commit()
        return application

    def get_application_by_id(self, application_id: int) -> Optional[ExpertApplication]:
        return ExpertApplication.query.get(application_id)

    def get_applications(self, status: Optional[str], page: int, per_page: int) -> Tuple[list, int]:
        query = ExpertApplication.query
        if status:
            query = query.filter_by(status=status)

        total = query.count()
        items = query.order_by(desc(ExpertApplication.created_at)) \
            .offset((page - 1) * per_page) \
            .limit(per_page) \
            .all()

        return items, total

    def approve_application(self, application: ExpertApplication, admin_id: int) -> ExpertApplication:
        application.status = ResponseStatus.ACCEPTED
        application.admin_id = admin_id

        user = User.query.get(application.expert_id)
        user.role = UserRole.EXPERT
        user.is_verified = True

        db.session.commit()
        return application

    def decline_application(self, application: ExpertApplication, admin_id: int, reason: str) -> ExpertApplication:
        application.status = ResponseStatus.DECLINED
        application.admin_id = admin_id
        application.rejection_comment = reason

        db.session.commit()
        return application