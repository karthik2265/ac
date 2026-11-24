import uuid
from datetime import UTC, datetime, timedelta

import jwt
from fastapi import Cookie, HTTPException
from pydantic import BaseModel

from settings import settings

ALGORITHM = "HS256"
COOKIE_NAME = "ac_session"
EXPIRY_DAYS = 30


class TokenData(BaseModel):
    sub: uuid.UUID
    username: str
    avatar_url: str | None


def create_token(user_id: uuid.UUID, username: str, avatar_url: str | None) -> str:
    payload = {
        "sub": str(user_id),
        "username": username,
        "avatar_url": avatar_url,
        "exp": datetime.now(UTC) + timedelta(days=EXPIRY_DAYS),
    }
    return jwt.encode(payload, settings.jwt_secret, algorithm=ALGORITHM)


def decode_token(token: str) -> TokenData:
    try:
        payload = jwt.decode(token, settings.jwt_secret, algorithms=[ALGORITHM])
        return TokenData(
            sub=uuid.UUID(payload["sub"]),
            username=payload["username"],
            avatar_url=payload.get("avatar_url"),
        )
    except jwt.PyJWTError as e:
        raise HTTPException(status_code=401, detail="Invalid or expired session") from e


def get_current_user(ac_session: str | None = Cookie(default=None)) -> TokenData:
    if ac_session is None:
        raise HTTPException(status_code=401, detail="Not authenticated")
    return decode_token(ac_session)


def get_optional_user(ac_session: str | None = Cookie(default=None)) -> TokenData | None:
    if ac_session is None:
        return None
    try:
        return decode_token(ac_session)
    except HTTPException:
        return None
