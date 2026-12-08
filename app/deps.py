from typing import Annotated

from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session

from app.db import get_db
from app.models import Role, User
from app.security import decode_token


#extract token n db dependency
oauth2_scheme = OAuth2PasswordBearer(
    tokenUrl="/api/v1/auth/token"
)

DB = Annotated[Session, Depends(get_db)]


#check current user
def get_current_user(
    db: DB,
    token: Annotated[str, Depends(oauth2_scheme)]
) -> User:

    user_id = decode_token(token, expected_type="access")

    user = db.get(User, user_id) if user_id else None

    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials",
            headers={"WWW-Authenticate": "Bearer"}
        )

    return user


CurrentUser = Annotated[User, Depends(get_current_user)]


#admin auth
def require_admin(user: CurrentUser) -> User:
    if user.role != Role.ADMIN:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admins only"
        )

    return user


AdminUser = Annotated[User, Depends(require_admin)]


