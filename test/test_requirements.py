"""Тесты, закрывающие требования из таблицы верификации (FR-*, BR-*, RL-1, PR-1).

Требуют PostgreSQL и Redis (см. test/conftest.py):
    TEST_DATABASE_URL=postgresql://user:pass@db:5432/test_db pytest test/test_requirements.py -v

Тесты, помеченные xfail/skip, описывают поведение, которое ещё не реализовано
в текущей версии (BR-02 «ограничение уникальности»); FR-8 «низкая уверенность» пропущен (skip).
"""
import io
import time
import uuid
from datetime import timedelta
from decimal import Decimal
from unittest.mock import MagicMock

import pytest
from sqlalchemy.exc import IntegrityError

from .conftest import PASSWORD, auth, login


# --------------------------------------------------------------------------- #
# Вспомогательные функции
# --------------------------------------------------------------------------- #
def _uid() -> str:
    return uuid.uuid4().hex[:10]


def make_user(role="client", verified=True):
    from app import db
    from app.auth.enums.user_role_enum import UserRole
    from app.models.user import User

    uid = _uid()
    user = User(
        email=f"{role}_{uid}@test.by",
        username=f"{role}_{uid}",
        role=UserRole(role),
        is_verified=verified,
    )
    user.set_password(PASSWORD)
    db.session.add(user)
    db.session.commit()
    return user


def make_request(client_id, status=None):
    from app import db
    from app.models.request import Request
    from app.requests.enums.statuses import RequestStatus

    req = Request(
        client_id=client_id,
        description="Пятна на листьях томата",
        care_conditions={},
        status=status or RequestStatus.NEW,
    )
    db.session.add(req)
    db.session.commit()
    return req


def make_diagnosis_with_tracker(request_id, expert_id, client_id, completed=True):
    from app import db
    from app.models import Diagnosis, RecoveryTracker
    from app.profiles.enums.tracker_status_enum import TrackerStatus

    diagnosis = Diagnosis(
        request_id=request_id, expert_id=expert_id,
        diagnosis_text="Фитофтороз", treatment_plan="Обработка фунгицидом",
    )
    db.session.add(diagnosis)
    db.session.flush()
    tracker = RecoveryTracker(
        diagnosis_id=diagnosis.id, client_id=client_id,
        status=TrackerStatus.COMPLETED if completed else TrackerStatus.PENDING,
    )
    db.session.add(tracker)
    db.session.commit()
    return diagnosis, tracker


# --------------------------------------------------------------------------- #
# FR-6, BR-01: загрузка файла недопустимого типа
# --------------------------------------------------------------------------- #
def test_upload_invalid_file_type(app, client):
    owner = make_user("client")
    req = make_request(owner.id)
    token = login(client, owner.email)

    resp = client.post(
        f"/api/v1/uploads/request/{req.id}/upload",
        data={"file": (io.BytesIO(b"MZ\x90\x00"), "malware.exe")},
        headers=auth(token),
        content_type="multipart/form-data",
    )

    assert resp.status_code == 400
    assert resp.get_json()["error"] == "INVALID_FILE_TYPE"


# --------------------------------------------------------------------------- #
# FR-8: изображение с низкой уверенностью (p_1 < 0,5) — не реализовано
# --------------------------------------------------------------------------- #
@pytest.mark.skip(reason="FR-8: порог уверенности (p_1 < 0,5) не реализован в текущей версии; "
                         "включить после добавления логики и API для проверки")
def test_low_confidence_image_has_no_primary_disease():
    """Ожидание: при p_1 < 0,5 выводится «Уверенность модели недостаточна…»,
    а primary_disease_id остаётся пустым."""


# --------------------------------------------------------------------------- #
# FR-18: повторный callback платежа не меняет баланс эксперта повторно
# --------------------------------------------------------------------------- #
def test_repeated_payment_callback_does_not_credit_twice(app):
    from app.expert.enums.transaction_enums import TransactionStatus
    from app.finance.payment_users.service_payment import PaymentService

    transaction = MagicMock()
    transaction.id = 1
    transaction.request_id = 10
    transaction.expert_id = 5
    transaction.user_id = 7
    transaction.amount = Decimal("1000.00")
    transaction.expert_amount = Decimal("700.00")
    transaction.status = TransactionStatus.PENDING

    repo = MagicMock()
    repo.get_by_id.return_value = transaction

    def complete(_tx_id, status, _paid_at):
        transaction.status = status
        return transaction

    repo.update_status.side_effect = complete

    service = PaymentService.__new__(PaymentService)  # без Redis-зависимостей конструктора
    service.transaction_repo = repo
    service.expert_service = MagicMock()

    with pytest.MonkeyPatch.context() as mp:
        mp.setattr("app.finance.payment_users.service_payment.TelegramService",
                   MagicMock(), raising=False)
        first = service.process_payment_callback(1, {"status": "success"})
        second = service.process_payment_callback(1, {"status": "success"})

    assert first["message"] == "Payment processed successfully"
    assert second["message"] == "Payment already processed"
    service.expert_service.credit_expert.assert_called_once_with(
        expert_id=5, amount=Decimal("700.00"), request_id=10)


