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



