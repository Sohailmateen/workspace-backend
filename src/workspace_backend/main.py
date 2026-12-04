from fastapi import FastAPI, status
from workspace_backend.api.v1.endpoints import users, products, projects

from workspace_backend.core.exceptions import ProductNotFoundError, InvalidProductUpdateError
from workspace_backend.core.exception_handlers import (
    product_not_found_handler,
    invalid_product_update_handler
)

app = FastAPI(
    title="WorkSpace API",
    version="1.0.0"
)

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
    prefix="/api/v1/users",
    tags=["users"]
)


app.include_router(
    products.router,
    prefix="/api/v1/products",
    tags=["products"]
)

app.include_router(
    projects.router,
    prefix="/api/v1/projects",
    tags=["projects"]
)