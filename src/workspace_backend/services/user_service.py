from sqlalchemy.orm import Session

from workspace_backend.repositories import user_repository
from workspace_backend.schemas.user import UserCreate
from workspace_backend.models.user import User
from workspace_backend.core.security import (
    hash_password,
    verify_password,
    create_access_token,
)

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


def login_user(db: Session, email: str, password: str) -> str:
    user = user_repository.get_by_email(db, email)
    
    if not user or not verify_password(
        password, 
        user.hashed_password
    ):
        raise ValueError("Invalid email or password")
    
    if not user.is_active:
        raise ValueError("Inacitve user account")
    
    return create_access_token(str(user.id))