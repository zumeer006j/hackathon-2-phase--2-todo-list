from __future__ import annotations

from jose import JWTError, jwt

from app.core.config import settings


class InvalidTokenError(Exception):
    pass


def verify_bearer_token(token: str) -> dict:
    try:
        payload = jwt.decode(
            token,
            settings.better_auth_secret,
            algorithms=["HS256"],
            options={"verify_aud": False},
        )
    except JWTError as e:
        raise InvalidTokenError("Invalid token") from e

    sub = payload.get("sub")
    if not sub:
        raise InvalidTokenError("Invalid token")

    return payload
