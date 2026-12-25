import hashlib
import secrets
from typing import Annotated

from fastapi import Depends, HTTPException, Security
from fastapi.security import APIKeyHeader
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_session
from app.models import ApiKey

api_key_header = APIKeyHeader(name="X-API-Key", auto_error=False)


def hash_key(key):
    return hashlib.sha256(key.encode()).hexdigest()


def create_api_key(session, name):
    key = "rc_" + secrets.token_urlsafe(32)
    session.add(ApiKey(name=name, key_hash=hash_key(key)))
    session.commit()
    return key


def require_api_key(
    session: Annotated[Session, Depends(get_session)],
    key: Annotated[str | None, Security(api_key_header)],
):
    if not key:
        raise HTTPException(status_code=401, detail="Missing X-API-Key header")

    api_key = session.scalar(select(ApiKey).where(ApiKey.key_hash == hash_key(key)))
    if api_key is None or not api_key.is_active:
        raise HTTPException(status_code=401, detail="Invalid API key")

    return api_key