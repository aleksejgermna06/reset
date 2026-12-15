"""Модульные тесты: не требуют базы данных и Redis."""
import os
import re

import pytest

PASSWORD_RE = r"^(?=.*[a-z])(?=.*[A-Z])(?=.*\d).{8,}$"  # правило из RegisterBody


@pytest.mark.parametrize("password, ok", [
    ("Test1234", True),
    ("testtest1", False),   # нет заглавной буквы
    ("TESTTEST1", False),   # нет строчной буквы
    ("Testtest", False),    # нет цифры
    ("Te1", False),         # короче 8 символов
])
def test_password_policy(password, ok):
    assert bool(re.match(PASSWORD_RE, password)) is ok


def test_password_hashing_bcrypt():
    from app.models.user import User
    user = User(email="a@test.by", username="a")
    user.set_password("Test1234")
    assert user.password_hash != "Test1234"
    assert user.password_hash.startswith("$2")
    assert user.check_password("Test1234")
    assert not user.check_password("wrong")


def test_register_body_rejects_weak_password():
    from pydantic import ValidationError
    from app.auth.request_bodies import RegisterBody
    with pytest.raises(ValidationError):
        RegisterBody(email="a@test.by", username="a", password="weakpass")
    assert RegisterBody(email="a@test.by", username="a", password="Test1234")


def test_class_names_file_has_38_classes():
    path = os.path.join("app", "ml", "class_names.txt")
    with open(path, encoding="utf-8") as f:
        names = [line.strip() for line in f if line.strip()]
    assert len(names) == 38
    assert len(set(names)) == 38


def test_commission_split_70_30():
    from decimal import Decimal
    amount = Decimal("1000.00")
    expert = amount * Decimal("0.70")
    fee = amount * Decimal("0.30")
    assert expert == Decimal("700.00") and fee == Decimal("300.00")
    assert expert + fee == amount
