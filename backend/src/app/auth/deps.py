from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from app.api.errors import forbidden, unauthorized
from app.auth.jwt import InvalidTokenError, verify_bearer_token


bearer_scheme = HTTPBearer(auto_error=False)


def get_current_user_id(
    creds: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
) -> str:
    if creds is None or creds.scheme.lower() != "bearer":
        raise unauthorized()

    try:
        payload = verify_bearer_token(creds.credentials)
    except InvalidTokenError:
        raise unauthorized()

    user_id = payload.get("sub")
    if not user_id:
        raise unauthorized()

    return str(user_id)


def require_matching_path_user_id(path_user_id: str, token_user_id: str) -> None:
    if str(path_user_id) != str(token_user_id):
        raise forbidden()
