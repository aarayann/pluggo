from fastapi import APIRouter, status
from sqlalchemy import select
from sqlalchemy.orm import joinedload

from app.deps import DB, CurrentUser
from app.errors import NotFound
from app.models import ChargingPoint, Reservation
from app.schemas import ReservationIn, ReservationOut
from app.services import reservations

router = APIRouter(
    prefix="/api/v1/reservations",
    tags=["reservations"]
)



def own_reservations(user):
    return (
        select(Reservation)
        .options(
            joinedload(Reservation.point)
            .joinedload(ChargingPoint.station)
        )
        .where(Reservation.user_id == user.id)
    )



@router.post(
    "",
    response_model=ReservationOut,
    status_code=status.HTTP_201_CREATED
)
def book(data: ReservationIn, db: DB, user: CurrentUser):
    return reservations.create_reservation(
        db, user=user, **data.model_dump()
    )


@router.get("", response_model=list[ReservationOut])
def list_reservations(db: DB, user: CurrentUser):
    return db.scalars(
        own_reservations(user)
        .order_by(Reservation.start_at.desc())
    ).all()


@router.get("/{reservation_id}", response_model=ReservationOut)
def get_reservation(reservation_id: int, db: DB, user: CurrentUser):
    reservation = db.scalar(
        own_reservations(user)
        .where(Reservation.id == reservation_id)
    )

    if reservation is None:
        raise NotFound("Reservation not found")

    return reservation



@router.post("/{reservation_id}/cancel", response_model=ReservationOut)
def cancel(reservation_id: int, db: DB, user: CurrentUser):
    return reservations.cancel_reservation(
        db, user=user, reservation_id=reservation_id
    )



