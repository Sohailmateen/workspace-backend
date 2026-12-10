from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from fastapi import Depends
from redis_fastapi import rate_limit

from sqlalchemy.orm import Session

from typing import Annotated

from workspace_backend.database.connection import get_db
from workspace_backend.schemas.user import UserCreate, UserResponse, RefreshRequest
from workspace_backend.services import user_service
from workspace_backend.schemas.user import Token
from workspace_backend.api.dependencies import get_current_user
from workspace_backend.models.user import User
from workspace_backend.api.permissions import require_role
from workspace_backend.models.user import UserRole
from workspace_backend.core.config import settings

router = APIRouter(prefix="/users", tags=["Users"])

@router.get(
    "/",
    response_model=list[UserResponse],
)
def get_all_users(
    db: Session = Depends(get_db),
    current_user: Annotated[
        User,
        Depends(require_role(
            UserRole.ADMIN,
            UserRole.PROJECT_MANAGER
            )
        )
    ] = None,
):
    return db.query(User).all()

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
        
@router.post(
    "/login",
    response_model=Token,
    dependencies=[Depends(rate_limit(settings.LOGIN_RATE_LIMIT))],
)
def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db),
):
    try:
        return user_service.login_user(
            db,
            form_data.username,
            form_data.password,
        )
    except ValueError as exc:
        raise HTTPException(
            status_code=401,
            detail=str(exc),
            headers={"WWW-Authenticate": "Bearer"},
        ) from exc
        
@router.get("/me", response_model=UserResponse)
def read_current_user(
    current_user: Annotated[User, Depends(get_current_user)]
):
    return current_user

@router.post("/refresh", response_model=Token)
def refresh_token(
    data: RefreshRequest,
    db: Session = Depends(get_db)
):
    try:
        return user_service.refresh_user_tokens(
            db,
            data.refresh_token
        )
        
    except ValueError as exc:
        raise HTTPException(
            status_code=401,
            detail=str(exc)
        ) from exc

@router.post("/logout", status_code=204)
def logout(
    data: RefreshRequest,
    db: Session = Depends(get_db)
):
    user_service.logout_user(db, data.refresh_token)