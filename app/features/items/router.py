from typing import Annotated, Literal

from fastapi import APIRouter, Query, status

from app.core.pagination import Page, PageDep
from app.features.items.dependencies import ItemServiceDep
from app.features.items.schemas import ItemCreate, ItemRead, ItemUpdate

router = APIRouter(prefix="/items", tags=["items"])


@router.get("")
async def list_items(
    service: ItemServiceDep,
    params: PageDep,
    q: Annotated[str | None, Query(max_length=100)] = None,
    sort_by: Literal["created_at", "title"] = "created_at",
    order: Literal["asc", "desc"] = "desc",
) -> Page[ItemRead]:
    return await service.get_page(params, q=q, sort_by=sort_by, order=order)


@router.post("", status_code=status.HTTP_201_CREATED)
async def create_item(data: ItemCreate, service: ItemServiceDep) -> ItemRead:
    return await service.create(data)


@router.get("/{item_id}")
async def get_item(item_id: int, service: ItemServiceDep) -> ItemRead:
    return await service.get(item_id)


@router.patch("/{item_id}")
async def update_item(item_id: int, data: ItemUpdate, service: ItemServiceDep) -> ItemRead:
    return await service.update(item_id, data)


@router.delete("/{item_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_item(item_id: int, service: ItemServiceDep) -> None:
    await service.delete(item_id)
