from functools import lru_cache
from typing import Annotated

from fastapi import Depends

from app.features.items.repository import ItemRepository
from app.features.items.service import ItemService


@lru_cache
def get_item_repository() -> ItemRepository:
    """One shared in-memory repository. With a database, build it per request instead."""
    return ItemRepository()


def get_item_service(
    repo: Annotated[ItemRepository, Depends(get_item_repository)],
) -> ItemService:
    return ItemService(repo)


ItemServiceDep = Annotated[ItemService, Depends(get_item_service)]
