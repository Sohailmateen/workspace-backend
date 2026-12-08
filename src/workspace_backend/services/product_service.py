
from sqlalchemy.orm import Session
from uuid import UUID

from workspace_backend.repositories import product_repository
from workspace_backend.models.product import Product
from workspace_backend.schemas.product import (
    ProductCreate, 
    ProductUpdate, 
    ProductQueryParams, 
    ProductListResponse
)
from workspace_backend.core.exceptions import (
    ProductNotFoundError,
    InvalidProductUpdateError,
)


def create_product(
    db: Session,
    data: ProductCreate,
    image_url: str | None = None,
    image_file_id: str | None = None,
) -> Product:
    product_data = data.model_dump()
    product_data["image_url"] = image_url
    product_data["image_file_id"] = image_file_id

    return product_repository.create(db, product_data)

# fetch single product
def get_product(db: Session, product_id: UUID) -> Product:
    product = product_repository.get_by_id(db, product_id)

    if product is None:
        raise ProductNotFoundError(
            f"Product with id '{product_id}' not found"
        )

    return product

# fetch all products
def get_products(db: Session, params: ProductQueryParams) -> ProductListResponse:
    products = product_repository.get_all(db, params)
    total = product_repository.count_all(db, params)

    return ProductListResponse(
        items=products,
        total=total,
        skip=params.skip,
        limit=params.limit,
        has_more=(params.skip + len(products)) < total,
    )

def update_product(
    db: Session,
    product_id: UUID,
    data: ProductUpdate,
) -> Product:
    product = get_product(db, product_id)
    updates = data.model_dump(exclude_unset=True)

    for field, value in updates.items():
        if value is None and field != "description":
            raise InvalidProductUpdateError(
                f"{field} cannot be null"
            )

    if not updates:
        return product

    return product_repository.update(db, product, updates)


def delete_product(db: Session, product_id: UUID) -> None:
    product = get_product(db, product_id)
    product_repository.delete(db, product)
