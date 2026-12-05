from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm

from sqlalchemy.orm import Session

from typing import Annotated

from workspace_backend.database.connection import get_db
from workspace_backend.schemas.user import UserCreate, UserResponse
from workspace_backend.services import user_service
from workspace_backend.schemas.user import Token
from workspace_backend.api.dependencies import get_current_user
from workspace_backend.models.user import User

router = APIRouter(prefix="/users", tags=["Users"])


@router.post(
    "/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED
)
def register_user(
    data: UserCreate,
    db: Session = Depends(get_db)
):
    try:
        return user_service.register_user(db, data)
    except ValueError as exc:
        raise HTTPException(
            status_code=409,
            detail=str(exc)
        ) from exc
        
@router.post("/login", response_model=Token)
def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db)
):
    try:
        token = user_service.login_user(
            db,
            form_data.username,
            form_data.password
        )
        
        return {
            "access_token": token,
            "token_type": "bearer"
        }
        
    except ValueError as exc:
        raise HTTPException(
            status_code=401,
            detail=str(exc),
            headers={"WWW-Authenticate": "Bearer"}
        ) from exc
        
@router.get("/me", response_model=UserResponse)
def read_current_user(
    current_user: Annotated[User, Depends(get_current_user)]
):
    return current_user

