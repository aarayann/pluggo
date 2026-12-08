from typing import Annotated

from fastapi import APIRouter, Query
from sqlalchemy import func, or_, select
from sqlalchemy.orm import selectinload

from app.deps import DB, CurrentUser
from app.errors import NotFound
from app.models import Station
from app.schemas import StationOut, StationPage, AvailabilityQuery, PointOut
from app.selectors import available_points


router = APIRouter(
    prefix="/api/v1",
    tags=["stations"]
)



@router.get("/stations", response_model=StationPage)
def list_stations(
    db: DB,
    user: CurrentUser,
    city: str | None = None,
    search: str | None = None,
    limit: Annotated[int, Query(ge=1, le=50)] = 10,
    offset: Annotated[int, Query(ge=0)] = 0
):
    stmt = select(Station)

    if city:
        stmt = stmt.where(
            func.lower(Station.city) == city.lower()
        )

    if search:
        pattern = f"%{search}%"
        stmt = stmt.where(
            or_(
                Station.name.ilike(pattern),
                Station.address.ilike(pattern)
            )
        )

    total = db.scalar(
        select(func.count()).select_from(stmt.subquery())
    )

    page = (
        stmt.options(selectinload(Station.points))
        .order_by(Station.id)
        .limit(limit)
        .offset(offset)
    )

    return StationPage(
        items=db.scalars(page).all(),
        total=total,
        limit=limit,
        offset=offset
    )


#individual station
@router.get(
    "/stations/{station_id}",
    response_model=StationOut
)
def get_station(
    station_id: int,
    db: DB,
    user: CurrentUser
):
    station = db.get(Station, station_id)

    if station is None:
        raise NotFound("Station not found")

    return station



@router.get("/availability", response_model=list[PointOut])
def availability(
    query: Annotated[AvailabilityQuery, Query()],
    db: DB,
    user: CurrentUser
):
    return available_points(db, **query.model_dump())

