"""GET /api/nombre: el nombre de la app, el mismo que usa la documentación de la API."""

from fastapi import APIRouter, Request

router = APIRouter(prefix="/api", tags=["nombre"])


@router.get("/nombre")
def nombre(request: Request) -> dict[str, str]:
    """Nombre configurado de la app que está respondiendo."""
    return {"nombre": request.app.state.settings.app_name}
