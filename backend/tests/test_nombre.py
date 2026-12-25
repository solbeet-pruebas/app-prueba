"""Tests de GET /api/nombre."""

from fastapi.testclient import TestClient

from app.config import Settings


def test_nombre_devuelve_el_de_la_configuracion(client: TestClient, settings: Settings) -> None:
    response = client.get("/api/nombre")
    assert response.status_code == 200
    assert response.json() == {"nombre": settings.app_name}
