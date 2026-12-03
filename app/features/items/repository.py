from datetime import UTC, datetime
from itertools import count
from typing import Any

from app.features.items.schemas import ItemCreate, ItemRead


class ItemRepository:
    """In-memory storage. This is the seam for a real database.

    When you add a DB, replace the internals of these methods and keep the signatures.
    The service and router should not need to change.
    """

    def __init__(self) -> None:
        self._rows: dict[int, ItemRead] = {}
        self._ids = count(1)

    async def list_all(self) -> list[ItemRead]:
        return list(self._rows.values())

    async def get(self, item_id: int) -> ItemRead | None:
        return self._rows.get(item_id)

    async def add(self, data: ItemCreate) -> ItemRead:
        now = datetime.now(UTC)
        item = ItemRead(id=next(self._ids), created_at=now, updated_at=now, **data.model_dump())
        self._rows[item.id] = item
        return item

    async def update(self, item_id: int, changes: dict[str, Any]) -> ItemRead | None:
        current = self._rows.get(item_id)
        if current is None:
            return None
        updated = current.model_copy(update={**changes, "updated_at": datetime.now(UTC)})
        self._rows[item_id] = updated
        return updated

    async def delete(self, item_id: int) -> bool:
        return self._rows.pop(item_id, None) is not None
