import hashlib
import secrets

from datetime import UTC, datetime, timedelta
from uuid import UUID

import jwt
from fastapi import Depends, HTTPException, status, Request
from fastapi.security import OAuth2PasswordBearer
from jwt.exceptions import InvalidTokenError
from pwdlib import PasswordHash
from sqlalchemy.orm import Session

from database import get_db
from models import User, RefreshToken
from config import settings


password_hash = PasswordHash.recommended()
DUMMY_HASH = password_hash.hash("dummypassword")

oauth2_scheme = OAuth2PasswordBearer(
    tokenUrl=f"{settings.public_api_prefix.rstrip('/')}/auth/login", auto_error=False
)


def get_password_hash(password: str) -> str:
    return password_hash.hash(password)


def verify_password(plain_password, hashed_password) -> bool:
    return password_hash.verify(plain_password, hashed_password)


def authenticate_user(db: Session, username: str, password: str) -> User | None:
    user = db.query(User).filter(User.username == username).first()
    if user is None:
        verify_password(password, DUMMY_HASH)
        return None
    if not verify_password(password, user.hashed_password):
        return None
    return user


def create_access_token(user_id: UUID, expires_delta: timedelta | None = None) -> str:
    expire = datetime.now(UTC) + (
        expires_delta or timedelta(minutes=settings.access_token_expire_minutes)
    )
    payload = {
        "sub": str(user_id),
        "type": "access",
        "exp": expire,
    }
    return jwt.encode(payload, settings.secret_key, algorithm=settings.algorithm)


def get_current_user(
    request: Request,
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db),
) -> User:
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    raw_token = token or request.cookies.get("access_token")
    if not raw_token:
        raise credentials_exception
    
    try:
        payload = jwt.decode(
            raw_token, settings.secret_key, algorithms=[settings.algorithm]
        )
        sub = payload.get("sub")
        token_type = payload.get("type")
        if not isinstance(sub, str) or token_type != "access":
            raise credentials_exception
        user_id = UUID(sub)
    except (InvalidTokenError, ValueError):
        raise credentials_exception

    user = db.query(User).filter(User.id == user_id).first()
    if user is None:
        raise credentials_exception

    return user


# Refresh token
def hash_refresh_token(raw_token: str) -> str:
    """Возвращает SHA-256 хеш refresh-токена для хранения в БД."""
    return hashlib.sha256(raw_token.encode("utf-8")).hexdigest()


def issue_refresh_token(db: Session, user_id: UUID) -> str:
    """Выпускает новый refresh-токен для пользователя и сохраняет его хеш в БД."""
    raw_token = secrets.token_urlsafe(48)
    record = RefreshToken(
        user_id=user_id,
        token_hash=hash_refresh_token(raw_token),
        expires_at=datetime.now(UTC)
        + timedelta(days=settings.refresh_token_expire_days),
    )
    db.add(record)
    db.commit()
    return raw_token


def rotate_refresh_token(
        db: Session,
        raw_token: str,
) -> tuple[UUID, str] | None:
    """Отзывает действующий refresh-токен и выдаёт вместо него новый.

    Возвращает пару (user_id, new_raw_token) или None, если токен не найден, уже отозван или просрочен.
    """
    record = (
        db.query(RefreshToken)
        .filter(RefreshToken.token_hash == hash_refresh_token(raw_token))
        .first()
    )
    if record is None or record.revoked_at is not None:
        return None

    expires_at = record.expires_at
    if expires_at.tzinfo is None:
        expires_at = expires_at.replace(tzinfo=UTC)
    if expires_at <= datetime.now(UTC):
        return None

    record.revoked_at = datetime.now(UTC)
    new_raw = secrets.token_urlsafe(48)
    new_record = RefreshToken(
        user_id=record.user_id,
        token_hash=hash_refresh_token(new_raw),
        expires_at=datetime.now(UTC)
        + timedelta(days=settings.refresh_token_expire_days),
    )
    db.add(new_record)
    db.commit()
    return record.user_id, new_raw


def revoke_refresh_token(db: Session, raw_token: str) -> None:
    """Помечает активный refresh-токен отозванным, если он найден в БД."""
    record = (
        db.query(RefreshToken)
        .filter(
            RefreshToken.token_hash == hash_refresh_token(raw_token),
            RefreshToken.revoked_at.is_(None),
        )
        .first()
    )
    if record is not None:
        record.revoked_at = datetime.now(UTC)
        db.commit()

