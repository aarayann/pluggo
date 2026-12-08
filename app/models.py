from decimal import Decimal
from sqlalchemy import CheckConstraint, Index, Numeric
from sqlalchemy.orm import relationship


from datetime import datetime
from enum import StrEnum

from sqlalchemy import String, DateTime, Enum, func
from sqlalchemy.orm import Mapped, mapped_column

from app.db import Base



from sqlalchemy import ForeignKey, UniqueConstraint

class Role(StrEnum):
    DRIVER = "DRIVER"
    OPERATOR = "OPERATOR"
    ADMIN = "ADMIN"


def enum_column(enum_class):
    return Enum(enum_class, native_enum=False, length=20)


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)

    email: Mapped[str] = mapped_column(
        String(255), unique=True, index=True
    )

    password_hash: Mapped[str] = mapped_column(String(255))

    role: Mapped[Role] = mapped_column(
        enum_column(Role), default=Role.DRIVER
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )




class Connector(StrEnum):
    CCS2 = "CCS2"
    TYPE2 = "TYPE2"
    CHADEMO = "CHADEMO"


class Vehicle(Base):
    __tablename__ = "vehicles"

    __table_args__ = (
        UniqueConstraint(
            "owner_id",
            "registration_label",
            name="unique_vehicle_per_owner"
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)

    owner_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"),
        index=True
    )

    registration_label: Mapped[str] = mapped_column(String(20))

    connector_type: Mapped[Connector] = mapped_column(
        enum_column(Connector)
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now()
    )




class StationStatus(StrEnum):
    ACTIVE = "ACTIVE"
    INACTIVE = "INACTIVE"


class PointStatus(StrEnum):
    AVAILABLE = "AVAILABLE"
    OUT_OF_SERVICE = "OUT_OF_SERVICE"


class Station(Base):
    __tablename__ = "stations"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100))
    address: Mapped[str] = mapped_column(String(255))
    city: Mapped[str] = mapped_column(String(50), index=True)

    status: Mapped[StationStatus] = mapped_column(
        enum_column(StationStatus),
        default=StationStatus.ACTIVE
    )

    points: Mapped[list["ChargingPoint"]] = relationship(
        back_populates="station",
        order_by="ChargingPoint.code"
    )


class ChargingPoint(Base):
    __tablename__ = "charging_points"

    __table_args__ = (
        UniqueConstraint(
            "station_id", "code",
            name="unique_point_code_per_station"
        ),
        CheckConstraint(
            "power_kw > 0",
            name="power_kw_positive"
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)

    station_id: Mapped[int] = mapped_column(
        ForeignKey("stations.id", ondelete="CASCADE"),
        index=True
    )

    code: Mapped[str] = mapped_column(String(20))

    connector_type: Mapped[Connector] = mapped_column(
        enum_column(Connector)
    )

    power_kw: Mapped[Decimal] = mapped_column(Numeric(6, 2))

    status: Mapped[PointStatus] = mapped_column(
        enum_column(PointStatus),
        default=PointStatus.AVAILABLE
    )

    station: Mapped[Station] = relationship(
        back_populates="points"
    )



class ReservationStatus(StrEnum):
    CONFIRMED = "CONFIRMED"
    CANCELLED = "CANCELLED"
    EXPIRED = "EXPIRED"
    IN_PROGRESS = "IN_PROGRESS"
    COMPLETED = "COMPLETED"


ACTIVE_STATUSES = [
    ReservationStatus.CONFIRMED,
    ReservationStatus.IN_PROGRESS
]


class Reservation(Base):
    __tablename__ = "reservations"

    __table_args__ = (
        CheckConstraint(
            "end_at > start_at",
            name="end_after_start"
        ),
        Index(
            "ix_reservations_point_start",
            "point_id", "start_at"
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)

    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"),
        index=True
    )

    vehicle_id: Mapped[int] = mapped_column(
        ForeignKey("vehicles.id", ondelete="RESTRICT")
    )

    point_id: Mapped[int] = mapped_column(
        ForeignKey("charging_points.id", ondelete="RESTRICT")
    )

    start_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True)
    )

    end_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True)
    )

    status: Mapped[ReservationStatus] = mapped_column(
        enum_column(ReservationStatus),
        default=ReservationStatus.CONFIRMED
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    point: Mapped[ChargingPoint] = relationship()
    vehicle: Mapped[Vehicle] = relationship()

    @property
    def point_code(self) -> str:
        return self.point.code

    @property
    def station_name(self) -> str:
        return self.point.station.name


