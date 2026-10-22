import hashlib, hmac, json, time
from urllib.parse import urlencode

from app.miniapp.security import sniff_image, validate_init_data

TOKEN = "123:TEST"


def sign(fields, token=TOKEN):
    check = "\n".join(f"{k}={v}" for k, v in sorted(fields.items()))
    secret = hmac.new(b"WebAppData", token.encode(), hashlib.sha256).digest()
    return urlencode({**fields, "hash": hmac.new(secret, check.encode(), hashlib.sha256).hexdigest()})


def fields(age=0):
    return {"auth_date": str(int(time.time()) - age), "user": json.dumps({"id": 42, "first_name": "A"})}


def test_valid():
    assert validate_init_data(sign(fields()), TOKEN)["id"] == 42


def test_wrong_token():
    assert validate_init_data(sign(fields(), "other"), TOKEN) is None


def test_tampered():
    assert validate_init_data(sign(fields()).replace("42", "43"), TOKEN) is None


def test_expired():
    assert validate_init_data(sign(fields(age=7200)), TOKEN) is None


def test_empty_and_garbage():
    assert validate_init_data("", TOKEN) is None
    assert validate_init_data("hash=abc", TOKEN) is None


def test_sniff():
    assert sniff_image(b"\xff\xd8\xff\xe0abc") == "image/jpeg"
    assert sniff_image(b"<svg>") is None
