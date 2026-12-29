"""Límites de Postgres para los datos que llegan de un request.

Un valor que la columna o la consulta no acepta hace fallar a la base y termina en un 500.
Cada límite se define una sola vez, por tipo de dato; los recursos nuevos usan estos tipos
en vez de repetir la validación en cada endpoint.
"""

from typing import Annotated

from fastapi import Query
from pydantic import Field

ID_MINIMO, ID_MAXIMO = -2_147_483_648, 2_147_483_647  # Integer: 32 bits
OFFSET_MAXIMO = 9_223_372_036_854_775_807  # OFFSET de Postgres: bigint, 64 bits


def id_puede_existir(valor: int) -> bool:
    """Dice si el id entra en una columna Integer.

    No es una validación del parámetro porque un id que no puede existir responde 404, como
    cualquier otro inexistente, y no 422.
    """
    return ID_MINIMO <= valor <= ID_MAXIMO


# `offset` de un listado. Fuera de rango responde 422. `limit` no lo necesita: se acota.
Offset = Annotated[int, Query(ge=0, le=OFFSET_MAXIMO)]

# Texto que se guarda en la base: Postgres no admite el carácter NUL. Responde 422.
Texto = Annotated[str, Field(pattern=r"^[^\x00]*$")]

# Igual que `Texto`, con al menos un carácter que no sea un blanco: para nombres y títulos.
# No recorta: lo que se acepta se guarda como llegó.
TextoVisible = Annotated[str, Field(pattern=r"^[^\x00]*[^\s\x00][^\x00]*$")]
