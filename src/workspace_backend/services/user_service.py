from datetime import datetime, timedelta, timezone
import logging
from sqlalchemy import select

from sqlalchemy.orm import Session

from workspace_backend.repositories import user_repository
from workspace_backend.schemas.user import UserCreate
from workspace_backend.models.user import User
from workspace_backend.core.security import (
    create_access_token,
    create_refresh_token,
    hash_password,
    hash_refresh_token,
    verify_password,
)
from workspace_backend.models.refresh_token import RefreshToken
from workspace_backend.core.config import settings

logger = logging.getLogger(__name__)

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

def login_user(db: Session, email: str, password: str):
    user = user_repository.get_by_email(db, email)

    if user is None or not verify_password(password, user.hashed_password):
        logger.warning("auth.login.failed reason=invalid_credentials")
        raise ValueError("Invalid email or password")

    if not user.is_active:
        logger.warning(
            "auth.login.blocked reason=inactive_account user_id=%s",
            user.id,
        )
        raise ValueError("Inactive user account")

    logger.info("auth.login.succeeded user_id=%s", user.id)

    return issue_token_pair(db, user)


def issue_token_pair(db: Session, user: User) -> dict:
    raw_refresh_token = create_refresh_token()

    expires_at = datetime.now(timezone.utc) + timedelta(
        days=settings.REFRESH_TOKEN_EXPIRE_DAYS
    )

    refresh_record = RefreshToken(
        user_id=user.id,
        token_hash=hash_refresh_token(raw_refresh_token),
        expires_at=expires_at
    )

    db.add(refresh_record)
    db.commit()

    return {
        "access_token": create_access_token(str(user.id)),
        "refresh_token": raw_refresh_token,
        "token_type": "bearer",
        "expires_in": settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60
    }


def refresh_user_tokens(db: Session, raw_token: str) -> dict:
    token_hash = hash_refresh_token(raw_token)

    stored_token = db.scalar(
        select(RefreshToken)
        .where(RefreshToken.token_hash == token_hash)
        .with_for_update()
    )

    now = datetime.now(timezone.utc)

    if stored_token is None:
        logger.warning("auth.refresh.failed reason=unknown_token")
        raise ValueError("Invalid or expired refresh token")

    if stored_token.revoked_at is not None:
        logger.warning(
            "auth.refresh.rejected reason=revoked_token user_id=%s",
            stored_token.user_id,
        )
        raise ValueError("Invalid or expired refresh token")

    if stored_token.expires_at <= now:
        logger.warning(
            "auth.refresh.failed reason=expired_token user_id=%s",
            stored_token.user_id,
        )
        raise ValueError("Invalid or expired refresh token")

    # Revoke the old token
    stored_token.revoked_at = now

    # Get the associated user
    user = db.get(User, stored_token.user_id)

    if user is None or not user.is_active:
        db.commit()
        raise ValueError("User account is unavailable")

    token_pair = issue_token_pair(db, user)

    logger.info(
        "auth.refresh.succeeded user_id=%s",
        stored_token.user_id,
    )

    return token_pair
    
def logout_user(db: Session, raw_token: str) -> None:
    token_hash = hash_refresh_token(raw_token)

    stored_token = db.scalar(
        select(RefreshToken)
        .where(RefreshToken.token_hash == token_hash)
        .with_for_update()
    )

    if stored_token and stored_token.revoked_at is None:
        stored_token.revoked_at = datetime.now(timezone.utc)
        db.commit()
        logger.info(
            "auth.logout.succeeded user_id=%s",
            stored_token.user_id,
        )