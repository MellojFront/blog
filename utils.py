from typing import Annotated
from uuid import UUID
from fastapi import Depends, Form
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session

import models
from database import get_db

# заглушка пользователь
def get_current_user_mock(db: Annotated[Session, Depends(get_db)]) -> UUID:
    # Проверка если есть юзер в БД, возьмет его
    user = db.query(models.User).first()
    if user:
        return user.id
    
    # Если таблицы users еще нет и на user_id в Post НЕТ внешнего ключа (ForeignKey)
    return UUID("11111111-1111-1111-1111-111111111111")