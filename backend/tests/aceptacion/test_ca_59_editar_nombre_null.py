"""Criterios CA-59-1 y CA-59-2: editar un item con `name: null` da 422, no 500.

Inocuas contra producción: crean un item con prefijo `aceptacion-` y lo borran al terminar.
"""

from collections.abc import Iterator

import httpx
import pytest


@pytest.fixture
def item(api: httpx.Client) -> Iterator[dict]:
    creado = api.post(
        "/api/items", json={"name": "aceptacion-59-original", "description": "original"}
    )
    assert creado.status_code == 201
    datos = creado.json()
    try:
        yield datos
    finally:
        api.delete(f"/api/items/{datos['id']}")


def test_ca_59_1_patch_con_name_null_responde_422_y_no_cambia_el_item(
    api: httpx.Client, item: dict
) -> None:
    """Dado un item existente, cuando se hace PATCH /api/items/{id} con {"name": null},
    entonces responde 422 y el item no cambia."""
    # Dado
    ruta = f"/api/items/{item['id']}"
    # Cuando
    respuesta = api.patch(ruta, json={"name": None})
    # Entonces
    assert respuesta.status_code == 422
    leido = api.get(ruta).json()
    assert leido["name"] == "aceptacion-59-original"
    assert leido["description"] == "original"


def test_ca_59_2_patch_solo_con_description_responde_200_y_conserva_el_nombre(
    api: httpx.Client, item: dict
) -> None:
    """Dado un item existente, cuando se hace PATCH /api/items/{id} solo con description,
    entonces responde 200 y conserva el nombre."""
    # Dado
    ruta = f"/api/items/{item['id']}"
    # Cuando
    respuesta = api.patch(ruta, json={"description": "aceptacion-nueva"})
    # Entonces
    assert respuesta.status_code == 200
    assert respuesta.json()["name"] == "aceptacion-59-original"
    assert respuesta.json()["description"] == "aceptacion-nueva"
