import pytest


def test_history_without_token_returns_401(client):
    response = client.get("/history")
    assert response.status_code == 401


def test_history_pages_have_no_gaps_or_repeats(client, auth_headers, create_record):
    for year in range(2020, 2025):  # пять записей
        create_record(year=year)

    first = client.get("/history", params={"limit": 2, "offset": 0}, headers=auth_headers).json()
    second = client.get("/history", params={"limit": 2, "offset": 2}, headers=auth_headers).json()

    assert [item["id"] for item in first] == [1, 2]
    assert [item["id"] for item in second] == [3, 4]


def test_history_filter_is_applied_before_pagination(client, auth_headers, create_record):
    for year in (2022, 2023, 2024):
        create_record(region="Республика Татарстан", year=year)
    for year in (2023, 2024):
        create_record(region="Мурманская область", year=year)

    response = client.get(
        "/history",
        params={"region": "Республика Татарстан", "limit": 2, "offset": 2},
        headers=auth_headers,
    )

    items = response.json()
    assert len(items) == 1  # из трех записей региона на второй странице осталась одна
    assert items[0]["region"] == "Республика Татарстан"
    assert items[0]["year"] == 2024


def test_history_without_matches_returns_empty_list(client, auth_headers, create_record):
    create_record()
    response = client.get("/history", params={"region": "Нет такого региона"}, headers=auth_headers)
    assert response.status_code == 200
    assert response.json() == []


@pytest.mark.parametrize("params", [{"limit": 0}, {"limit": -1}, {"offset": -1}])
def test_history_invalid_pagination_returns_422(client, auth_headers, params):
    response = client.get("/history", params=params, headers=auth_headers)
    assert response.status_code == 422


def test_delete_without_token_returns_401_and_keeps_data(client, auth_headers, create_record):
    history_id = create_record()

    response = client.delete(f"/history/{history_id}")

    assert response.status_code == 401
    items = client.get("/history", headers=auth_headers).json()
    assert [item["id"] for item in items] == [history_id]


def test_delete_removes_record(client, auth_headers, create_record):
    history_id = create_record()

    response = client.delete(f"/history/{history_id}", headers=auth_headers)

    assert response.status_code == 204
    assert client.get("/history", headers=auth_headers).json() == []
    assert client.delete(f"/history/{history_id}", headers=auth_headers).status_code == 404


def test_delete_missing_record_returns_404(client, auth_headers):
    response = client.delete("/history/9999", headers=auth_headers)
    assert response.status_code == 404