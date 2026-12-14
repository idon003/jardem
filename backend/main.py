from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from backend.api.routes.auth import router as auth_router
from backend.api.routes.users import router as users_router
from backend.api.routes.requests import router as requests_router
from backend.api.routes.categories import router as categories_router
from backend.api.routes.cities import router as cities_router
from backend.api.routes.providers import router as providers_router
from backend.api.routes.offers import router as offers_router
from backend.exceptions.base import DomainError

app = FastAPI(title="Jardem API")


@app.exception_handler(DomainError)
async def handle_domain_error(request: Request, error: DomainError) -> JSONResponse:
    return JSONResponse(status_code=error.status_code, content={"detail": str(error)})


app.include_router(auth_router)
app.include_router(users_router)
app.include_router(requests_router)
app.include_router(categories_router)
app.include_router(cities_router)
app.include_router(providers_router)
app.include_router(offers_router)
