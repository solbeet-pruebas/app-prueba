"""Tests del CRUD de ejemplo `items`."""

from fastapi.testclient import TestClient
from sqlalchemy import Engine
from sqlalchemy.orm import Session

from app.items.models import Item
from app.items.router import id_puede_existir


def test_id_mayor_al_entero_de_la_base_no_puede_existir() -> None:
    """El id es un entero de 32 bits en Postgres: 2147483648 no entra."""
    assert id_puede_existir(2_147_483_647) is True
    assert id_puede_existir(2_147_483_648) is False
    assert id_puede_existir(99999999999999999999) is False


def test_error_de_validacion_repite_el_valor_recibido(client: TestClient) -> None:
    """El 422 conserva el formato de FastAPI; lo que no se puede escribir va como texto."""
    normal = client.post("/api/items", json={"name": ["ñandú", 1.5, None]})
    assert normal.status_code == 422
    assert normal.json()["detail"][0]["input"] == ["ñandú", 1.5, None]

    raro = client.post(
        "/api/items",
        content=r'{"name": {"a\ud800": [NaN, -Infinity]}}',
        headers={"content-type": "application/json"},
    )
    assert raro.status_code == 422
    assert raro.json()["detail"][0]["input"] == {r"a\ud800": ["nan", "-inf"]}


def test_create_and_get_item(client: TestClient) -> None:
    created = client.post("/api/items", json={"name": "Primero", "description": "desc"})
    assert created.status_code == 201
    body = created.json()
    assert body["name"] == "Primero"
    assert body["id"] > 0

    fetched = client.get(f"/api/items/{body['id']}")
    assert fetched.status_code == 200
    assert fetched.json() == body


def test_list_items(client: TestClient) -> None:
    client.post("/api/items", json={"name": "a"})
    client.post("/api/items", json={"name": "b"})
    response = client.get("/api/items")
    assert response.status_code == 200
    assert [item["name"] for item in response.json()] == ["b", "a"]


def test_create_rejects_empty_name(client: TestClient) -> None:
    response = client.post("/api/items", json={"name": ""})
    assert response.status_code == 422


def test_update_item_partially(client: TestClient) -> None:
    item = client.post("/api/items", json={"name": "viejo", "description": "queda"}).json()
    response = client.patch(f"/api/items/{item['id']}", json={"name": "nuevo"})
    assert response.status_code == 200
    assert response.json()["name"] == "nuevo"
    assert response.json()["description"] == "queda"


def test_update_rejects_null_name_and_points_to_the_field(client: TestClient) -> None:
    item = client.post("/api/items", json={"name": "viejo"}).json()
    response = client.patch(f"/api/items/{item['id']}", json={"name": None})
    assert response.status_code == 422
    assert response.json()["detail"][0]["loc"] == ["body", "name"]


def test_delete_item(client: TestClient) -> None:
    item = client.post("/api/items", json={"name": "borrar"}).json()
    assert client.delete(f"/api/items/{item['id']}").status_code == 204
    assert client.get(f"/api/items/{item['id']}").status_code == 404


def test_missing_item_returns_404(client: TestClient) -> None:
    assert client.get("/api/items/9999").status_code == 404
    assert client.patch("/api/items/9999", json={"name": "x"}).status_code == 404
    assert client.delete("/api/items/9999").status_code == 404


def test_list_items_limit_grande_devuelve_exactamente_500(
    client: TestClient, engine: Engine
) -> None:
    """Con más de 500 items en la base de prueba, limit=1000 devuelve exactamente 500."""
    with Session(engine) as session:
        session.add_all(Item(name=f"item-{n}") for n in range(550))
        session.commit()
    response = client.get("/api/items", params={"limit": 1000})
    assert response.status_code == 200
    assert len(response.json()) == 500
