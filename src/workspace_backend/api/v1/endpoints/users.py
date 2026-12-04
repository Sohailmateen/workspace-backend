from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from workspace_backend.database.connection import get_db
from workspace_backend.schemas.user import UserCreate, UserResponse
from workspace_backend.services import user_service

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