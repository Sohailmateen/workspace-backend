from sqlalchemy import select, asc, desc
from sqlalchemy.orm import Session

from workspace_backend.models.product import Product
from workspace_backend.schemas.product import ProductQueryParams

def create(db: Session, product_data: dict):
    product = Product(**product_data)
    
    db.add(product)
    db.commit()
    db.refresh(product)
    
    return product

SORT_COLUMNS = {
    "price": Product.price,
    "name": Product.name,
    "quantity": Product.quantity,
}

def get_all(db: Session, params: ProductQueryParams) -> list[Product]:
    statement = select(Product)

    if params.min_price is not None:
        statement = statement.where(Product.price >= params.min_price)

    column = SORT_COLUMNS[params.sort_by]
    sort_direction = desc(column) if params.order == "desc" else asc(column)

    statement = (
        statement
        .order_by(sort_direction, Product.id)
        .offset(params.skip)
        .limit(params.limit)
    )

    return list(db.scalars(statement).all())

def get_by_id(db: Session, product_id):
    return db.get(Product, product_id)

def update(db: Session, product: Product, updates: dict):
    for field, value in updates.items():
        setattr(product, field, value)
        
    db.commit()
    db.refresh(product)
    
    return product

def delete(db: Session, product: Product) -> None:
    db.delete(product)
    db.commit()
    
    