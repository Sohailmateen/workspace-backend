from typing import Annotated
from uuid import UUID

import jwt
from jwt.exceptions import InvalidTokenError

from fastapi import Depends, HTTPException, status
from sqlalchemy.orm import Session

from workspace_backend.core.config import settings
from workspace_backend.core.security import oauth2_scheme
from workspace_backend.database.connection import get_db
from workspace_backend.repositories import user_repository

def get_current_user(
    token: Annotated[str, Depends(oauth2_scheme)],
    db: Annotated[Session, Depends(get_db)],
):
    credentials_exception = HTTPException(
        status_code=401,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )

    try:
        payload = jwt.decode(
            token,
            settings.SECRET_KEY,
            algorithms=[settings.ALGORITHM],
        )

        user_id = payload.get("sub")

        if not user_id:
            raise credentials_exception

        user_uuid = UUID(user_id)

    except (InvalidTokenError, ValueError, TypeError):
        raise credentials_exception

    user = user_repository.get_by_id(db, user_uuid)

    if user is None or not user.is_active:
        raise credentials_exception

    return user