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




def test_cancel_reservation(client_for, driver, vehicle, point, slot):
    client = client_for(driver)

    response = book(client, vehicle, point, *slot)
    assert response.status_code == 201

    reservation_id = response.json()["id"]
    url = f"/api/v1/reservations/{reservation_id}/cancel"

    response = client.post(url)

    assert response.status_code == 200
    assert response.json()["status"] == "CANCELLED"

    assert client.post(url).status_code == 409

    assert book(client, vehicle, point, *slot).status_code == 201




def test_reservation_ownership(
    client_for, driver, other_driver, vehicle, point, slot
):
    response = book(client_for(driver), vehicle, point, *slot)
    assert response.status_code == 201

    reservation_id = response.json()["id"]

    client = client_for(other_driver)
    url = f"/api/v1/reservations/{reservation_id}"

    assert client.get(url).status_code == 404
    assert client.post(f"{url}/cancel").status_code == 404
    assert client.get("/api/v1/reservations").json() == []



def test_booked_point_unavailable(
    client_for, driver, vehicle, point, slot
):
    client = client_for(driver)
    start, end = slot

    assert book(client, vehicle, point, *slot).status_code == 201

    response = client.get(
        "/api/v1/availability",
        params={
            "station_id": point.station_id,
            "connector_type": "CCS2",
            "start_at": start.isoformat(),
            "end_at": end.isoformat()
        }
    )

    assert response.status_code == 200
    assert response.json() == []



