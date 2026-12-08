from datetime import timedelta

from app.models import Connector, Vehicle


def book(client, vehicle, point, start, end):
    return client.post(
        "/api/v1/reservations",
        json={
            "vehicle_id": vehicle.id,
            "point_id": point.id,
            "start_at": start.isoformat(),
            "end_at": end.isoformat()
        }
    )



def test_create_reservation(client_for, driver, vehicle, point, slot):
    response = book(
        client_for(driver), vehicle, point, *slot
    )

    assert response.status_code == 201
    assert response.json()["status"] == "CONFIRMED"
    assert response.json()["point_id"] == point.id



def test_overlapping_booking(client_for, driver, vehicle, point, slot):
    client = client_for(driver)
    start, end = slot

    assert book(
        client, vehicle, point, start, end
    ).status_code == 201

    assert book(
        client, vehicle, point,
        start + timedelta(minutes=30),
        end + timedelta(minutes=30)
    ).status_code == 409




def test_back_to_back_booking(client_for, driver, vehicle, point, slot):
    client = client_for(driver)
    start, end = slot

    assert book(
        client, vehicle, point, start, end
    ).status_code == 201

    assert book(
        client, vehicle, point,
        end, end + timedelta(minutes=60)
    ).status_code == 201




def test_connector_mismatch(db, client_for, driver, vehicle, point, slot):
    vehicle.connector_type = Connector.TYPE2
    db.commit()

    response = book(
        client_for(driver), vehicle, point, *slot
    )

    assert response.status_code == 409




