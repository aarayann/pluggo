from decimal import Decimal

from datetime import UTC, datetime, timedelta

from app.models import Connector, Role, PointStatus, StationStatus, ReservationStatus


from pydantic import BaseModel, ConfigDict, EmailStr, Field, AwareDatetime, model_validator


from app.config import settings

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



class PointOut(OrmOut):
    id: int
    code: str
    connector_type: Connector
    power_kw: Decimal
    status: PointStatus


class StationOut(OrmOut):
    id: int
    name: str
    address: str
    city: str
    status: StationStatus
    points: list[PointOut]


class StationPage(BaseModel):
    items: list[StationOut]
    total: int
    limit: int
    offset: int


class StationIn(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    address: str = Field(min_length=1, max_length=255)
    city: str = Field(min_length=1, max_length=50)


class PointIn(BaseModel):
    code: str = Field(min_length=1, max_length=20)
    connector_type: Connector
    power_kw: Decimal = Field(
        gt=0, max_digits=6, decimal_places=2
    )


class PointStatusIn(BaseModel):
    status: PointStatus



def check_slot(start_at: datetime, end_at: datetime) -> None:
    if start_at <= datetime.now(UTC):
        raise ValueError("start_at must be in the future")

    if end_at <= start_at:
        raise ValueError("end_at must be after start_at")

    minutes = (end_at - start_at) / timedelta(minutes=1)

    if minutes not in settings.allowed_durations_minutes:
        raise ValueError(
            f"Duration must be one of "
            f"{settings.allowed_durations_minutes} minutes"
        )



class SlotIn(BaseModel):
    start_at: AwareDatetime
    end_at: AwareDatetime

    @model_validator(mode="after")
    def valid_slot(self):
        check_slot(self.start_at, self.end_at)
        return self


class AvailabilityQuery(SlotIn):
    station_id: int
    connector_type: Connector



class ReservationIn(SlotIn):
    vehicle_id: int
    point_id: int


class ReservationOut(OrmOut):
    id: int
    vehicle_id: int
    point_id: int
    point_code: str
    station_name: str
    start_at: datetime
    end_at: datetime
    status: ReservationStatus
    created_at: datetime



