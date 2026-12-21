import pickle
from datetime import datetime, timedelta, timezone

import jwt
import pandas as pd
import pytest

from app.config import settings


def test_info_returns_description(client):
    response = client.get("/info")
    assert response.status_code == 200
    assert "Linear Regression" in response.json()["description"]


def test_forward_returns_prediction(client, auth_headers, make_payload):
    payload = make_payload()
    response = client.post("/forward", json=payload, headers=auth_headers)

    assert response.status_code == 200
    body = response.json()
    assert body["history_id"] == 1
    assert body["missing_features"] == []
    assert body["model"] == "Linear Regression"

    # предсказание напрямую из модели проверяет, что значения попали в правильные колонки
    with settings.model_path.open("rb") as file:
        artifact = pickle.load(file)
    row = pd.DataFrame([payload["features"]], columns=artifact["feature_columns"])
    expected = float(artifact["model"].predict(row)[0])
    assert body["prediction"] == pytest.approx(expected)


def test_forward_fills_missing_features(client, auth_headers, make_payload):
    response = client.post("/forward", json=make_payload(features={"ipp_total": 3.5}), headers=auth_headers)

    assert response.status_code == 200
    missing = response.json()["missing_features"]
    assert len(missing) == 11
    assert "ipp_total" not in missing


def test_forward_without_any_feature_returns_400(client, auth_headers, make_payload):
    response = client.post("/forward", json=make_payload(features={}), headers=auth_headers)
    assert response.status_code == 400


@pytest.mark.parametrize(
    "mutate",
    [
        lambda payload: payload.pop("region"),
        lambda payload: payload.update(year=1999),
        lambda payload: payload["features"].update(ipp_totl=1.0),  # опечатка в названии признака
        lambda payload: payload["features"].update(ipp_total="abc"),
    ],
    ids=["no_region", "year_out_of_range", "unknown_feature", "feature_not_a_number"],
)
def test_forward_invalid_input_returns_422(client, auth_headers, make_payload, mutate):
    payload = make_payload()
    mutate(payload)
    response = client.post("/forward", json=payload, headers=auth_headers)
    assert response.status_code == 422


def test_forward_without_token_returns_401(client, make_payload):
    response = client.post("/forward", json=make_payload())
    assert response.status_code == 401


def test_forward_with_garbage_token_returns_401(client, make_payload):
    response = client.post("/forward", json=make_payload(), headers={"Authorization": "Bearer abc"})
    assert response.status_code == 401


def test_forward_with_expired_token_returns_401(client, make_payload):
    expired = jwt.encode(
        {"sub": "1", "exp": datetime.now(timezone.utc) - timedelta(minutes=1)},
        settings.jwt_secret,
        algorithm=settings.jwt_algorithm,
    )
    response = client.post("/forward", json=make_payload(), headers={"Authorization": f"Bearer {expired}"})
    assert response.status_code == 401


def test_forward_with_wrong_signature_returns_401(client, make_payload):
    forged = jwt.encode(
        {"sub": "1", "exp": datetime.now(timezone.utc) + timedelta(minutes=10)},
        "another-secret-key-that-is-also-long-enough",
        algorithm=settings.jwt_algorithm,
    )
    response = client.post("/forward", json=make_payload(), headers={"Authorization": f"Bearer {forged}"})
    assert response.status_code == 401


def test_login_returns_token_with_user_id_and_expiry(client):
    response = client.post(
        "/auth/token", data={"username": settings.api_username, "password": settings.api_password}
    )

    assert response.status_code == 200
    body = response.json()
    assert body["token_type"] == "bearer"
    claims = jwt.decode(body["access_token"], settings.jwt_secret, algorithms=[settings.jwt_algorithm])
    assert claims["sub"] == "1"
    assert "exp" in claims


def test_login_with_wrong_password_returns_401(client):
    response = client.post("/auth/token", data={"username": settings.api_username, "password": "wrong"})
    assert response.status_code == 401