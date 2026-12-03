from httpx import AsyncClient


async def test_items_crud(client: AsyncClient) -> None:
    created = await client.post("/api/v1/items", json={"title": "First", "description": "hello"})
    assert created.status_code == 201
    item_id = created.json()["id"]

    fetched = await client.get(f"/api/v1/items/{item_id}")
    assert fetched.json()["title"] == "First"

    updated = await client.patch(f"/api/v1/items/{item_id}", json={"title": "Renamed"})
    assert updated.json()["title"] == "Renamed"
    assert updated.json()["description"] == "hello"

    deleted = await client.delete(f"/api/v1/items/{item_id}")
    assert deleted.status_code == 204

    missing = await client.get(f"/api/v1/items/{item_id}")
    assert missing.status_code == 404
    assert missing.json()["error"]["code"] == "item_not_found"


async def test_items_pagination_search_and_sort(client: AsyncClient) -> None:
    for title in ["banana", "apple", "cherry", "apple pie"]:
        await client.post("/api/v1/items", json={"title": title})

    page = await client.get("/api/v1/items", params={"size": 2, "page": 2})
    body = page.json()
    assert body["total"] == 4
    assert len(body["items"]) == 2

    search = await client.get("/api/v1/items", params={"q": "apple"})
    assert search.json()["total"] == 2

    ordered = await client.get("/api/v1/items", params={"sort_by": "title", "order": "asc"})
    assert [i["title"] for i in ordered.json()["items"]][0] == "apple"


async def test_validation_error_uses_standard_format(client: AsyncClient) -> None:
    res = await client.post("/api/v1/items", json={"title": ""})
    assert res.status_code == 422
    assert res.json()["error"]["code"] == "validation_error"
