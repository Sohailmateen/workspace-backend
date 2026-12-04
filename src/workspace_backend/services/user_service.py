from sqlalchemy.orm import Session

from workspace_backend.repositories import user_repository
from workspace_backend.schemas.user import UserCreate
from workspace_backend.models.user import User
from workspace_backend.core.security import hash_password

def register_user(db: Session, data: UserCreate) -> User:
    existing_user = user_repository.get_by_email(
        db, str(data.email)
    )
    
    if existing_user:
        raise ValueError("Email already registered")
    
    user_data = {
        "email": str(data.email),
        "hashed_password": hash_password(data.password),
    }
    
    return user_repository.create(db, user_data)