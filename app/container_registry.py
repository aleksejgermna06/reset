from flask_sqlalchemy import SQLAlchemy
from injector import singleton


def registry(binder):
    from sqlalchemy.orm import Session

    from app import db
    from app.auth.service import UserService
    from app.auth.user_repository import UserRepository
    from app.diagnoses.repository import DiagnosisRepository
    from app.diagnoses.service import DiagnosisService
    from app.expert.service import ExpertService
    from app.expert_moderation.repository import ExpertModerationRepository
    from app.expert_moderation.service import ExpertModerationService
    from app.finance.balance_admins import AdminFinanceService
    from app.finance.balance_admins.repository_balance import BalanceRepository
    from app.finance.payment_users import TransactionRepository
    from app.finance.payment_users.service_payment import PaymentService
    from app.finance.withdrawal_experts import ExpertFinanceService
    from app.finance.withdrawal_experts.repository_withdrawal import (
        WithdrawalRepository,
    )
    from app.health.service import HealthService
    from app.recommendations.repository import RecommendationRepository
    from app.recommendations.service import RecommendationService
    from app.referral_systems.repository import ReferralRepository
    from app.referral_systems.service import ReferralService
    from app.requests.repository import RequestRepository
    from app.requests.service import PhotoService, RequestService
    from app.sync.repository import CrdtSyncRepository
    from app.sync.service import CrdtSyncService
    from app.tasks.mail_push_sms import EmailService
    from app.uploads.service import UploadService

    binder.bind(SQLAlchemy, to=db, scope=singleton)
    binder.bind(Session, to=db.session, scope=singleton)
    binder.bind(UploadService, to=UploadService, scope=singleton)

    binder.bind(db.session.__class__, to=db.session, scope=singleton)

    binder.bind(UserRepository, to=UserRepository, scope=singleton)
    binder.bind(RequestRepository, to=RequestRepository, scope=singleton)
    binder.bind(DiagnosisRepository, to=DiagnosisRepository, scope=singleton)
    binder.bind(
        ExpertModerationRepository, to=ExpertModerationRepository, scope=singleton
    )
    binder.bind(BalanceRepository, to=BalanceRepository, scope=singleton)
    binder.bind(TransactionRepository, to=TransactionRepository, scope=singleton)
    binder.bind(WithdrawalRepository, to=WithdrawalRepository, scope=singleton)
    binder.bind(ReferralRepository, to=ReferralRepository, scope=singleton)
    binder.bind(CrdtSyncRepository, to=CrdtSyncRepository, scope=singleton)

    binder.bind(UserService, to=UserService, scope=singleton)
    binder.bind(RequestService, to=RequestService, scope=singleton)
    binder.bind(ExpertService, to=ExpertService, scope=singleton)
    binder.bind(HealthService, to=HealthService, scope=singleton)
    binder.bind(PhotoService, to=PhotoService, scope=singleton)
    binder.bind(DiagnosisService, to=DiagnosisService, scope=singleton)
    binder.bind(ExpertModerationService, to=ExpertModerationService, scope=singleton)
    binder.bind(EmailService, to=EmailService, scope=singleton)
    binder.bind(ExpertFinanceService, to=ExpertFinanceService, scope=singleton)
    binder.bind(AdminFinanceService, to=AdminFinanceService, scope=singleton)
    binder.bind(PaymentService, to=PaymentService, scope=singleton)
    binder.bind(ReferralService, to=ReferralService, scope=singleton)
    binder.bind(CrdtSyncService, to=CrdtSyncService, scope=singleton)
    binder.bind(RecommendationRepository, to=RecommendationRepository, scope=singleton)
    binder.bind(RecommendationService, to=RecommendationService, scope=singleton)
