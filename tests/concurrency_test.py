"""Real parallel requests against PostgreSQL: each one uses its own connection."""

import asyncio

import pytest

ROUNDS = range(5)


@pytest.mark.parametrize("attempt", ROUNDS)
async def test_only_one_offer_can_be_accepted(
    attempt, client, make_user, make_provider, make_request, make_offer
):
    customer = await make_user()
    request_id = await make_request(customer)
    offer_ids = [await make_offer(await make_provider(), request_id) for _ in range(3)]

    responses = await asyncio.gather(
        *(client.post(f"/offers/{i}/accept", headers=customer) for i in offer_ids)
    )

    assert sorted(r.status_code for r in responses) == [200, 409, 409]
    offers = await client.get(f"/requests/{request_id}/offers", headers=customer)
    statuses = sorted(o["status"] for o in offers.json())
    assert statuses == ["accepted", "rejected", "rejected"]


@pytest.mark.parametrize("attempt", ROUNDS)
async def test_no_pending_offer_survives_accept(
    attempt, client, make_user, make_provider, make_request, make_offer
):
    customer = await make_user()
    provider, late = await make_provider(), await make_provider()
    request_id = await make_request(customer)
    offer_id = await make_offer(provider, request_id)

    accepted, created = await asyncio.gather(
        client.post(f"/offers/{offer_id}/accept", headers=customer),
        client.post(
            f"/requests/{request_id}/offers",
            headers=late,
            json={"proposed_price": "1.00"},
        ),
    )

    assert accepted.status_code == 200
    # Either the late offer arrived first and got rejected, or it was refused.
    assert created.status_code in (201, 409)
    offers = await client.get(f"/requests/{request_id}/offers", headers=customer)
    assert "pending" not in {o["status"] for o in offers.json()}


@pytest.mark.parametrize("attempt", ROUNDS)
async def test_request_is_completed_once(
    attempt, client, make_user, make_provider, make_request, make_offer
):
    customer, provider = await make_user(), await make_provider()
    request_id = await make_request(customer)
    offer_id = await make_offer(provider, request_id)
    await client.post(f"/offers/{offer_id}/accept", headers=customer)

    responses = await asyncio.gather(
        *(
            client.post(f"/requests/{request_id}/complete", headers=customer)
            for _ in range(3)
        )
    )

    assert sorted(r.status_code for r in responses) == [200, 409, 409]
    profile = await client.get("/providers/me", headers=provider)
    assert profile.json()["completed_requests"] == 1


async def test_parallel_registration_creates_one_user(client):
    body = {
        "phone_number": "+77771234599",
        "first_name": "Test",
        "last_name": "User",
        "password": "StrongPass123",
    }

    responses = await asyncio.gather(
        *(client.post("/register", json=body) for _ in range(3))
    )

    assert sorted(r.status_code for r in responses) == [201, 409, 409]
