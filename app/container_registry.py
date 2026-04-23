from injector import singleton, provider
from flask_sqlalchemy import SQLAlchemy




def registry(binder):
    from app.auth.user_repository import UserRepository
    from app.auth.service import UserService
    from app.expert.service import ExpertService
    from app.health.service import HealthService
    from app.requests.repository import RequestRepository
    from app.requests.service import PhotoService, RequestService
    from app.uploads.service import UploadService
    from app import db
    from sqlalchemy.orm import Session
    from app.diagnoses.repository import DiagnosisRepository
    from app.diagnoses.service import DiagnosisService
    from app.tasks.mail_push_sms import EmailService
    from app.expert_moderation.repository import ExpertModerationRepository
    from app.expert_moderation.service import ExpertModerationService

    binder.bind(SQLAlchemy, to=db, scope=singleton)
    binder.bind(Session, to=db.session, scope=singleton)
    binder.bind(UploadService, to=UploadService, scope=singleton)

    binder.bind(
        db.session.__class__,
        to=db.session,
        scope=singleton
    )

    binder.bind(UserRepository, to=UserRepository, scope=singleton)
    binder.bind(RequestRepository, to=RequestRepository, scope=singleton)
    binder.bind(DiagnosisRepository, to=DiagnosisRepository, scope=singleton)
    binder.bind(ExpertModerationRepository, to=ExpertModerationRepository, scope=singleton)

    binder.bind(UserService, to=UserService, scope=singleton)
    binder.bind(RequestService, to=RequestService, scope=singleton)
    binder.bind(ExpertService, to=ExpertService, scope=singleton)
    binder.bind(HealthService, to=HealthService, scope=singleton)
    binder.bind(PhotoService, to=PhotoService, scope=singleton)
    binder.bind(DiagnosisService, to=DiagnosisService, scope=singleton)
    binder.bind(ExpertModerationService, to=ExpertModerationService, scope=singleton)
    binder.bind(EmailService, to=EmailService, scope=singleton)