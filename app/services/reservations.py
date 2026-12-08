from sqlalchemy import select
from datetime import UTC, datetime
from app.db import transaction
from app.errors import Conflict, NotFound
from app.models import ChargingPoint, PointStatus, Reservation, Vehicle, User, StationStatus
from app.models import ReservationStatus as S
from app.selectors import overlapping

ALLOWED_TRANSITIONS = {
    S.CONFIRMED: {S.CANCELLED, S.EXPIRED, S.IN_PROGRESS},
    S.IN_PROGRESS: {S.COMPLETED},
}


def change_status(reservation: Reservation, new_status: S) -> None:
    allowed = ALLOWED_TRANSITIONS.get(
        reservation.status, set()
    )

    if new_status not in allowed:
        raise Conflict(
            f"Cannot move reservation from "
            f"{reservation.status} to {new_status}"
        )

    reservation.status = new_status



def create_reservation(db, *, user, vehicle_id,
                       point_id, start_at, end_at) -> Reservation:
    with transaction(db):
        db.scalar(
            select(User)
            .where(User.id == user.id)
            .with_for_update()
        )
        vehicle = db.scalar(
            select(Vehicle).where(
                Vehicle.id == vehicle_id,
                Vehicle.owner_id == user.id
            )
        )

        if vehicle is None:
            raise NotFound("Vehicle not found")

        point = db.scalar(
            select(ChargingPoint)
            .where(ChargingPoint.id == point_id)
            .with_for_update()
        )

        if point is None:
            raise NotFound("Charging point not found")

        if point.station.status != StationStatus.ACTIVE:
            raise Conflict("Charging station is inactive")


        if point.status != PointStatus.AVAILABLE:
            raise Conflict("Charging point is out of service")

        if vehicle.connector_type != point.connector_type:
            raise Conflict("Vehicle connector does not match this point")

        if db.scalar(
            overlapping(start_at, end_at)
            .where(Reservation.point_id == point.id)
            .limit(1)
        ):
            raise Conflict("This slot is already booked")

        if db.scalar(
            overlapping(start_at, end_at)
            .where(Reservation.user_id == user.id)
            .limit(1)
        ):
            raise Conflict("You already have a reservation at this time")
        

        reservation = Reservation(
            user_id=user.id,
            vehicle_id=vehicle.id,
            point_id=point.id,
            start_at=start_at,
            end_at=end_at,
            status=S.CONFIRMED,
        )

        db.add(reservation)

    return reservation
        

def get_own_reservation_for_update(
    db, user, reservation_id
) -> Reservation:
    reservation = db.scalar(
        select(Reservation)
        .where(
            Reservation.id == reservation_id,
            Reservation.user_id == user.id
        )
        .with_for_update()
    )

    if reservation is None:
        raise NotFound("Reservation not found")

    return reservation



def cancel_reservation(db, *, user, reservation_id) -> Reservation:
    with transaction(db):
        reservation = get_own_reservation_for_update(
            db, user, reservation_id
        )

        if (
            reservation.status == S.CONFIRMED
            and reservation.start_at <= datetime.now(UTC)
        ):
            raise Conflict("Cannot cancel after the slot has started")

        change_status(reservation, S.CANCELLED)

    return reservation



