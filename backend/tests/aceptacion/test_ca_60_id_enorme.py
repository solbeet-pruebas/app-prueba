"""Criterios CA-60-1 y CA-60-2: un id numérico que no puede existir responde 404, no 500.

Inocuas contra producción: solo piden un id que no puede existir; no crean ni cambian datos.
El criterio 3 del issue (un item existente sigue dando 200) ya lo cubre
`test_ca_1_3_un_item_creado_se_lee_y_se_borra`.
"""

import httpx

ID_ENORME = "99999999999999999999"


def test_ca_60_1_get_de_un_id_enorme_responde_404(api: httpx.Client) -> None:
    """Dado que la API está corriendo, cuando se hace GET /api/items/99999999999999999999,
    entonces responde 404."""
    # Dado
    ruta = f"/api/items/{ID_ENORME}"
    # Cuando
    respuesta = api.get(ruta)
    # Entonces
    assert respuesta.status_code == 404


def test_ca_60_2_patch_y_delete_de_un_id_enorme_responden_404(api: httpx.Client) -> None:
    """Dado que la API está corriendo, cuando se hace PATCH y DELETE sobre
    /api/items/99999999999999999999, entonces ambos responden 404."""
    # Dado
    ruta = f"/api/items/{ID_ENORME}"
    # Cuando
    patch = api.patch(ruta, json={"name": "aceptacion-id-enorme"})
    delete = api.delete(ruta)
    # Entonces
    assert (patch.status_code, delete.status_code) == (404, 404)
