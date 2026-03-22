import jwt
from app.infrastructure.security.security import verify_password, get_password_hash, create_access_token
from app.infrastructure.config import settings


def test_password_hashing_and_verification():
    password = "supersecretpassword"

    hashed_password = get_password_hash(password)
    assert hashed_password != password
    assert isinstance(hashed_password, str)

    # Verify correct password
    assert verify_password(password, hashed_password) is True

    # Verify incorrect password
    assert verify_password("wrongpassword", hashed_password) is False


def test_create_access_token():
    data = {"sub": "user@example.com"}
    token = create_access_token(data)

    assert isinstance(token, str)
    assert len(token) > 0

    decoded_data = jwt.decode(token, settings.secret_key, algorithms=[settings.algorithm])

    assert decoded_data["sub"] == "user@example.com"
    assert "exp" in decoded_data
