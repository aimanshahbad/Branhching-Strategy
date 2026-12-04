
import pytest

from app import create_app


@pytest.fixture
def client():
    app = create_app()
    app.config["TESTING"] = True

    with app.test_client() as client:
        yield client


def test_health_check(client):
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json["status"] == "UP"


def test_create_payment_success(client):
    response = client.post(
        "/payments",
        json={
            "amount": 1000,
            "currency": "INR"
        }
    )

    assert response.status_code == 201
    assert response.json["amount"] == 1000
    assert response.json["currency"] == "INR"
    assert response.json["status"] == "PENDING"
    assert "payment_id" in response.json


def test_create_payment_with_zero_amount(client):
    response = client.post(
        "/payments",
        json={
            "amount": 0,
            "currency": "INR"
        }
    )

    assert response.status_code == 400
    assert response.json["error"] == "Amount must be greater than zero"


def test_create_payment_with_negative_amount(client):
    response = client.post(
        "/payments",
        json={
            "amount": -100,
            "currency": "INR"
        }
    )

    assert response.status_code == 400


def test_create_payment_with_invalid_currency(client):
    response = client.post(
        "/payments",
        json={
            "amount": 1000,
            "currency": "INDIA"
        }
    )

    assert response.status_code == 400
    assert response.json["error"] == "Invalid currency"


def test_create_payment_with_invalid_json(client):
    response = client.post(
        "/payments",
        data="invalid-json",
        content_type="application/json"
    )

    assert response.status_code == 400


def test_get_nonexistent_payment(client):
    response = client.get("/payments/invalid-payment-id")

    assert response.status_code == 404
    assert response.json["error"] == "Payment not found"


def test_retrieve_created_payment(client):
    create_response = client.post(
        "/payments",
        json={
            "amount": 500,
            "currency": "USD"
        }
    )

    payment_id = create_response.json["payment_id"]

    get_response = client.get(f"/payments/{payment_id}")

    assert get_response.status_code == 200
    assert get_response.json["payment_id"] == payment_id
    assert get_response.json["amount"] == 500
