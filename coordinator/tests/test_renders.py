from fastapi.testclient import TestClient

from coordinator.main import app

client = TestClient(app)


def test_create_render_success():
    response = client.post(
        "/api/renders/",
        json={
            "x_min": -0.75,
            "x_max": -0.25,
            "y_min": 0.1,
            "y_max": 0.6,
            "width": 1920,
            "height": 1080,
            "max_iterations": 500,
        },
    )

    assert response.status_code == 200

    body = response.json()
    assert body["status"] == "received"
    assert body["message"] == "Coordinates successfully received by the coordinator."
    assert body["coordinates"] == {
        "x_min": -0.75,
        "x_max": -0.25,
        "y_min": 0.1,
        "y_max": 0.6,
        "width": 1920,
        "height": 1080,
        "max_iterations": 500,
    }

    tiles = body["tileList"]
    assert len(tiles) == 64  # default 8x8 grid
    assert sum(t["w"] * t["h"] for t in tiles) == 1920 * 1080
    assert tiles[0] == {
        "x0": 0,
        "y0": 0,
        "w": 240,
        "h": 135,
        "x_min": -0.75,
        "y_max": 0.6,
        "step_x": 0.5 / 1920,
        "step_y": 0.5 / 1080,
        "max_iter": 500,
    }


def test_create_render_invalid_coordinate_type():
    response = client.post(
        "/api/renders/",
        json={
            "x_min": "hello",
            "x_max": -0.25,
            "y_min": 0.1,
            "y_max": 0.6,
            "width": 1920,
            "height": 1080,
            "max_iterations": 500,
        },
    )

    assert response.status_code == 422


def test_create_render_rejects_extra_fields():
    response = client.post(
        "/api/renders/",
        json={
            "x_min": -0.75,
            "x_max": -0.25,
            "y_min": 0.1,
            "y_max": 0.6,
            "width": 1920,
            "height": 1080,
            "max_iterations": 500,
            "unexpected_field": "not allowed",
        },
    )

    assert response.status_code == 422
