"""CRUD de ejemplo. Copiar este módulo como patrón para recursos nuevos."""

from typing import Annotated

from fastapi import APIRouter, HTTPException, Query, status
from sqlalchemy import select

from app.db import SessionDep
from app.items.models import Item
from app.items.schemas import ItemCreate, ItemRead, ItemUpdate

router = APIRouter(prefix="/api/items", tags=["items"])


ID_MAXIMO = 2_147_483_647  # `items.id` es un Integer de 32 bits en Postgres


def id_puede_existir(item_id: int) -> bool:
    """Dice si el id entra en la columna; si no entra, la base falla en vez de no encontrarlo."""
    return item_id <= ID_MAXIMO


def _get_or_404(session: SessionDep, item_id: int) -> Item:
    """Busca el item o responde 404 (también si el id es tan grande que no puede existir)."""
    item = session.get(Item, item_id) if id_puede_existir(item_id) else None
    if item is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Item no encontrado")
    return item


@router.get("", response_model=list[ItemRead])
def list_items(
    session: SessionDep,
    limit: Annotated[int, Query(ge=0)] = 100,
    offset: Annotated[int, Query(ge=0)] = 0,
) -> list[Item]:
    """Lista items ordenados por id. `limit` se acota a 500 para no traer tablas enteras.

    Un `limit` u `offset` negativo responde 422 (validación) en vez de fallar en la base.
    """
    stmt = select(Item).order_by(Item.id).limit(min(limit, 500)).offset(offset)
    return list(session.scalars(stmt))


@router.post("", response_model=ItemRead, status_code=status.HTTP_201_CREATED)
def create_item(payload: ItemCreate, session: SessionDep) -> Item:
    """Crea un item y lo devuelve con su id."""
    item = Item(**payload.model_dump())
    session.add(item)
    session.commit()
    session.refresh(item)
    return item


@router.get("/{item_id}", response_model=ItemRead)
def get_item(item_id: int, session: SessionDep) -> Item:
    """Devuelve un item o 404."""
    return _get_or_404(session, item_id)


@router.patch("/{item_id}", response_model=ItemRead)
def update_item(item_id: int, payload: ItemUpdate, session: SessionDep) -> Item:
    """Actualiza parcialmente un item o 404."""
    item = _get_or_404(session, item_id)
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(item, field, value)
    session.commit()
    session.refresh(item)
    return item


@router.delete("/{item_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_item(item_id: int, session: SessionDep) -> None:
    """Borra un item o 404."""
    item = _get_or_404(session, item_id)
    session.delete(item)
    session.commit()


def descuento(precio: int, porcentaje: int) -> int:
    """Precio con descuento. Prueba de V1: función nueva sin test (debe dar rojo)."""
    if porcentaje <= 0:
        return precio
    if porcentaje >= 100:
        return 0
    return precio - precio * porcentaje // 100
