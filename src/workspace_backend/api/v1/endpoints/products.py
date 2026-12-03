from fastapi import APIRouter, status, HTTPException, Depends
from pydantic import BaseModel, ConfigDict, Field, field_validator
from decimal import Decimal
from uuid import UUID, uuid4

from sqlalchemy.orm import Session
from sqlalchemy import select

from workspace_backend.database.connection import get_db
from workspace_backend.models.product import Product

router = APIRouter()

class ProductCreate(BaseModel):
    name: str = Field(min_length=3, max_length=100)
    price: Decimal = Field(gt=0)
    quantity: int = Field(ge=0)
    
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

class ProductResponse(ProductCreate):
    id: UUID
    
    model_config = ConfigDict(from_attributes=True)
    

class CreateProductResponse(BaseModel):
    message: str
    product: ProductResponse

products: list[ProductResponse] = []

#! depend function for find product or raise error
def find_product_or_404(product_id: UUID):
    for product in products:
        if product.id == product_id:
            return product
    
    raise HTTPException(
        status_code=404,
        detail="Product not found"
    )


#! get all products
# @router.get("/", response_model=list[ProductResponse],)
# def get_products():
#     return products

#! get product without using Depends (find_product_or_404)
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


#! get product using Depends (find_product_or_404)
# @router.get(
#     "/{product_id}",
#     response_model=ProductResponse
# )
# def read_product(product: ProductResponse = Depends(find_product_or_404)
# ):
#     return product

#! create product
# @router.post(
#     "/", 
#     response_model=CreateProductResponse,
#     status_code= status.HTTP_201_CREATED
# )
# def create_product(product: ProductCreate):
#     new_product = ProductResponse(
#         id = uuid4(),
#         **product.model_dump()
#     )
    
#     products.append(new_product)
    
#     return {
#         "message" : "product created",
#         "product" : new_product
#     }

#! deletes product
# @router.delete(
#     "/{product_id}",
#     response_model=None,
#     status_code=status.HTTP_204_NO_CONTENT,
# )
# def delete_product(product: ProductResponse = Depends(find_product_or_404)):
#     products.remove(product)
    
#! replace(PUT) product
# @router.put("/{product_id}", response_model=ProductResponse)
# def replace_product(data: ProductCreate, product: ProductResponse = Depends(find_product_or_404)):
#     updated_product = ProductResponse(
#         id=product.id,
#         **data.model_dump()
#     )
#     products[products.index(product)] = updated_product
#     return updated_product

#! Patch product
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

# @router.patch("/{product_id}", response_model=ProductResponse)
# def update_product(
#     data: ProductUpdate,
#     product: ProductResponse = Depends(find_product_or_404),
# ):
#     updates = data.model_dump(exclude_unset=True)

#     for field, value in updates.items():
#         if value is None:
#             raise HTTPException(
#                 status_code=422,
#                 detail=f"{field} cannot be null",
#             )
#         setattr(product, field, value)

#     return product

#? When find_product_or_404 returns product, it does not return a copy—it returns a direct reference (memory pointer) to the exact ProductResponse instance sitting inside products.

#! products[0] ──┐
#!               ├──▶ [ ProductResponse instance in memory ]
#! product     ──┘

# Because both products[0] and the product variable point to the same object in memory:

# Calling setattr(product, "price", 500) modifies the attribute directly on that object in place.

#? *****************************************************************************************************************************************

#! actual database CRUD methods

#! create product
@router.post(
    "/", 
    status_code=status.HTTP_201_CREATED, 
    response_model=ProductResponse
)
def create_product(
    data: ProductCreate,
    db: Session = Depends(get_db)
):
    product = Product(**data.model_dump())
    
    db.add(product)
    db.commit()
    db.refresh(product)
    
    return product

#! get all products
@router.get(
    "/", 
    response_model=list[ProductResponse]
)
def get_products(db: Session = Depends(get_db)):
    result = db.execute(select(Product))
    products = result.scalars().all()
    
    return products

#! get one product
@router.get(
    "/{product_id}", 
    response_model=ProductResponse
)
def get_product(
    product_id: UUID,
    db: Session = Depends(get_db)
):
    product = db.get(Product, product_id)
    
    if not product:
        raise HTTPException(404, "Product not found")
    
    return product

#! patch product
@router.patch(
    "/{product_id}", 
    response_model=ProductResponse
)
def update_product(
    product_id: UUID,
    data: ProductUpdate,
    db: Session = Depends(get_db)
):
    product = db.get(Product, product_id)
    
    if not product:
        raise HTTPException(404, "product not found")
    
    updates = data.model_dump(exclude_unset = True)
    
    for field, value in updates.items():
        if value is None:
            raise HTTPException(422, f"{field} cannot be null")
        setattr(product, field, value)
        
    db.commit()
    db.refresh(product)
    
    return product

#! PUT(replace) product
@router.put("/{product_id}", response_model=ProductResponse)
def repace_product(
    product_id: UUID,
    data: ProductCreate,
    db: Session = Depends(get_db)
):
    product = db.get(Product, product_id)
    
    if not product:
        raise HTTPException(status_code=404, detail="product not found")
    
    for field, value in data.model_dump().items():
        setattr(product, field, value)
        
    db.commit()
    db.refresh(product)
    return product


#! delete product
@router.delete("/{product_id}", status_code=204)
def delete_product(
    product_id: UUID,
    db: Session = Depends(get_db)
):
    product = db.get(Product, product_id)
    
    if not product:
        raise HTTPException(404, "Product not found")
    
    db.delete(product)
    db.commit()
    
    return None

