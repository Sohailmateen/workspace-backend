from sqlalchemy import select
from sqlalchemy.orm import Session

from workspace_backend.models.product import Product

def create(db: Session, product_data: dict):
    product = Product(**product_data)
    
    db.add(product)
    db.commit()
    db.refresh(product)
    
    return product

# repositories/product_repository.py
def get_all(
    db: Session,
    min_price: float | None = None,
    skip: int = 0,
    limit: int = 10,
):
    statement = select(Product).order_by(Product.id)

    if min_price is not None:
        statement = statement.where(Product.price >= min_price)

    statement = statement.offset(skip).limit(limit)

    return db.scalars(statement).all()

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
    
    