from fastapi import FastAPI

from backend.api.routes.auth import router as auth_router
from backend.api.routes.users import router as users_router
from backend.api.routes.requests import router as requests_router
from backend.api.routes.categories import router as categories_router
from backend.api.routes.cities import router as cities_router
from backend.api.routes.providers import router as providers_router

app = FastAPI(title="Jardem API")

app.include_router(auth_router)
app.include_router(users_router)
app.include_router(requests_router)
app.include_router(categories_router)
app.include_router(cities_router)
app.include_router(providers_router)
