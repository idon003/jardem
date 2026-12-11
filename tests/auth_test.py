import pytest


@pytest.mark.asyncio
async def test_register_user(client):
    response = await client.post(
        "/register",
        json={
            "phone_number": "+77771234510",
            "first_name": "Test",
            "last_name": "User",
            "password": "StrongPass123",
        },
    )

    assert response.status_code == 201
    assert "id" in response.json()
    assert "hashed_password" not in response.json()

@pytest.mark.asyncio
async def test_register_user_duplicate(client):
    response = await client.post(
        "/register",
        json={
            "phone_number": "+77771234510",
            "first_name": "Test",
            "last_name": "User",
            "password": "StrongPass123",
        },
    )

    assert response.status_code == 409

@pytest.mark.asyncio
async def test_register_user_weak_password(client):
    response = await client.post(
        "/register",
        json={
            "phone_number": "+77771234568",
            "first_name": "Test",
            "last_name": "User",
            "password": "strong123",
        },
    )

    assert response.status_code == 422
    