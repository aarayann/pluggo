from pydantic import BaseModel, ConfigDict, EmailStr, Field

from app.models import Role


class OrmOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)



class RegisterIn(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)


class UserOut(OrmOut):
    id: int
    email: str
    role: Role



class TokenOut(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"


class RefreshIn(BaseModel):
    refresh_token: str


class AccessTokenOut(BaseModel):
    access_token: str
    token_type: str = "bearer"


