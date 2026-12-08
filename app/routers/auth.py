from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from app.deps import DB, CurrentUser
from app.models import Role, User
from app.schemas import (
    RegisterIn, UserOut, TokenOut,
    RefreshIn, AccessTokenOut
)
from app.security import (
    hash_password, verify_password,
    create_access_token, create_refresh_token,
    decode_token
)



router = APIRouter(
    prefix="/api/v1/auth",
    tags=["auth"]
)


#reg endpoint
@router.post(
    "/register",
    response_model=UserOut,
    status_code=status.HTTP_201_CREATED
)
def register(data: RegisterIn, db: DB):
    email = data.email.lower()

    if db.scalar(select(User).where(User.email == email)):
        raise HTTPException(
            status_code=400,
            detail="Email already registered"
        )

    user = User(
        email=email,
        password_hash=hash_password(data.password),
        role=Role.DRIVER
    )

    db.add(user)

    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=400,
            detail="Email already registered"
        )

    return user



#login endpoint
@router.post("/token", response_model=TokenOut)
def login(
    form: Annotated[OAuth2PasswordRequestForm, Depends()],
    db: DB
):
    user = db.scalar(
        select(User).where(User.email == form.username.lower())
    )

    if user is None or not verify_password(
        form.password, user.password_hash
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"}
        )

    return TokenOut(
        access_token=create_access_token(user.id),
        refresh_token=create_refresh_token(user.id)
    )



@router.get("/me", response_model=UserOut)
def me(user: CurrentUser):
    return user



@router.post("/refresh", response_model=AccessTokenOut)
def refresh(data: RefreshIn, db: DB):
    user_id = decode_token(
        data.refresh_token,
        expected_type="refresh"
    )

    if user_id is None or db.get(User, user_id) is None:
        raise HTTPException(
            status_code=401,
            detail="Invalid refresh token"
        )

    return AccessTokenOut(
        access_token=create_access_token(user_id)
    )


