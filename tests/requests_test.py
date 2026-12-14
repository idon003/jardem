def request_body(catalog) -> dict:
    return {
        "category_id": catalog["category_id"],
        "city_id": catalog["city_id"],
        "title": "Clean the flat",
        "description": "Two rooms",
        "budget": "15000.00",
    }


async def test_create_and_read_request(client, make_user, catalog):
    customer = await make_user()

    created = await client.post("/requests", headers=customer, json=request_body(catalog))

    assert created.status_code == 201
    assert created.json()["status"] == "open"
    listed = await client.get("/requests")
    assert [item["id"] for item in listed.json()] == [created.json()["id"]]
    found = await client.get(f"/requests/{created.json()['id']}")
    assert found.status_code == 200


async def test_invalid_request_is_rejected(client, make_user, catalog):
    customer = await make_user()

    for change in ({"title": "   "}, {"budget": "99999999999.00"}, {"budget": "1.001"}):
        response = await client.post(
            "/requests", headers=customer, json={**request_body(catalog), **change}
        )
        assert response.status_code == 422, change
