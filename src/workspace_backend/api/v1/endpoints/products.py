from uuid import UUID
from decimal import Decimal
from typing import Annotated

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile, status
from pydantic import ValidationError
from sqlalchemy.orm import Session

from workspace_backend.database.connection import get_db
from workspace_backend.schemas.product import(
    ProductCreate,
    ProductUpdate,
    ProductResponse
)
from workspace_backend.services import imagekit_service, product_service

router = APIRouter(prefix="/products",tags=["products"])

@router.post(
    "/",
    response_model=ProductResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_product(
    name: Annotated[str, Form(min_length=2, max_length=100)],
    price: Annotated[Decimal, Form(gt=0)],
    quantity: Annotated[int, Form(ge=0)],
    db: Annotated[Session, Depends(get_db)],
    description: Annotated[str | None, Form(max_length=500)] = None,
    image: Annotated[UploadFile | None, File()] = None,
):
    try:
        product_data = ProductCreate(
            name=name,
            price=price,
            quantity=quantity,
            description=description,
        )
    except ValidationError as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=exc.errors(),
        ) from exc

    image_url: str | None = None
    image_file_id: str | None = None

    if image is not None and image.filename:
        image_url, image_file_id = await imagekit_service.upload_product_image(image)

    return product_service.create_product(
        db=db,
        data=product_data,
        image_url=image_url,
        image_file_id=image_file_id,
    )

@router.get("/", response_model=list[ProductResponse])
def get_products(
    min_price: float | None = None,
    skip: int = 0,
    limit: int = 10,
    db: Session = Depends(get_db)
):
    return product_service.get_products(
        db, 
        min_price=min_price,
        skip=skip, 
        limit=limit
    )

@router.get("/{product_id}", response_model=ProductResponse)
def get_product(
    product_id: UUID,
    db: Session = Depends(get_db)
):
    return product_service.get_product(db, product_id)

@router.patch("/{product_id}", response_model=ProductResponse)
def update_product(
    product_id: UUID,
    data: ProductUpdate,
    db: Session = Depends(get_db)
):
    return product_service.update_product(db, product_id, data)

@router.delete("/{product_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_product(
    product_id: UUID,
    db: Session = Depends(get_db)
):
    product_service.delete_product(db, product_id)
    return None