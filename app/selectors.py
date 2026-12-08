from sqlalchemy import select

from app.models import (
    ACTIVE_STATUSES,
    ChargingPoint,
    PointStatus,
    Reservation,
    Station,
    StationStatus,
)


def overlapping(start_at, end_at):
    return select(Reservation).where(
        Reservation.status.in_(ACTIVE_STATUSES),
        Reservation.start_at < end_at,
        Reservation.end_at > start_at,
    )



def available_points(db, *, station_id, start_at,
                     end_at, connector_type):

    busy_point_ids = overlapping(
        start_at, end_at
    ).with_only_columns(Reservation.point_id)

    stmt = (
        select(ChargingPoint)
        .join(Station)
        .where(
            ChargingPoint.station_id == station_id,
            ChargingPoint.connector_type == connector_type,
            ChargingPoint.status == PointStatus.AVAILABLE,
            Station.status == StationStatus.ACTIVE,
            ChargingPoint.id.not_in(busy_point_ids),
        )
        .order_by(ChargingPoint.code)
    )

    return db.scalars(stmt).all()


