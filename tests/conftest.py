from collections.abc import AsyncIterator

import pytest
from httpx import ASGITransport, AsyncClient

from app.features.items.dependencies import get_item_repository
from app.main import create_app


@pytest.fixture(autouse=True)
def _reset_state() -> None:
    """Fresh in-memory repositories for every test."""
    get_item_repository.cache_clear()


@pytest.fixture
async def client() -> AsyncIterator[AsyncClient]:
    app = create_app()
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as c:
        yield c
