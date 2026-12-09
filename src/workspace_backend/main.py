from fastapi import FastAPI, status, Depends
from fastapi.middleware.cors import CORSMiddleware

import time
from fastapi import Request

from workspace_backend.api.v1.endpoints import users, products, projects, health
from workspace_backend.api.dependencies import get_current_user

from workspace_backend.core.exceptions import ProductNotFoundError, InvalidProductUpdateError
from workspace_backend.core.exception_handlers import (
    product_not_found_handler,
    invalid_product_update_handler
)
from workspace_backend.core.logging_config import setup_logging

setup_logging()

app = FastAPI(
    title="WorkSpace API",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE"],
    allow_headers=["Authorization", "Content-Type"],
)

@app.middleware("http")
async def log_requests(request: Request, call_next):
    start = time.perf_counter()
    response = await call_next(request)
    duration = time.perf_counter() - start

    print(
        f"{request.method} {request.url.path} "
        f"- {response.status_code} - {duration:.4f}s"
    )
    return response

app.add_exception_handler(
    ProductNotFoundError, 
    product_not_found_handler
)
app.add_exception_handler(
    InvalidProductUpdateError, 
    invalid_product_update_handler
)

@app.get("/", status_code=status.HTTP_200_OK)
def home():
    return {
        "message" : "home page"
    }

app.include_router(
    users.router, 
    prefix="/api/v1"
)


app.include_router(
    products.router,
    prefix="/api/v1",
    dependencies=[Depends(get_current_user)]
)

app.include_router(
    projects.router,
    prefix="/api/v1/projects",
    tags=["projects"],
    dependencies=[Depends(get_current_user)]
)

app.include_router(
    health.router,
    prefix="/api/v1/health"    
)