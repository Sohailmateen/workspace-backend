from sqlalchemy import select
from sqlalchemy.orm import Session

from workspace_backend.models.product import Product

def create(db: Session, product_data: dict):
    product = Product(**product_data)
    
    db.add(product)
    db.commit()
    db.refresh(product)
    
    return product

def get_all(db: Session):
    return db.scalars(select(Product)).all()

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
    
    