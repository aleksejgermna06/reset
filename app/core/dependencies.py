from app.satellite.endpoints import satellite_ns


def register_api_namespaces(api):
    from app.admin.endpoints import admin_ns
    from app.auth.endpoints import auth_ns
    from app.chats.dto import chat_ns
    from app.diagnoses.endpoints import diagnoses_ns
    from app.expert.endpoints import response_ns
    from app.expert_moderation.endpoints import moderation_ns
    from app.finance import admin_finance_ns, expert_finance_ns, payment_ns
    from app.health.endpoints import health_ns
    from app.profiles.endpoints import profiles_ns
    from app.qr.endpoints import qr_ns
    from app.recommendations import recommendations_ns
    from app.referral_systems.endpoints import referral_ns
    from app.requests.endpoints import requests_ns
    from app.seasonal.endpoints import home_ns, seasonal_ns
    from app.sockets.endpoints import notifications_ns
    from app.sync import sync_ns
    from app.telegram.endpoints import complaints_ns, telegram_ns
    from app.translation.endpoints import translation_ns
    from app.uploads.endpoints import uploads_ns

    api.add_namespace(health_ns, path="/health")
    api.add_namespace(auth_ns, path="/auth")
    api.add_namespace(requests_ns, path="/user/requests")
    api.add_namespace(uploads_ns, path="/uploads")
    api.add_namespace(response_ns, path="/experts/requests")
    api.add_namespace(profiles_ns, path="/profiles")
    api.add_namespace(diagnoses_ns, path="/diagnoses")
    api.add_namespace(moderation_ns, path="/moderations")
    api.add_namespace(notifications_ns, path="/notifications")

    api.add_namespace(chat_ns, path="/chats")
    api.add_namespace(payment_ns, path="/finance/payments")
    api.add_namespace(expert_finance_ns, path="/finance/experts")
    api.add_namespace(admin_finance_ns, path="/finance/admins")
    api.add_namespace(referral_ns, path="/referral")
    api.add_namespace(telegram_ns, path="/telegram")
    api.add_namespace(qr_ns, path="/qr")
    api.add_namespace(complaints_ns, path="/complaints")
    api.add_namespace(translation_ns, path="/translation")
    api.add_namespace(sync_ns, path="/sync")
    api.add_namespace(recommendations_ns, path="/recommendations")
    api.add_namespace(seasonal_ns, path="/seasonal")
    api.add_namespace(home_ns, path="/home")

    api.add_namespace(satellite_ns, path='/satellite')
    api.add_namespace(admin_ns, path="/admin")