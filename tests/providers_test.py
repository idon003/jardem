async def test_provider_profile(client, make_user):
    headers = await make_user()
    assert (await client.get("/providers/me", headers=headers)).status_code == 404

    first = await client.post("/providers", headers=headers, json={})
    second = await client.post("/providers", headers=headers, json={})
    updated = await client.patch(
        "/providers/me", headers=headers, json={"description": "Plumber"}
    )
    public = await client.get(f"/providers/{first.json()['id']}")

    assert first.status_code == 201
    assert second.status_code == 409
    assert updated.status_code == 200
    assert public.json()["description"] == "Plumber"
