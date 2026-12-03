"""Usage: make feature name=orders

Creates app/features/<name>/ (CRUD with an in-memory repository) plus a test file.
No manual registration needed: auto-discovery picks up the router.
"""

import re
import sys
from pathlib import Path
from string import Template

ROOT = Path(__file__).resolve().parent.parent

TEMPLATES: dict[str, str] = {
    "__init__.py": "",
    "schemas.py": '''from datetime import datetime

from pydantic import BaseModel, Field


class ${Class}Create(BaseModel):
    name: str = Field(min_length=1, max_length=255)


class ${Class}Update(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=255)


class ${Class}Read(BaseModel):
    id: int
    name: str
    created_at: datetime
    updated_at: datetime
''',
    "exceptions.py": '''from app.core.exceptions import NotFoundError


class ${Class}NotFoundError(NotFoundError):
    code = "${singular}_not_found"
    message = "${Class} not found"
''',
    "repository.py": '''from datetime import UTC, datetime
from itertools import count
from typing import Any

from app.features.${name}.schemas import ${Class}Create, ${Class}Read


class ${Class}Repository:
    """In-memory storage. Replace the internals with a real DB later; keep the signatures."""

    def __init__(self) -> None:
        self._rows: dict[int, ${Class}Read] = {}
        self._ids = count(1)

    async def list_all(self) -> list[${Class}Read]:
        return list(self._rows.values())

    async def get(self, obj_id: int) -> ${Class}Read | None:
        return self._rows.get(obj_id)

    async def add(self, data: ${Class}Create) -> ${Class}Read:
        now = datetime.now(UTC)
        obj = ${Class}Read(id=next(self._ids), created_at=now, updated_at=now, **data.model_dump())
        self._rows[obj.id] = obj
        return obj

    async def update(self, obj_id: int, changes: dict[str, Any]) -> ${Class}Read | None:
        current = self._rows.get(obj_id)
        if current is None:
            return None
        updated = current.model_copy(update={**changes, "updated_at": datetime.now(UTC)})
        self._rows[obj_id] = updated
        return updated

    async def delete(self, obj_id: int) -> bool:
        return self._rows.pop(obj_id, None) is not None
''',
    "service.py": '''from app.core.pagination import Page, PageParams, slice_page
from app.features.${name}.exceptions import ${Class}NotFoundError
from app.features.${name}.repository import ${Class}Repository
from app.features.${name}.schemas import ${Class}Create, ${Class}Read, ${Class}Update


class ${Class}Service:
    def __init__(self, repo: ${Class}Repository) -> None:
        self.repo = repo

    async def get_page(self, params: PageParams) -> Page[${Class}Read]:
        items = await self.repo.list_all()
        items.sort(key=lambda i: i.created_at, reverse=True)
        window, total = slice_page(items, params)
        return Page[${Class}Read].of(window, total, params)

    async def get(self, obj_id: int) -> ${Class}Read:
        obj = await self.repo.get(obj_id)
        if obj is None:
            raise ${Class}NotFoundError()
        return obj

    async def create(self, data: ${Class}Create) -> ${Class}Read:
        return await self.repo.add(data)

    async def update(self, obj_id: int, data: ${Class}Update) -> ${Class}Read:
        updated = await self.repo.update(obj_id, data.model_dump(exclude_unset=True))
        if updated is None:
            raise ${Class}NotFoundError()
        return updated

    async def delete(self, obj_id: int) -> None:
        if not await self.repo.delete(obj_id):
            raise ${Class}NotFoundError()
''',
    "dependencies.py": '''from functools import lru_cache
from typing import Annotated

from fastapi import Depends

from app.features.${name}.repository import ${Class}Repository
from app.features.${name}.service import ${Class}Service


@lru_cache
def get_${singular}_repository() -> ${Class}Repository:
    return ${Class}Repository()


def get_${singular}_service(
    repo: Annotated[${Class}Repository, Depends(get_${singular}_repository)],
) -> ${Class}Service:
    return ${Class}Service(repo)


${Class}ServiceDep = Annotated[${Class}Service, Depends(get_${singular}_service)]
''',
    "router.py": '''from fastapi import APIRouter, status

from app.core.pagination import Page, PageDep
from app.features.${name}.dependencies import ${Class}ServiceDep
from app.features.${name}.schemas import ${Class}Create, ${Class}Read, ${Class}Update

router = APIRouter(prefix="/${name}", tags=["${name}"])


@router.get("")
async def list_${name}(service: ${Class}ServiceDep, params: PageDep) -> Page[${Class}Read]:
    return await service.get_page(params)


@router.post("", status_code=status.HTTP_201_CREATED)
async def create_${singular}(data: ${Class}Create, service: ${Class}ServiceDep) -> ${Class}Read:
    return await service.create(data)


@router.get("/{obj_id}")
async def get_${singular}(obj_id: int, service: ${Class}ServiceDep) -> ${Class}Read:
    return await service.get(obj_id)


@router.patch("/{obj_id}")
async def update_${singular}(
    obj_id: int, data: ${Class}Update, service: ${Class}ServiceDep
) -> ${Class}Read:
    return await service.update(obj_id, data)


@router.delete("/{obj_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_${singular}(obj_id: int, service: ${Class}ServiceDep) -> None:
    await service.delete(obj_id)
''',
}

TEST_TEMPLATE = '''from httpx import AsyncClient


async def test_create_and_list_${name}(client: AsyncClient) -> None:
    created = await client.post("/api/v1/${name}", json={"name": "sample"})
    assert created.status_code == 201

    listed = await client.get("/api/v1/${name}")
    assert listed.status_code == 200
    assert listed.json()["total"] >= 1


async def test_${singular}_not_found(client: AsyncClient) -> None:
    res = await client.get("/api/v1/${name}/999999")
    assert res.status_code == 404
    assert res.json()["error"]["code"] == "${singular}_not_found"
'''


def singularize(name: str) -> str:
    if name.endswith("ies") and len(name) > 3:
        return name[:-3] + "y"
    if name.endswith("s") and len(name) > 1:
        return name[:-1]
    return name


def main() -> None:
    if len(sys.argv) != 2 or not re.fullmatch(r"[a-z][a-z0-9_]*", sys.argv[1]):
        sys.exit("Usage: make feature name=orders   (lowercase snake_case, plural)")

    name = sys.argv[1]
    singular = singularize(name)
    cls = "".join(part.capitalize() for part in singular.split("_"))
    values = {"name": name, "singular": singular, "Class": cls}

    feature_dir = ROOT / "app" / "features" / name
    if feature_dir.exists():
        sys.exit(f"Feature '{name}' already exists.")

    feature_dir.mkdir(parents=True)
    for filename, template in TEMPLATES.items():
        (feature_dir / filename).write_text(Template(template).substitute(values))

    test_dir = ROOT / "tests" / "features" / name
    test_dir.mkdir(parents=True)
    (test_dir / f"test_{name}.py").write_text(Template(TEST_TEMPLATE).substitute(values))

    print(f"Created app/features/{name}/ and tests/features/{name}/")
    print(f"Endpoints: /api/v1/{name}  (restart the server to load it)")


if __name__ == "__main__":
    main()
