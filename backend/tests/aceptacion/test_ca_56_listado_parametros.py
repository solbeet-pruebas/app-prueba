"""Criterios del issue #56: el listado de items valida `limit` y `offset`.

Inocuas contra producción: solo leen, no escriben datos.
"""

import httpx


def test_ca_56_1_limit_negativo_responde_422(api: httpx.Client) -> None:
    """Dado que la API está corriendo, cuando se hace GET /api/items?limit=-1,
    entonces responde 422."""
    # Dado
    ruta = "/api/items"
    # Cuando
    respuesta = api.get(ruta, params={"limit": -1})
    # Entonces
    assert respuesta.status_code == 422


def test_ca_56_2_offset_negativo_responde_422(api: httpx.Client) -> None:
    """Dado que la API está corriendo, cuando se hace GET /api/items?offset=-1,
    entonces responde 422."""
    # Dado
    ruta = "/api/items"
    # Cuando
    respuesta = api.get(ruta, params={"offset": -1})
    # Entonces
    assert respuesta.status_code == 422


def test_ca_56_3_limit_grande_sigue_respondiendo_200_y_acotado(api: httpx.Client) -> None:
    """Dado que la API está corriendo, cuando se hace GET /api/items?limit=1000, entonces
    responde 200 y devuelve a lo sumo 500 items."""
    # Dado
    ruta = "/api/items"
    # Cuando
    respuesta = api.get(ruta, params={"limit": 1000})
    # Entonces
    assert respuesta.status_code == 200
    assert len(respuesta.json()) <= 500
