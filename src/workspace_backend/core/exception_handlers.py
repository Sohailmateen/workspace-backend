from fastapi import Request
from fastapi.responses import JSONResponse

from workspace_backend.core.exceptions import (
    InvalidProductUpdateError,
    ProductNotFoundError,
)


async def product_not_found_handler(
    request: Request,
    exc: ProductNotFoundError,
):
    return JSONResponse(status_code=404, content={"detail": str(exc)})


async def invalid_product_update_handler(
    request: Request,
    exc: InvalidProductUpdateError,
):
    return JSONResponse(status_code=422, content={"detail": str(exc)})