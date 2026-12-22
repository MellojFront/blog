from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session, joinedload, selectinload
from uuid import UUID

from database import get_db
from models import User
from schemas import PublicUserResponse, UserResponse

router = APIRouter(prefix="/users", tags=["Users"])


@router.get("/", response_model=list[PublicUserResponse], summary="Get All Users")
def get_all_users(db: Session = Depends(get_db)):
    return db.query(User).order_by(User.username).all()


@router.get("/me", response_model=UserResponse, summary="Get current user")
def get_me(current_user: User = Depends(get)):


    return 

@router.get("/{user_id}", response_model=PublicUserResponse, summary="Get User by id")
def get_user_by_id(user_id: UUID, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.id == user_id).first()

    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found",
        )
    return user
