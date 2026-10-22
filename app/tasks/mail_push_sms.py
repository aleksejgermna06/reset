import threading
from flask import render_template
from flask_mail import Message
from app.run import mail


class EmailService:

    @staticmethod
    def _send_async_email(app, msg):
        with app.app_context():
            mail.send(msg)

    @classmethod
    def send_email(cls, subject, recipients, body=None, html=None, sender=None):
        from flask import current_app

        msg = Message(
            subject=subject,
            recipients=recipients if isinstance(recipients, list) else [recipients],
            body=body,
            html=html,
            sender=sender or current_app.config.get('MAIL_DEFAULT_SENDER')
        )

        app = current_app._get_current_object()

        thr = threading.Thread(
            target=cls._send_async_email,
            args=(app, msg)
        )
        thr.start()

        return True

    @classmethod
    def send_welcome_email(cls, user_email, username):
        html = render_template('email/welcome.html', username=username)
        return cls.send_email(
            subject='Добро пожаловать в Detective for Plants!',
            recipients=user_email,
            html=html
        )

    @classmethod
    def send_diagnosis_email(cls, user_email, diagnosis_text, request_id, expert_name=None):
        html = render_template(
            'email/diagnosis.html',
            diagnosis_text=diagnosis_text,
            request_id=request_id,
            expert_name=expert_name
        )
        return cls.send_email(
            subject='Поставлен диагноз для вашего растения',
            recipients=user_email,
            html=html
        )

    @classmethod
    def send_response_email(cls, user_email, request_id, expert_name, price):
        html = render_template(
            'email/expert_response.html',
            request_id=request_id,
            expert_name=expert_name,
            price=price
        )
        return cls.send_email(
            subject='Эксперт откликнулся на вашу заявку',
            recipients=user_email,
            html=html
        )

    @classmethod
    def send_tracker_reminder(cls, user_email, plant_name, days_left):
        html = render_template(
            'email/tracker_reminder.html',
            plant_name=plant_name,
            days_left=days_left
        )
        return cls.send_email(
            subject='Напоминание: время загрузить фото вашего растения',
            recipients=user_email,
            html=html
        )

    @classmethod
    def send_expert_approved_email(cls, user_email, username):
        html = render_template('email/expert_approved.html', username=username)
        return cls.send_email(
            subject='Поздравляем! Вы стали экспертом Detective for Plants',
            recipients=user_email,
            html=html
        )

    @classmethod
    def send_expert_declined_email(cls, user_email, username, reason):
        html = render_template('email/expert_declined.html', username=username, reason=reason)
        return cls.send_email(
            subject='Результат рассмотрения вашей заявки на эксперта',
            recipients=user_email,
            html=html
        )

    @classmethod
    def send_expert_request_email(cls, user_email, username, form_url):
        html = render_template(
            'email/moderations.html',
            username=username,
            form_url=form_url
        )
        return cls.send_email(
            subject='Завершите заявку на эксперта',
            recipients=user_email,
            html=html
        )

    @classmethod
    def send_verification_code(cls, user_email: str, code: str):
        html = render_template(
            'email/verification.html',
            code=code
        )
        return cls.send_email(
            subject='Код верификации',
            recipients=user_email,
            html=html
        )