from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.api.dependencies import get_session
from backend.models.city import City
from backend.schemas.city import CityCreate, CityResponse

router = APIRouter(prefix="/cities", tags=["Cities"])


@router.post(
    "",
    response_model=CityResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_city(
    city_data: CityCreate,
    session: AsyncSession = Depends(get_session),
):
    existing = await session.scalar(
        select(City).where(City.name == city_data.name)
    )

    if existing:
        raise HTTPException(
            status_code=409,
            detail="Такой город уже существует",
        )

    city = City(**city_data.model_dump())

    session.add(city)

    await session.commit()
    await session.refresh(city)

    return city