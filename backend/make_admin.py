"""Grant administrator rights: python -m backend.make_admin +77771234567"""

import asyncio
import sys

from sqlalchemy import update

from backend.database.database import AsyncSessionLocal, engine
from backend.models.user import User
from backend.schemas.validators import validate_phone_number


async def make_admin(phone_number: str) -> bool:
    async with AsyncSessionLocal() as session:
        result = await session.execute(
            update(User)
            .where(User.phone_number == validate_phone_number(phone_number))
            .values(is_admin=True)
        )
        await session.commit()
    await engine.dispose()
    return result.rowcount == 1


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Usage: python -m backend.make_admin <phone_number>")
    if not asyncio.run(make_admin(sys.argv[1])):
        sys.exit("User not found. Register first.")
    print("Done")
