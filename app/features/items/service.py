from typing import Literal

from app.core.pagination import Page, PageParams, slice_page
from app.features.items.exceptions import ItemNotFoundError
from app.features.items.repository import ItemRepository
from app.features.items.schemas import ItemCreate, ItemRead, ItemUpdate


class ItemService:
    """Business logic. Talks to the repository, never to HTTP."""

    def __init__(self, repo: ItemRepository) -> None:
        self.repo = repo

    async def get_page(
        self,
        params: PageParams,
        *,
        q: str | None = None,
        sort_by: Literal["created_at", "title"] = "created_at",
        order: Literal["asc", "desc"] = "desc",
    ) -> Page[ItemRead]:
        items = await self.repo.list_all()
        if q:
            needle = q.lower()
            items = [i for i in items if needle in i.title.lower()]
        reverse = order == "desc"
        if sort_by == "title":
            items.sort(key=lambda i: i.title.lower(), reverse=reverse)
        else:
            items.sort(key=lambda i: i.created_at, reverse=reverse)
        window, total = slice_page(items, params)
        return Page[ItemRead].of(window, total, params)

    async def get(self, item_id: int) -> ItemRead:
        item = await self.repo.get(item_id)
        if item is None:
            raise ItemNotFoundError()
        return item

    async def create(self, data: ItemCreate) -> ItemRead:
        return await self.repo.add(data)

    async def update(self, item_id: int, data: ItemUpdate) -> ItemRead:
        updated = await self.repo.update(item_id, data.model_dump(exclude_unset=True))
        if updated is None:
            raise ItemNotFoundError()
        return updated

    async def delete(self, item_id: int) -> None:
        if not await self.repo.delete(item_id):
            raise ItemNotFoundError()
