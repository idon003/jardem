import os
import subprocess
import sys
from pathlib import Path

import pytest_asyncio
from dotenv import load_dotenv
from httpx import ASGITransport, AsyncClient
from sqlalchemy import make_url, text, update
from sqlalchemy.ext.asyncio import create_async_engine

load_dotenv()


def _test_database_url() -> str:
    url = os.getenv("TEST_DATABASE_URL")
    if not url:
        dev_url = make_url(os.environ["DATABASE_URL"])
        url = dev_url.set(database=f"{dev_url.database}_test").render_as_string(
            hide_password=False
        )
    # Tables are truncated between tests, so never run against a real database.
    if not make_url(url).database.endswith("_test"):
        raise RuntimeError("Test database name must end with _test")
    return url


# Must happen before the app is imported: the engine is created on import.
os.environ["DATABASE_URL"] = _test_database_url()

from backend.database.base import Base  # noqa: E402
from backend.database.database import engine  # noqa: E402
from backend.main import app  # noqa: E402
from backend.models.user import User  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent


@pytest_asyncio.fixture(scope="session", autouse=True)
async def prepare_database():
    url = make_url(os.environ["DATABASE_URL"])
    admin_engine = create_async_engine(
        url.set(database="postgres"), isolation_level="AUTOCOMMIT"
    )
    async with admin_engine.connect() as connection:
        exists = await connection.scalar(
            text("SELECT 1 FROM pg_database WHERE datname = :name"),
            {"name": url.database},
        )
        if not exists:
            await connection.execute(text(f'CREATE DATABASE "{url.database}"'))
    await admin_engine.dispose()

    subprocess.run(
        [sys.executable, "-m", "alembic", "upgrade", "head"], cwd=ROOT, check=True
    )
    yield
    await engine.dispose()


@pytest_asyncio.fixture(autouse=True)
async def clean_tables(prepare_database):
    tables = ", ".join(table.name for table in Base.metadata.sorted_tables)
    async with engine.begin() as connection:
        await connection.execute(text(f"TRUNCATE {tables} CASCADE"))


@pytest_asyncio.fixture
async def client():
    transport = ASGITransport(app=app)

    async with AsyncClient(transport=transport, base_url="http://test") as client:
        yield client


@pytest_asyncio.fixture
async def make_user(client):
    """Register a user, log in and return the Authorization headers."""
    counter = iter(range(10, 100))

    async def _make_user(admin: bool = False) -> dict[str, str]:
        phone = f"+777712345{next(counter)}"
        credentials = {"phone_number": phone, "password": "StrongPass123"}
        registered = await client.post(
            "/register",
            json={**credentials, "first_name": "Test", "last_name": "User"},
        )
        assert registered.status_code == 201, registered.text
        if admin:
            async with engine.begin() as connection:
                await connection.execute(
                    update(User).where(User.phone_number == phone).values(is_admin=True)
                )
        login = await client.post("/login", json=credentials)
        return {"Authorization": f"Bearer {login.json()['access_token']}"}

    return _make_user


@pytest_asyncio.fixture
async def catalog(client, make_user):
    """One active category and city."""
    admin = await make_user(admin=True)
    category = await client.post(
        "/categories", headers=admin, json={"name": "Cleaning", "slug": "cleaning"}
    )
    city = await client.post("/cities", headers=admin, json={"name": "Almaty"})
    return {
        "admin": admin,
        "category_id": category.json()["id"],
        "city_id": city.json()["id"],
    }


def request_body(catalog) -> dict:
    return {
        "category_id": catalog["category_id"],
        "city_id": catalog["city_id"],
        "title": "Clean the flat",
        "description": "Two rooms",
        "budget": "15000.00",
    }


@pytest_asyncio.fixture
async def make_request(client, catalog):
    async def _make_request(headers) -> str:
        response = await client.post(
            "/requests", headers=headers, json=request_body(catalog)
        )
        assert response.status_code == 201, response.text
        return response.json()["id"]

    return _make_request


@pytest_asyncio.fixture
async def make_provider(client, make_user):
    async def _make_provider() -> dict[str, str]:
        headers = await make_user()
        response = await client.post("/providers", headers=headers, json={})
        assert response.status_code == 201, response.text
        return headers

    return _make_provider


@pytest_asyncio.fixture
async def make_offer(client):
    async def _make_offer(headers, request_id: str, price: str = "12000.00") -> str:
        response = await client.post(
            f"/requests/{request_id}/offers",
            headers=headers,
            json={"proposed_price": price},
        )
        assert response.status_code == 201, response.text
        return response.json()["id"]

    return _make_offer
