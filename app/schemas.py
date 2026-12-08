from datetime import datetime

from app.models import Connector, Role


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



class VehicleIn(BaseModel):
    registration_label: str = Field(
        min_length=1, max_length=20
    )
    connector_type: Connector


class VehicleUpdate(BaseModel):
    registration_label: str | None = Field(
        default=None, min_length=1, max_length=20
    )
    connector_type: Connector | None = None


class VehicleOut(OrmOut):
    id: int
    registration_label: str
    connector_type: Connector
    created_at: datetime