from app.errors import Conflict
from app.models import Reservation
from app.models import ReservationStatus as S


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



