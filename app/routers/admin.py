from fastapi import APIRouter, HTTPException, status
from sqlalchemy.exc import IntegrityError

from app.deps import DB, AdminUser
from app.errors import NotFound
from app.models import ChargingPoint, Station
from app.schemas import (
    PointIn, PointOut, PointStatusIn,
    StationIn, StationOut
)


router = APIRouter(
    prefix="/api/v1/admin",
    tags=["admin"]
)


def get_station_or_404(db, station_id: int) -> Station:
    station = db.get(Station, station_id)

    if station is None:
        raise NotFound("Station not found")

    return station



@router.post(
    "/stations",
    response_model=StationOut,
    status_code=status.HTTP_201_CREATED
)
def create_station(
    data: StationIn,
    db: DB,
    admin: AdminUser
):
    station = Station(**data.model_dump())
    db.add(station)
    db.commit()

    return station


@router.post(
    "/stations/{station_id}/points",
    response_model=PointOut,
    status_code=status.HTTP_201_CREATED
)
def add_point(
    station_id: int,
    data: PointIn,
    db: DB,
    admin: AdminUser
):
    get_station_or_404(db, station_id)

    point = ChargingPoint(
        station_id=station_id,
        **data.model_dump()
    )

    db.add(point)

    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=400,
            detail="This station already has a point with that code"
        )

    return point


@router.patch(
    "/points/{point_id}",
    response_model=PointOut
)
def set_point_status(
    point_id: int,
    data: PointStatusIn,
    db: DB,
    admin: AdminUser
):
    point = db.get(ChargingPoint, point_id)

    if point is None:
        raise NotFound("Point not found")

    point.status = data.status
    db.commit()

    return point



