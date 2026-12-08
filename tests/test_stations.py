from datetime import timedelta


def test_driver_cannot_create_station(client_for, driver):
    response = client_for(driver).post(
        "/api/v1/admin/stations",
        json={
            "name": "Test Hub",
            "address": "Sector 62",
            "city": "Noida"
        }
    )

    assert response.status_code == 403


def test_admin_creates_station(client_for, admin):
    response = client_for(admin).post(
        "/api/v1/admin/stations",
        json={
            "name": "Test Hub",
            "address": "Sector 62",
            "city": "Noida"
        }
    )

    assert response.status_code == 201
    assert response.json()["status"] == "ACTIVE"




def test_available_points(client_for, driver, point, slot):
    start, end = slot

    response = client_for(driver).get(
        "/api/v1/availability",
        params={
            "station_id": point.station_id,
            "connector_type": "CCS2",
            "start_at": start.isoformat(),
            "end_at": end.isoformat()
        }
    )

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["id"] == point.id



def test_invalid_duration(client_for, driver, point, slot):
    start, _ = slot

    response = client_for(driver).get(
        "/api/v1/availability",
        params={
            "station_id": point.station_id,
            "connector_type": "CCS2",
            "start_at": start.isoformat(),
            "end_at": (start + timedelta(minutes=45)).isoformat()
        }
    )

    assert response.status_code == 422



