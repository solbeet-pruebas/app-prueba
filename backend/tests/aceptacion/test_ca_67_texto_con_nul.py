r"""Criterio del issue #67 (y de #46 y #68, la misma falla): un texto con el carácter NUL
(`\u0000`) responde 422, no 500. Vale para `name` y `description`, al crear y al editar.

Inocuas contra producción: usan el prefijo `aceptacion-` y borran lo que crean.
"""

from collections.abc import Iterator

import httpx
import pytest


@pytest.fixture
def item(api: httpx.Client) -> Iterator[dict]:
    creado = api.post(
        "/api/items", json={"name": "aceptacion-67-original", "description": "original"}
    )
    assert creado.status_code == 201
    datos = creado.json()
    try:
        yield datos
    finally:
        api.delete(f"/api/items/{datos['id']}")


@pytest.mark.parametrize(
    "cuerpo",
    [
        {"name": "aceptacion-67-a\x00b"},
        {"name": "aceptacion-67", "description": "a\x00b"},
    ],
    ids=["name", "description"],
)
def test_ca_67_1_crear_con_nul_responde_422(api: httpx.Client, cuerpo: dict) -> None:
    """Dado que la API está corriendo, cuando se hace POST /api/items con un carácter NUL en
    un texto, entonces responde 422 y el error señala el campo."""
    # Cuando
    respuesta = api.post("/api/items", json=cuerpo)
    if respuesta.status_code == 201:  # no debería: si se creó, no dejarlo en el ambiente
        api.delete(f"/api/items/{respuesta.json()['id']}")
    # Entonces
    assert respuesta.status_code == 422
    assert respuesta.json()["detail"][0]["loc"] == ["body", list(cuerpo)[-1]]


@pytest.mark.parametrize("campo", ["name", "description"])
def test_ca_67_2_editar_con_nul_responde_422_y_no_cambia_el_item(
    api: httpx.Client, item: dict, campo: str
) -> None:
    """Dado un item existente, cuando se hace PATCH /api/items/{id} con un carácter NUL en un
    texto, entonces responde 422 y el item no cambia."""
    # Dado
    ruta = f"/api/items/{item['id']}"
    # Cuando
    respuesta = api.patch(ruta, json={campo: "a\x00b"})
    # Entonces
    assert respuesta.status_code == 422
    assert api.get(ruta).json() == item
