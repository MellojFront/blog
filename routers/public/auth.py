from fastapi import APIRouter, Depends, HTTPException, status, Response, Request
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy import or_
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from limiter import limiter

from config import settings
from database import get_db
from models import User
from schemas import TokenResponse, UserResponse, UserCreate
from services.auth import (
    authenticate_user,
    create_access_token,
    get_password_hash,
    issue_refresh_token,
    rotate_refresh_token,
    revoke_refresh_token,
)

auth_bp = APIRouter(prefix="/auth", tags=["Auth"])



def set_auth_cookies(
    response: Response,
    access_token: str,
    refresh_token: str,
) -> None:
    """Записывает access- и refresh-токены в HttpOnly-куки ответа."""
    response.set_cookie(
        key="access_token",
        value=access_token,
        httponly=True,
        secure=not settings.dev,
        samesite="lax",
        max_age=settings.access_token_expire_minutes * 60,
        path="/",
    )
    response.set_cookie(
        key="refresh_token",
        value=refresh_token,
        httponly=True,
        secure=not settings.dev,
        samesite="lax",
        max_age=settings.refresh_token_expire_days * 24 * 60 * 60,
        path=f"{settings.public_api_prefix.rstrip('/')}/auth",
    )


@auth_bp.post("/login", response_model=TokenResponse)
@limiter.limit("5/minute")
def issue_jwt(
    request: Request,
    response: Response,
    form: OAuth2PasswordRequestForm = Depends(),
    session: Session = Depends(get_db),
):
    found = authenticate_user(session, form.username, form.password)
    if found is None:
        raise HTTPException(status_code=401, detail="Wrong credentials")
    access_token = create_access_token(found.id)
    refresh_token = issue_refresh_token(session, found.id)
    set_auth_cookies(response, access_token, refresh_token)
    return TokenResponse(access_token=access_token)


@auth_bp.post(
    "/refresh",
    response_model=TokenResponse,
    status_code=status.HTTP_200_OK,
    summary="Refresh auth token",
)
@limiter.limit("3/minute")
def refresh_tokens(
    request: Request,
    response: Response,
    session: Session = Depends(get_db),
):
    raw_refresh = request.cookies.get("refresh_token")
    if not raw_refresh:
        raise HTTPException(status_code=401, detail="Refresh token missing")

    rotated = rotate_refresh_token(session, raw_refresh)
    if rotated is None:
        raise HTTPException(status_code=401, detail="Invalid or expired refresh token")

    user_id, new_refresh = rotated
    new_access = create_access_token(user_id)
    set_auth_cookies(response, new_access, new_refresh)
    return TokenResponse(access_token=new_access)


@auth_bp.post(
    "/logout",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Logout user profile",
)
def logout(
    request: Request,
    response: Response,
    session: Session = Depends(get_db),
):
    raw_refresh = request.cookies.get("refresh_token")
    if raw_refresh:
        revoke_refresh_token(session, raw_refresh)
    response.delete_cookie(key="access_token", path="/")
    response.delete_cookie(
        key="refresh_token",
        path=f"{settings.public_api_prefix.rstrip('/')}/auth",
    )

@auth_bp.post(
    "/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Register new user",
)
def register_user(
    user_in: UserCreate,
    session: Session = Depends(get_db),
) -> UserResponse:
    existing = (
        session.query(User)
        .filter(
            or_(User.username == user_in.username, User.email == str(user_in.email))
        )
        .first()
    )
    if existing is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Username or email already registered",
        )

    new_user = User(
        username=user_in.username,
        email=str(user_in.email),
        hashed_password=get_password_hash(user_in.password),
    )
    session.add(new_user)
    try:
        session.commit()
    except IntegrityError:
        session.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Username or email already registered",
        )
    session.refresh(new_user)
    return UserResponse.model_validate(new_user)
