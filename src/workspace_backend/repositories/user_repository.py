from sqlalchemy import select
from sqlalchemy.orm import Session

from workspace_backend.models.user import User

def get_by_email(db: Session, email: str) -> User | None: 
    return db.scalar(
        select(User).where(User.email == email)
    )
    
    
def create(db: Session, data: dict) -> User:
    user = User(**data)
    
    db.add(user)
    db.commit()
    db.refresh(user)
    
    return user
