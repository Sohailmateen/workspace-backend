from fastapi import APIRouter, status, HTTPException
from pydantic import BaseModel, Field
from decimal import Decimal
from uuid import UUID, uuid4

router = APIRouter()

class ProductCreate(BaseModel):
    name: str = Field(min_length=3, max_length=100)
    price: Decimal = Field(gt=0)
    quantity: int = Field(ge=0)

class ProductResponse(BaseModel):
    id: UUID 
    name: str
    price: Decimal
    quantity: int

class CreateProductResponse(BaseModel):
    message: str
    product: ProductResponse

products: list[ProductResponse] = []

@router.get("/", response_model=list[ProductResponse])
def get_products():
    return products

@router.get(
    "/{product_id}",
    response_model=ProductResponse
)
def get_product(product_id: UUID):
    for product in products:
        if product.id == product_id:
            return product
    
    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail="Product not found"
    )
    
            

@router.post(
    "/", 
    response_model=CreateProductResponse,
    status_code= status.HTTP_201_CREATED
)
def create_product(product: ProductCreate):
    new_product = ProductResponse(
        id = uuid4(),
        **product.model_dump()
    )
    
    products.append(new_product)
    
    return {
        "message" : "product created",
        "product" : new_product
    }
    
    

@router.delete(
    "/{product_id}",
    response_model=None,
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_product(product_id: UUID):
    for product in products:
        if product.id == product_id:
            products.remove(product)
            return 
    
    raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found"
        )