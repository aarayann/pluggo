from concurrent.futures import ThreadPoolExecutor
from threading import Barrier

from sqlalchemy import select

from app.models import Connector, Reservation, Vehicle
from tests.test_reservations import book



def test_concurrent_booking(
    db, client_for, driver, other_driver,
    vehicle, point, slot
):
    other_vehicle = Vehicle(
        owner_id=other_driver.id,
        registration_label="DL02AB1234",
        connector_type=Connector.CCS2
    )
    db.add(other_vehicle)
    db.commit()

    barrier = Barrier(2)

    def attempt(client, car):
        barrier.wait(timeout=10)
        return book(client, car, point, *slot).status_code

    with ThreadPoolExecutor(max_workers=2) as pool:
        first = pool.submit(attempt, client_for(driver), vehicle)
        second = pool.submit(
            attempt, client_for(other_driver), other_vehicle
        )

        results = [first.result(), second.result()]

    assert sorted(results) == [201, 409]

    records = db.scalars(select(Reservation)).all()
    assert len(records) == 1



