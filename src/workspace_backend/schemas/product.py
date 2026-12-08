from pydantic import BaseModel, Field, ConfigDict, StringConstraints
from decimal import Decimal
from uuid import UUID
from typing import Annotated, Literal

ProductName = Annotated[
    str,
    StringConstraints(strip_whitespace=True, min_length=3, max_length=100)
]

class ProductCreate(BaseModel):
    name: ProductName
    price: Decimal = Field(gt=0)
    quantity: int = Field(ge=0)
    description: str | None = Field(default=None, max_length=500)
    

class ProductUpdate(BaseModel):
    name: ProductName | None = None
    price: Decimal | None = Field(default=None, gt=0)
    quantity: int | None = Field(default=None, ge=0)
    description: str | None = Field(default=None, max_length=500)

class ProductResponse(BaseModel):
    id: UUID
    name: str
    price: Decimal
    quantity: int
    description: str | None = None
    image_url: str | None = None
    
    model_config = ConfigDict(from_attributes=True)
    
ProductSortField = Literal["price", "name", "quantity"]
SortOrder = Literal["asc", "desc"]


class ProductQueryParams(BaseModel):
    min_price: float | None = Field(default=None, ge=0)
    skip: int = Field(default=0, ge=0)
    limit: int = Field(default=10, ge=1, le=100)
    sort_by: ProductSortField = "name"
    order: SortOrder = "desc"
    
    
class ProductListResponse(BaseModel):
    items: list[ProductResponse]
    total: int
    skip: int
    limit: int
    has_more: bool