# --------------------------------------------------------------------------- #
# BR-02: повторный отклик эксперта на одну заявку
# --------------------------------------------------------------------------- #
def test_repeated_expert_response_rejected(app, client):
    owner = make_user("client")
    expert = make_user("expert", verified=True)
    req = make_request(owner.id)
    token = login(client, expert.email)
    body = {"cover_letter": "Готов помочь", "price": 100}

    first = client.post(f"/api/v1/experts/requests/{req.id}/accept",
                        json=body, headers=auth(token))
    second = client.post(f"/api/v1/experts/requests/{req.id}/accept",
                         json=body, headers=auth(token))

    assert first.status_code == 201
    assert second.status_code == 400
    assert second.get_json()["error"] == "RESPONSE_ALREADY_SENT"


# --------------------------------------------------------------------------- #
# BR-02: одновременная вставка двух откликов — ограничение уникальности в БД
# --------------------------------------------------------------------------- #
@pytest.mark.xfail(reason="BR-02: ограничение uq_expert_responses_request_expert "
                          "не реализовано в текущей версии", strict=False)
def test_db_unique_constraint_on_expert_response(app):
    from app import db
    from app.models.expert_response import ExpertResponse

    owner = make_user("client")
    expert = make_user("expert")
    req = make_request(owner.id)

    def new_response():
        return ExpertResponse(request_id=req.id, expert_id=expert.id,
                              cover_letter="Отклик", price=Decimal("100.00"))

    db.session.add(new_response())
    db.session.commit()

    db.session.add(new_response())
    with pytest.raises(IntegrityError) as exc:
        db.session.commit()
    db.session.rollback()

    assert "uq_expert_responses_request_expert" in str(exc.value)
    assert ExpertResponse.query.filter_by(request_id=req.id, expert_id=expert.id).count() == 1


# --------------------------------------------------------------------------- #
# BR-06: повторная оценка эксперта по заявке
# --------------------------------------------------------------------------- #
def test_repeated_expert_rating_rejected(app, client):
    owner = make_user("client")
    expert = make_user("expert")
    req = make_request(owner.id)
    _, tracker = make_diagnosis_with_tracker(req.id, expert.id, owner.id, completed=True)
    token = login(client, owner.email)
    url = f"/api/v1/diagnoses/trackers/{tracker.id}/comments"

    first = client.post(url, json={"rating": 5, "comment": "Спасибо"}, headers=auth(token))
    second = client.post(url, json={"rating": 4, "comment": "Ещё раз"}, headers=auth(token))

    assert first.status_code == 200
    assert second.status_code == 400
    assert second.get_json()["error"] == "RATING_ALREADY_EXISTS"


# --------------------------------------------------------------------------- #
# BR-07: постановка диагноза создаёт трекер на сегодня + 14 дней
# --------------------------------------------------------------------------- #
def _diagnosis_service():
    from app.diagnoses.repository import DiagnosisRepository
    from app.diagnoses.service import DiagnosisService
    from app.requests.repository import RequestRepository

    return DiagnosisService(RequestRepository(), DiagnosisRepository())


def _diagnosis_input():
    from app.expert.dto import DiagnosisInput

    return DiagnosisInput(diagnosis_text="Фитофтороз", treatment_plan="Фунгицид")


def test_diagnosis_creates_tracker_in_14_days(app):
    from app.models import Diagnosis, RecoveryTracker
    from app.utils.time import utc_now

    owner = make_user("client")
    expert = make_user("expert")
    req = make_request(owner.id)

    diagnosis = _diagnosis_service().send_diagnosis(expert.id, req.id, _diagnosis_input())

    tracker = RecoveryTracker.query.filter_by(diagnosis_id=diagnosis.id).one()
    expected = utc_now() + timedelta(days=14)
    assert abs(tracker.scheduled_date - expected) < timedelta(minutes=1)
    assert Diagnosis.query.filter_by(request_id=req.id).count() == 1


# --------------------------------------------------------------------------- #
# RL-1: ошибка при сохранении диагноза откатывает транзакцию
# --------------------------------------------------------------------------- #
def test_diagnosis_failure_rolls_back_transaction(app, monkeypatch):
    from app import db
    from app.models import Diagnosis, RecoveryTracker

    owner = make_user("client")
    expert = make_user("expert")
    req = make_request(owner.id)
    req_id = req.id

    service = _diagnosis_service()
    monkeypatch.setattr(service, "_save_training_examples_for_diagnosis",
                        MagicMock(side_effect=RuntimeError("storage failure")))

    with pytest.raises(RuntimeError):
        service.send_diagnosis(expert.id, req_id, _diagnosis_input())
    db.session.rollback()  # то же делает Flask-SQLAlchemy при завершении запроса

    assert Diagnosis.query.filter_by(request_id=req_id).count() == 0
    assert RecoveryTracker.query.join(Diagnosis).filter(Diagnosis.request_id == req_id).count() == 0


# --------------------------------------------------------------------------- #
# PR-1: время ответа на запрос списка заявок не более 2 секунд
# --------------------------------------------------------------------------- #
def test_requests_list_response_time_under_2s(app, client):
    from app import db
    from app.models.request import Request

    owner = make_user("client")
    db.session.add_all(
        Request(client_id=owner.id, description=f"Заявка {i}", care_conditions={})
        for i in range(100)
    )
    db.session.commit()
    token = login(client, owner.email)

    start = time.perf_counter()
    resp = client.get("/api/v1/user/requests", headers=auth(token))
    elapsed = time.perf_counter() - start

    assert resp.status_code == 200
    assert elapsed <= 2.0, f"Ответ за {elapsed:.2f} с"
