"""Criterio del issue #66: listar items con un offset enorme responde 422, no 500.

Inocuas contra producción: solo leen, no escriben datos.
"""

import httpx

OFFSET_MAXIMO = 9_223_372_036_854_775_807  # el mayor que acepta Postgres (bigint)


def test_ca_66_1_un_offset_que_no_entra_en_la_base_responde_422(api: httpx.Client) -> None:
    """Dado que la API está corriendo, cuando se hace GET /api/items con un offset mayor al
    que acepta la base, entonces responde 422; con el máximo responde 200 y una lista vacía."""
    # Dado
    ruta = "/api/items"
    # Cuando
    del_issue = api.get(ruta, params={"offset": "99999999999999999999"})
    pasado_por_uno = api.get(ruta, params={"offset": OFFSET_MAXIMO + 1})
    maximo = api.get(ruta, params={"offset": OFFSET_MAXIMO})
    # Entonces
    assert (del_issue.status_code, pasado_por_uno.status_code) == (422, 422)
    assert (maximo.status_code, maximo.json()) == (200, [])
