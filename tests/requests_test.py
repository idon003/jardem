async def login(client) -> dict[str, str]:
    credentials = {"phone_number": "+77771234511", "password": "StrongPass123"}
    await client.post(
        "/register", json={**credentials, "first_name": "Test", "last_name": "User"}
    )
    response = await client.post("/login", json=credentials)
    return {"Authorization": f"Bearer {response.json()['access_token']}"}


async def test_create_and_read_request(client):
    headers = await login(client)
    category = await client.post(
        "/categories", json={"name": "Cleaning", "slug": "cleaning"}
    )
    city = await client.post("/cities", json={"name": "Almaty"})

    created = await client.post(
        "/requests",
        headers=headers,
        json={
            "category_id": category.json()["id"],
            "city_id": city.json()["id"],
            "title": "Clean the flat",
            "description": "Two rooms",
            "budget": "15000.00",
        },
    )

    assert created.status_code == 201
    assert created.json()["status"] == "open"
    listed = await client.get("/requests")
    assert [item["id"] for item in listed.json()] == [created.json()["id"]]
    found = await client.get(f"/requests/{created.json()['id']}")
    assert found.status_code == 200


async def test_create_provider_profile_once(client):
    headers = await login(client)

    first = await client.post("/providers", headers=headers, json={})
    second = await client.post("/providers", headers=headers, json={})

    assert first.status_code == 201
    assert second.status_code == 409
