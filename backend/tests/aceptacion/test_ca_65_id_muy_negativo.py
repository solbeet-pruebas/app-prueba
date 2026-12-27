"""Criterio del issue #65 (y de #69, la misma falla): un id muy negativo responde 404, no 500.

Inocuas contra producción: solo piden un id que no puede existir; no crean ni cambian datos.
"""

import httpx

# -99999999999 es el de los issues: en Postgres no entra en `items.id` (32 bits), pero SQLite
# sí lo consulta. El otro no entra en ninguna de las dos y hace fallar la prueba también ahí.
IDS_MUY_NEGATIVOS = ("-99999999999", "-99999999999999999999")


def test_ca_65_1_un_id_muy_negativo_responde_404(api: httpx.Client) -> None:
    """Dado que la API está corriendo, cuando se hace GET, PATCH y DELETE sobre
    /api/items/{id} con un id muy negativo, entonces los tres responden 404."""
    for id_negativo in IDS_MUY_NEGATIVOS:
        # Dado
        ruta = f"/api/items/{id_negativo}"
        # Cuando
        respuestas = (
            api.get(ruta),
            api.patch(ruta, json={"name": "aceptacion-id-negativo"}),
            api.delete(ruta),
        )
        # Entonces
        assert [r.status_code for r in respuestas] == [404, 404, 404], id_negativo
