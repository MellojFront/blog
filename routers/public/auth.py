from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy import or_
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session


from database import get_db
from models import User
from schemas import TokenResponse, UserResponse, UserCreate
from services.auth import (
    authenticate_user,
    create_access_token,
    get_password_hash,
)

auth_bp = APIRouter(prefix="/auth", tags=["Auth"])


@auth_bp.post("/login", response_model=TokenResponse)
def issue_jwt(
    form: OAuth2PasswordRequestForm = Depends(), session: Session = Depends(get_db)
):
    found = authenticate_user(session, form.username, form.password)
    if found is None:
        raise HTTPException(status_code=401, detail="Wrong credentials")
    return TokenResponse(access_token=create_access_token(found.id))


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
