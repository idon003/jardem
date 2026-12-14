async def test_only_admin_manages_catalog(client, make_user):
    body = {"name": "Cleaning", "slug": "cleaning"}

    anonymous = await client.post("/categories", json=body)
    regular = await client.post("/categories", headers=await make_user(), json=body)

    assert anonymous.status_code == 401
    assert regular.status_code == 403


async def test_duplicate_and_deactivation(client, catalog):
    duplicate = await client.post(
        "/cities", headers=catalog["admin"], json={"name": "Almaty"}
    )
    assert duplicate.status_code == 409

    disabled = await client.patch(
        f"/cities/{catalog['city_id']}",
        headers=catalog["admin"],
        json={"is_active": False},
    )
    assert disabled.status_code == 200
    assert (await client.get("/cities")).json() == []

    null = await client.patch(
        f"/cities/{catalog['city_id']}",
        headers=catalog["admin"],
        json={"is_active": None},
    )
    assert null.status_code == 422
