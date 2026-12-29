r"""Criterio del issue #79: un nombre formado solo por espacios responde 422, como el vacío.
Vale para cualquier blanco (tabulación, salto de línea, espacio duro) y también al editar.

Inocuas contra producción: usan el prefijo `aceptacion-` y borran lo que crean.
"""

from collections.abc import Iterator

import httpx
import pytest

EN_BLANCO = pytest.mark.parametrize(
    "nombre",
    ["   ", "\t\n", "\u00a0\u2003"],
    ids=["espacios", "tabulacion-y-salto", "espacios-unicode"],
)


@pytest.fixture
def item(api: httpx.Client) -> Iterator[dict]:
    creado = api.post("/api/items", json={"name": "aceptacion-79-original"})
    assert creado.status_code == 201
    datos = creado.json()
    try:
        yield datos
    finally:
        api.delete(f"/api/items/{datos['id']}")


@EN_BLANCO
def test_ca_79_1_crear_con_un_nombre_en_blanco_responde_422(api: httpx.Client, nombre: str) -> None:
    """Dado que la API está corriendo, cuando se hace POST /api/items con un nombre formado solo
    por espacios, entonces responde 422 y el error señala el nombre."""
    # Cuando
    respuesta = api.post("/api/items", json={"name": nombre})
    if respuesta.status_code == 201:  # no debería: si se creó, no dejarlo en el ambiente
        api.delete(f"/api/items/{respuesta.json()['id']}")
    # Entonces
    assert respuesta.status_code == 422
    assert respuesta.json()["detail"][0]["loc"] == ["body", "name"]


@EN_BLANCO
def test_ca_79_1_editar_rechaza_solo_el_nombre_en_blanco(
    api: httpx.Client, item: dict, nombre: str
) -> None:
    """Dado un item existente, cuando se hace PATCH /api/items/{id} con un nombre formado solo
    por espacios, entonces responde 422 y el item no cambia; si además tiene texto, se guarda
    tal cual llegó."""
    # Dado
    ruta = f"/api/items/{item['id']}"
    con_texto = f"{nombre}aceptacion-79{nombre}"
    # Cuando
    respuesta = api.patch(ruta, json={"name": nombre})
    # Entonces
    assert respuesta.status_code == 422
    assert api.get(ruta).json() == item
    # Cuando
    aceptada = api.patch(ruta, json={"name": con_texto})
    # Entonces
    assert aceptada.status_code == 200
    assert api.get(ruta).json()["name"] == con_texto
