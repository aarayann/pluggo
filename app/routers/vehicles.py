from fastapi import APIRouter, HTTPException, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from app.deps import DB, CurrentUser
from app.errors import NotFound
from app.models import Vehicle
from app.schemas import VehicleIn, VehicleOut, VehicleUpdate


router = APIRouter(
    prefix="/api/v1/vehicles",
    tags=["vehicles"]
)


def get_own_vehicle(db, user, vehicle_id: int) -> Vehicle:
    vehicle = db.scalar(
        select(Vehicle).where(
            Vehicle.id == vehicle_id,
            Vehicle.owner_id == user.id
        )
    )

    if vehicle is None:
        raise NotFound("Vehicle not found")

    return vehicle


def save(db):
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=400,
            detail="You already have a vehicle with this registration"
        )


#create
@router.post(
    "",
    response_model=VehicleOut,
    status_code=status.HTTP_201_CREATED
)
def add_vehicle(data: VehicleIn, db: DB, user: CurrentUser):
    vehicle = Vehicle(
        owner_id=user.id,
        **data.model_dump()
    )

    db.add(vehicle)
    save(db)

    return vehicle


@router.get("", response_model=list[VehicleOut])
def list_vehicles(db: DB, user: CurrentUser):
    stmt = (
        select(Vehicle)
        .where(Vehicle.owner_id == user.id)
        .order_by(Vehicle.created_at.desc())
    )

    return db.scalars(stmt).all()


@router.get("/{vehicle_id}", response_model=VehicleOut)
def get_vehicle(vehicle_id: int, db: DB, user: CurrentUser):
    return get_own_vehicle(db, user, vehicle_id)


#update n delete
@router.patch("/{vehicle_id}", response_model=VehicleOut)
def update_vehicle(
    vehicle_id: int,
    data: VehicleUpdate,
    db: DB,
    user: CurrentUser
):
    vehicle = get_own_vehicle(db, user, vehicle_id)

    for field, value in data.model_dump(
        exclude_unset=True
    ).items():
        if value is None:
            raise HTTPException(
                status_code=422,
                detail=f"{field} cannot be null"
            )

        setattr(vehicle, field, value)

    save(db)
    return vehicle


@router.delete(
    "/{vehicle_id}",
    status_code=status.HTTP_204_NO_CONTENT
)
def delete_vehicle(vehicle_id: int, db: DB, user: CurrentUser):
    vehicle = get_own_vehicle(db, user, vehicle_id)

    db.delete(vehicle)

    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="This vehicle has reservations and can't be deleted"
        )



