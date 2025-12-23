from fastapi.testclient import TestClient


def test_get_orders_returns_empty_list(client: TestClient):
    response = client.get("/orders")
    assert response.status_code == 200
    assert response.json() == {"orders": []}
