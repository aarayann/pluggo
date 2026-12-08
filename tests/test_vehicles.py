def test_vehicle_crud(client_for, driver):
    client = client_for(driver)

    response = client.post(
        "/api/v1/vehicles",
        json={
            "registration_label": "DL01AB1234",
            "connector_type": "CCS2"
        }
    )

    assert response.status_code == 201
    vehicle_id = response.json()["id"]

    response = client.get("/api/v1/vehicles")
    assert response.status_code == 200
    assert len(response.json()) == 1

    url = f"/api/v1/vehicles/{vehicle_id}"

    assert client.get(url).status_code == 200

    response = client.patch(
        url,
        json={"connector_type": "TYPE2"}
    )

    assert response.status_code == 200
    assert response.json()["connector_type"] == "TYPE2"

    assert client.delete(url).status_code == 204
    assert client.get(url).status_code == 404




def test_vehicle_ownership(client_for, vehicle, other_driver):
    client = client_for(other_driver)
    url = f"/api/v1/vehicles/{vehicle.id}"

    assert client.get(url).status_code == 404

    assert client.patch(
        url,
        json={"connector_type": "TYPE2"}
    ).status_code == 404

    assert client.delete(url).status_code == 404

    assert client.get("/api/v1/vehicles").json() == []




