import logging
import time

from redis_fastapi import FastAPIRedis
from fastapi import Depends, FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from starlette.middleware.trustedhost import TrustedHostMiddleware

from workspace_backend.api.dependencies import get_current_user
from workspace_backend.api.v1.endpoints import health, products, projects, users
from workspace_backend.core.config import settings
from workspace_backend.core.exception_handlers import (
    invalid_product_update_handler,
    product_not_found_handler,
)
from workspace_backend.core.exceptions import (
    InvalidProductUpdateError,
    ProductNotFoundError,
)
from workspace_backend.core.logging_config import setup_logging

setup_logging()
logger = logging.getLogger("workspace_backend.requests")

app = FastAPI(
    title="WorkSpace API",
    version="1.0.0",
)

FastAPIRedis(app).lifespan().rate_limiting()

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE"],
    allow_headers=["Authorization", "Content-Type"],
)

app.add_middleware(
    TrustedHostMiddleware,
    allowed_hosts=settings.ALLOWED_HOSTS,
)


@app.middleware("http")
async def log_requests(request: Request, call_next):
    start = time.perf_counter()
    response = await call_next(request)
    duration = (time.perf_counter() - start) * 1000
    logger.info(
        "%s %s | Status: %s | Duration: %.2f ms",
        request.method,
        request.url.path,
        response.status_code,
        duration,
    )
    return response


app.add_exception_handler(
    ProductNotFoundError,
    product_not_found_handler,
)
app.add_exception_handler(
    InvalidProductUpdateError,
    invalid_product_update_handler,
)


@app.get("/", status_code=status.HTTP_200_OK)
def home():
    return {
        "message": "home page",
    }


app.include_router(
    users.router,
    prefix="/api/v1",
)


app.include_router(
    products.router,
    prefix="/api/v1",
    dependencies=[Depends(get_current_user)],
)

app.include_router(
    projects.router,
    prefix="/api/v1/projects",
    tags=["projects"],
    dependencies=[Depends(get_current_user)],
)

app.include_router(
    health.router,
    prefix="/api/v1/health",
)