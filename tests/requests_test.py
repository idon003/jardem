from tests.conftest import request_body


async def test_create_and_read_request(client, make_user, make_request):
    customer = await make_user()

    request_id = await make_request(customer)

    listed = await client.get("/requests")
    assert [item["id"] for item in listed.json()] == [request_id]
    found = await client.get(f"/requests/{request_id}")
    assert found.json()["status"] == "open"


async def test_invalid_request_is_rejected(client, make_user, catalog):
    customer = await make_user()

    for change in ({"title": "   "}, {"budget": "99999999999.00"}, {"budget": "1.001"}):
        response = await client.post(
            "/requests", headers=customer, json={**request_body(catalog), **change}
        )
        assert response.status_code == 422, change


async def test_filters_and_own_requests(client, make_user, make_request, catalog):
    customer, other = await make_user(), await make_user()
    request_id = await make_request(customer)

    matching = await client.get("/requests", params={"city_id": catalog["city_id"]})
    empty = await client.get("/requests", params={"city_id": catalog["category_id"]})
    mine = await client.get("/requests/me", headers=customer)
    theirs = await client.get("/requests/me", headers=other)

    assert [item["id"] for item in matching.json()] == [request_id]
    assert empty.json() == []
    assert [item["id"] for item in mine.json()] == [request_id]
    assert theirs.json() == []


async def test_only_owner_edits_and_cancels(client, make_user, make_request):
    customer, stranger = await make_user(), await make_user()
    url = f"/requests/{await make_request(customer)}"

    assert (await client.patch(url, headers=stranger, json={"title": "x"})).status_code == 403
    assert (await client.post(f"{url}/cancel", headers=stranger)).status_code == 403

    edited = await client.patch(url, headers=customer, json={"title": "New title"})
    assert edited.json()["title"] == "New title"
    cancelled = await client.post(f"{url}/cancel", headers=customer)
    assert cancelled.json()["status"] == "cancelled"
    assert (await client.patch(url, headers=customer, json={"title": "x"})).status_code == 409
    assert (await client.get("/requests")).json() == []
