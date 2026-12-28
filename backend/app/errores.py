"""Respuesta de los errores de validación (422).

FastAPI repite en cada error el valor recibido. Hay valores que Python lee de un cuerpo JSON
pero no puede volver a escribir (`NaN`, `Infinity`, un sustituto Unicode suelto): el pedido ya
estaba rechazado y aun así terminaba en un 500 al armar la respuesta.
"""

import math
from typing import Any

from fastapi import Request
from fastapi.encoders import jsonable_encoder
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse


def _representable(valor: Any) -> Any:
    """Copia de `valor` que siempre se puede escribir como JSON en UTF-8.

    Un sustituto suelto queda como su escape (`\\ud800`) y un número no finito como texto
    (`nan`, `inf`). Lo demás no cambia.
    """
    if isinstance(valor, str):
        return valor.encode("utf-8", "backslashreplace").decode("utf-8")
    if isinstance(valor, float) and not math.isfinite(valor):
        return str(valor)
    if isinstance(valor, dict):
        return {_representable(clave): _representable(v) for clave, v in valor.items()}
    if isinstance(valor, list):
        return [_representable(v) for v in valor]
    return valor


async def responder_error_de_validacion(_: Request, exc: Exception) -> JSONResponse:
    """422 con el mismo formato que FastAPI, para cualquier valor que haya mandado el cliente."""
    assert isinstance(exc, RequestValidationError)
    return JSONResponse(
        status_code=422, content={"detail": _representable(jsonable_encoder(exc.errors()))}
    )
