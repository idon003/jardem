async def test_offer_rules(client, make_user, make_provider, make_request, make_offer):
    customer, stranger = await make_user(), await make_user()
    provider, rival = await make_provider(), await make_provider()
    request_id = await make_request(customer)
    url = f"/requests/{request_id}/offers"
    body = {"proposed_price": "12000.00"}

    no_profile = await client.post(url, headers=stranger, json=body)
    assert no_profile.status_code == 404

    await client.post("/providers", headers=customer, json={})
    own_request = await client.post(url, headers=customer, json=body)
    assert own_request.status_code == 403

    offer_id = await make_offer(provider, request_id)
    duplicate = await client.post(url, headers=provider, json=body)
    assert duplicate.status_code == 409
    await make_offer(rival, request_id)

    assert len((await client.get(url, headers=customer)).json()) == 2
    assert [o["id"] for o in (await client.get(url, headers=provider)).json()] == [offer_id]
    assert (await client.get(url, headers=stranger)).status_code == 403

    edit = {"proposed_price": "11000.00"}
    assert (await client.patch(f"/offers/{offer_id}", headers=rival, json=edit)).status_code == 403
    edited = await client.patch(f"/offers/{offer_id}", headers=provider, json=edit)
    assert edited.json()["proposed_price"] == "11000.00"
    assert len((await client.get("/offers/me", headers=provider)).json()) == 1


async def test_accept_then_complete(client, make_user, make_provider, make_request, make_offer):
    customer = await make_user()
    provider, rival = await make_provider(), await make_provider()
    request_id = await make_request(customer)
    offer_id = await make_offer(provider, request_id)
    rival_offer_id = await make_offer(rival, request_id)
    complete = f"/requests/{request_id}/complete"

    assert (await client.post(complete, headers=customer)).status_code == 409
    assert (await client.post(f"/offers/{offer_id}/accept", headers=rival)).status_code == 403

    accepted = await client.post(f"/offers/{offer_id}/accept", headers=customer)
    assert accepted.json()["status"] == "accepted"
    offers = await client.get(f"/requests/{request_id}/offers", headers=customer)
    statuses = {o["id"]: o["status"] for o in offers.json()}
    assert statuses == {offer_id: "accepted", rival_offer_id: "rejected"}
    assert (await client.get(f"/requests/{request_id}")).json()["status"] == "in_progress"
    assert (await client.post(f"/requests/{request_id}/cancel", headers=customer)).status_code == 409

    completed = await client.post(complete, headers=customer)
    assert completed.json()["status"] == "completed"
    assert (await client.post(complete, headers=customer)).status_code == 409
    profile = await client.get("/providers/me", headers=provider)
    assert profile.json()["completed_requests"] == 1


async def test_reject_and_cancel(client, make_user, make_provider, make_request, make_offer):
    customer = await make_user()
    provider, rival = await make_provider(), await make_provider()
    request_id = await make_request(customer)
    offer_id = await make_offer(provider, request_id)
    await make_offer(rival, request_id)

    rejected = await client.post(f"/offers/{offer_id}/reject", headers=customer)
    assert rejected.json()["status"] == "rejected"
    assert (await client.post(f"/offers/{offer_id}/accept", headers=customer)).status_code == 409

    await client.post(f"/requests/{request_id}/cancel", headers=customer)
    offers = await client.get(f"/requests/{request_id}/offers", headers=customer)
    assert {o["status"] for o in offers.json()} == {"rejected"}
