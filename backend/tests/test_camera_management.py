from fastapi.testclient import TestClient


def create_factory(client: TestClient, name: str = "Factory A") -> dict:
    response = client.post(
        "/api/v1/factories",
        json={"name": name, "location": "Surat", "timezone": "Asia/Kolkata"},
    )
    assert response.status_code == 201
    return response.json()


def create_line(
    client: TestClient,
    factory_id: str,
    name: str = "Line 1",
    material_type: str = "textile",
) -> dict:
    response = client.post(
        f"/api/v1/factories/{factory_id}/lines",
        json={"name": name, "material_type": material_type},
    )
    assert response.status_code == 201
    return response.json()


def create_camera(client: TestClient, line_id: str, name: str = "Camera 1") -> dict:
    response = client.post(
        f"/api/v1/lines/{line_id}/cameras",
        json={
            "name": name,
            "location_label": "Entry side",
            "rtsp_url": "rtsp://admin:password@192.168.1.10/live",
            "sampling_interval_seconds": 5,
        },
    )
    assert response.status_code == 201
    return response.json()


def test_create_list_get_update_factory(client: TestClient) -> None:
    factory = create_factory(client)

    list_response = client.get("/api/v1/factories")
    assert list_response.status_code == 200
    assert [item["id"] for item in list_response.json()] == [factory["id"]]

    get_response = client.get(f"/api/v1/factories/{factory['id']}")
    assert get_response.status_code == 200
    assert get_response.json()["name"] == "Factory A"

    update_response = client.patch(
        f"/api/v1/factories/{factory['id']}",
        json={"name": "Factory A Updated"},
    )
    assert update_response.status_code == 200
    assert update_response.json()["name"] == "Factory A Updated"


def test_create_and_list_production_line_under_factory(client: TestClient) -> None:
    factory = create_factory(client)
    line = create_line(client, factory["id"])

    response = client.get(f"/api/v1/factories/{factory['id']}/lines")

    assert response.status_code == 200
    assert response.json() == [line]


def test_create_camera_under_line_hides_rtsp_url(client: TestClient) -> None:
    factory = create_factory(client)
    line = create_line(client, factory["id"])

    camera = create_camera(client, line["id"])

    assert camera["name"] == "Camera 1"
    assert camera["line_id"] == line["id"]
    assert camera["status"] == "unknown"
    assert camera["enabled"] is True
    assert camera["has_rtsp_url"] is True
    assert "rtsp_url" not in camera


def test_duplicate_camera_name_on_same_line_is_rejected(client: TestClient) -> None:
    factory = create_factory(client)
    line = create_line(client, factory["id"])
    create_camera(client, line["id"], name="Inspection Cam")

    response = client.post(
        f"/api/v1/lines/{line['id']}/cameras",
        json={
            "name": "Inspection Cam",
            "rtsp_url": "rtsp://admin:password@192.168.1.11/live",
        },
    )

    assert response.status_code == 409


def test_same_camera_name_on_different_line_is_allowed(client: TestClient) -> None:
    factory = create_factory(client)
    first_line = create_line(client, factory["id"], name="Line 1")
    second_line = create_line(client, factory["id"], name="Line 2")

    first_camera = create_camera(client, first_line["id"], name="Inspection Cam")
    second_camera = create_camera(client, second_line["id"], name="Inspection Cam")

    assert first_camera["name"] == second_camera["name"]
    assert first_camera["line_id"] != second_camera["line_id"]


def test_invalid_line_id_for_camera_creation_returns_404(client: TestClient) -> None:
    response = client.post(
        "/api/v1/lines/not-a-real-line/cameras",
        json={"name": "Camera 1", "rtsp_url": "rtsp://camera/live"},
    )

    assert response.status_code == 404


def test_enable_disable_camera_changes_enabled_state(client: TestClient) -> None:
    factory = create_factory(client)
    line = create_line(client, factory["id"])
    camera = create_camera(client, line["id"])

    disable_response = client.post(f"/api/v1/cameras/{camera['id']}/disable")
    assert disable_response.status_code == 200
    assert disable_response.json()["enabled"] is False

    enable_response = client.post(f"/api/v1/cameras/{camera['id']}/enable")
    assert enable_response.status_code == 200
    assert enable_response.json()["enabled"] is True


def test_delete_camera_removes_camera(client: TestClient) -> None:
    factory = create_factory(client)
    line = create_line(client, factory["id"])
    camera = create_camera(client, line["id"])

    delete_response = client.delete(f"/api/v1/cameras/{camera['id']}")
    assert delete_response.status_code == 204

    get_response = client.get(f"/api/v1/cameras/{camera['id']}")
    assert get_response.status_code == 404
