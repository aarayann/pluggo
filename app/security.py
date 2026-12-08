from datetime import UTC, datetime, timedelta

import jwt
from pwdlib import PasswordHash

from app.config import settings


ALGORITHM = "HS256"
password_hash = PasswordHash.recommended()



def hash_password(password: str) -> str:
    return password_hash.hash(password)


def verify_password(password: str, hashed: str) -> bool:
    return password_hash.verify(password, hashed)


#creare token
def create_token(
    user_id: int,
    token_type: str,
    lifetime: timedelta
) -> str:
    payload = {
        "sub": str(user_id),
        "type": token_type,
        "exp": datetime.now(UTC) + lifetime
    }

    return jwt.encode(
        payload,
        settings.secret_key,
        algorithm=ALGORITHM
    )


def create_access_token(user_id: int) -> str:
    return create_token(
        user_id,
        "access",
        timedelta(minutes=settings.access_token_minutes)
    )


def create_refresh_token(user_id: int) -> str:
    return create_token(
        user_id,
        "refresh",
        timedelta(days=settings.refresh_token_days)
    )



#verify
def decode_token(token: str, expected_type: str) -> int | None:
    try:
        payload = jwt.decode(
            token,
            settings.secret_key,
            algorithms=[ALGORITHM]
        )

        if payload.get("type") != expected_type:
            return None

        return int(payload["sub"])

    except (jwt.InvalidTokenError, KeyError, ValueError, TypeError):
        return None

