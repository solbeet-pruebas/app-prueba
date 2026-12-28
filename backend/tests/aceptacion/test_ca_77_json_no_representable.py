r"""Criterio del issue #77: un cuerpo JSON con un valor que no se puede repetir en la respuesta
responde 422, no 500. Son dos: un sustituto Unicode suelto (`"\ud800"`), que no existe en UTF-8,
y los números `NaN` e `Infinity`, que no existen en JSON.

La validación ya los rechazaba; fallaba escribir el error, que incluye el valor recibido.

Inocuas contra producción: ningún pedido llega a guardar algo; si se guardara, se borra.
"""

from collections.abc import Iterator

import httpx
import pytest

JSON = {"content-type": "application/json"}
# Texto y no `json=`: httpx no deja escribir estos valores.
VALORES = pytest.mark.parametrize(
    "valor",
    [r'"\ud800"', "NaN", "Infinity", "-Infinity", r'{"\ud800": [NaN]}'],
    ids=["surrogate", "nan", "infinity", "menos-infinity", "anidado"],
)


@pytest.fixture
def item(api: httpx.Client) -> Iterator[dict]:
    creado = api.post("/api/items", json={"name": "aceptacion-77-original"})
    assert creado.status_code == 201
    datos = creado.json()
    try:
        yield datos
    finally:
        api.delete(f"/api/items/{datos['id']}")


@VALORES
@pytest.mark.parametrize("campo", ["name", "description"])
def test_ca_77_1_crear_con_un_valor_no_representable_responde_422(
    api: httpx.Client, campo: str, valor: str
) -> None:
    """Dado que la API está corriendo, cuando se hace POST /api/items con un valor que no se
    puede repetir en la respuesta, entonces responde 422 y el error señala el campo."""
    # Dado
    otros = "" if campo == "name" else '"name": "aceptacion-77", '
    # Cuando
    respuesta = api.post("/api/items", content=f'{{{otros}"{campo}": {valor}}}', headers=JSON)
    if respuesta.status_code == 201:  # no debería: si se creó, no dejarlo en el ambiente
        api.delete(f"/api/items/{respuesta.json()['id']}")
    # Entonces
    assert respuesta.status_code == 422
    assert respuesta.json()["detail"][0]["loc"] == ["body", campo]


@VALORES
def test_ca_77_1_editar_con_un_valor_no_representable_responde_422_y_no_cambia_el_item(
    api: httpx.Client, item: dict, valor: str
) -> None:
    """Dado un item existente, cuando se hace PATCH /api/items/{id} con un valor que no se puede
    repetir en la respuesta, entonces responde 422 y el item no cambia."""
    # Dado
    ruta = f"/api/items/{item['id']}"
    # Cuando
    respuesta = api.patch(ruta, content=f'{{"name": {valor}}}', headers=JSON)
    # Entonces
    assert respuesta.status_code == 422
    assert respuesta.json()["detail"][0]["loc"] == ["body", "name"]
    assert api.get(ruta).json() == item
