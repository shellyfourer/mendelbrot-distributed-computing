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

    assert response.json() == {
        "status": "received",
        "message": "Coordinates successfully received by the coordinator.",
        "coordinates": {
            "x_min": -0.75,
            "x_max": -0.25,
            "y_min": 0.1,
            "y_max": 0.6,
            "width": 1920,
            "height": 1080,
            "max_iterations": 500,
        },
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
