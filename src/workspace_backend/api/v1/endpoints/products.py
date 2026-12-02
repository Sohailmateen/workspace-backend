from fastapi import APIRouter, status, HTTPException, Depends
from pydantic import BaseModel, Field, field_validator
from decimal import Decimal
from uuid import UUID, uuid4

router = APIRouter()

class ProductCreate(BaseModel):
    name: str = Field(min_length=3, max_length=100)
    price: Decimal = Field(gt=0)
    quantity: int = Field(ge=0)
    discount: Decimal = Field(ge=0, le=100)
    
    @field_validator("name")
    @classmethod
    def clean_name(cls, value):
        value = value.strip()
        
        if not value:
            raise ValueError("name cannot be empty")
        return value    
    
    
class ProductUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=3)
    price: Decimal | None = Field(default=None, gt=0)
    quantity: int | None = Field(default=None, ge=0)
    discount: Decimal | None = Field(default=None, ge=0, le=100)

class ProductResponse(ProductCreate):
    id: UUID
    

class CreateProductResponse(BaseModel):
    message: str
    product: ProductResponse

products: list[ProductResponse] = []

def find_product_or_404(product_id: UUID):
    for product in products:
        if product.id == product_id:
            return product
    
    raise HTTPException(
        status_code=404,
        detail="Product not found"
    )


@router.get("/", response_model=list[ProductResponse],)
def get_products():
    return products

# @router.get(
#     "/{product_id}",
#     response_model=ProductResponse
# )
# def get_product(product_id: UUID):
#     for product in products:
#         if product.id == product_id:
#             return product
    
#     raise HTTPException(
#         status_code=status.HTTP_404_NOT_FOUND,
#         detail="Product not found"
#     )

@router.get(
    "/{product_id}",
    response_model=ProductResponse
)
def read_product(product: ProductResponse = Depends(find_product_or_404)
):
    return product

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
def delete_product(product: ProductResponse = Depends(find_product_or_404)):
    products.remove(product)
    
 
@router.put("/{product_id}", response_model=ProductResponse)
def replace_product(data: ProductCreate, product: ProductResponse = Depends(find_product_or_404)):
    updated_product = ProductResponse(
        id=product.id,
        **data.model_dump()
    )
    products[products.index(product)] = updated_product
    return updated_product

# @router.patch("/{product_id}", response_model=ProductResponse)
# def update_product(data: ProductUpdate, product: ProductResponse = Depends(find_product_or_404),):
#     updates = data.model_dump(exclude_unset=True)
            
#     for field, value in updates.items():
#         if value is None:
#             raise HTTPException(
#                 status_code=422,
#                 detail=f"{field} cannot be null"
#             )
#     updated_product = product.model_copy(update=updates)
#     products[products.index(product)] = updated_product
#     return updated_product


#! or 

@router.patch("/{product_id}", response_model=ProductResponse)
def update_product(
    data: ProductUpdate,
    product: ProductResponse = Depends(find_product_or_404),
):
    updates = data.model_dump(exclude_unset=True)

    for field, value in updates.items():
        if value is None:
            raise HTTPException(
                status_code=422,
                detail=f"{field} cannot be null",
            )
        setattr(product, field, value)

    return product

#? When find_product_or_404 returns product, it does not return a copy—it returns a direct reference (memory pointer) to the exact ProductResponse instance sitting inside products.

#! products[0] ──┐
#!               ├──▶ [ ProductResponse instance in memory ]
#! product     ──┘

# Because both products[0] and the product variable point to the same object in memory:

# Calling setattr(product, "price", 500) modifies the attribute directly on that object in place.
