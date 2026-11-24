import json
from base64 import urlsafe_b64decode, urlsafe_b64encode
from urllib.parse import urlencode

import httpx
from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import RedirectResponse
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from auth import COOKIE_NAME, EXPIRY_DAYS, create_token
from db.models import User
from db.session import get_db
from settings import settings

router = APIRouter(prefix="/auth", tags=["auth"])

GITHUB_AUTHORIZE_URL = "https://github.com/login/oauth/authorize"
GITHUB_TOKEN_URL = "https://github.com/login/oauth/access_token"
GITHUB_USER_URL = "https://api.github.com/user"


def _encode_state(next_url: str) -> str:
    return urlsafe_b64encode(json.dumps({"next": next_url}).encode()).decode()


def _decode_state(state: str) -> str:
    try:
        return json.loads(urlsafe_b64decode(state.encode()))["next"]
    except Exception:
        return "/"


@router.get("/github")
def github_login(next: str = "/"):
    state = _encode_state(next)
    params = urlencode({
        "client_id": settings.github_client_id,
        "scope": "read:user",
        "state": state,
    })
    return RedirectResponse(f"{GITHUB_AUTHORIZE_URL}?{params}")


@router.get("/github/callback")
async def github_callback(
    code: str,
    state: str = "/",
    db: AsyncSession = Depends(get_db),
):
    next_url = _decode_state(state)

    # Exchange code for access token
    async with httpx.AsyncClient() as client:
        token_resp = await client.post(
            GITHUB_TOKEN_URL,
            json={
                "client_id": settings.github_client_id,
                "client_secret": settings.github_client_secret,
                "code": code,
            },
            headers={"Accept": "application/json"},
        )
    if token_resp.status_code != 200:
        raise HTTPException(status_code=502, detail="Failed to exchange GitHub code")

    access_token = token_resp.json().get("access_token")
    if not access_token:
        raise HTTPException(status_code=502, detail="No access token in GitHub response")

    # Fetch GitHub user profile
    async with httpx.AsyncClient() as client:
        user_resp = await client.get(
            GITHUB_USER_URL,
            headers={"Authorization": f"Bearer {access_token}", "Accept": "application/json"},
        )
    if user_resp.status_code != 200:
        raise HTTPException(status_code=502, detail="Failed to fetch GitHub user profile")

    gh = user_resp.json()
    github_id: int = gh["id"]
    username: str = gh["login"]
    avatar_url: str | None = gh.get("avatar_url")
    email: str | None = gh.get("email")

    # Upsert user
    result = await db.execute(select(User).where(User.github_id == github_id))
    user = result.scalar_one_or_none()

    if user is None:
        user = User(github_id=github_id, username=username, avatar_url=avatar_url, email=email)
        db.add(user)
    else:
        user.username = username
        user.avatar_url = avatar_url

    await db.commit()
    await db.refresh(user)

    token = create_token(user.id, user.username, user.avatar_url)

    response = RedirectResponse(next_url)
    response.set_cookie(
        key=COOKIE_NAME,
        value=token,
        httponly=True,
        samesite="lax",
        max_age=EXPIRY_DAYS * 86400,
        secure=False,  # set to True behind HTTPS in production
    )
    return response


@router.post("/logout")
def logout():
    response = RedirectResponse("/", status_code=303)
    response.delete_cookie(key=COOKIE_NAME)
    return response
