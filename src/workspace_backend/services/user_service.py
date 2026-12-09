from datetime import datetime, timedelta, timezone
import logging
import uuid
from sqlalchemy import select, update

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
    family_id = uuid.uuid4()

    expires_at = datetime.now(timezone.utc) + timedelta(
        days=settings.REFRESH_TOKEN_EXPIRE_DAYS
    )

    refresh_record = RefreshToken(
        user_id=user.id,
        family_id=family_id,
        token_hash=hash_refresh_token(raw_refresh_token),
        expires_at=expires_at,
    )

    db.add(refresh_record)
    db.commit()

    return {
        "access_token": create_access_token(str(user.id)),
        "refresh_token": raw_refresh_token,
        "token_type": "bearer",
        "expires_in": settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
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
        raise ValueError("Invalid or expired refresh token")

    # Detect reuse of an already-revoked token
    if stored_token.revoked_at is not None:
        db.execute(
            update(RefreshToken)
            .where(
                RefreshToken.family_id == stored_token.family_id,
                RefreshToken.revoked_at.is_(None),
            )
            .values(revoked_at=now)
        )

        db.commit()

        logger.warning(
            "auth.refresh.reuse_detected user_id=%s family_id=%s",
            stored_token.user_id,
            stored_token.family_id,
        )

        raise ValueError("Invalid or expired refresh token")

    if stored_token.expires_at <= now:
        raise ValueError("Invalid or expired refresh token")

    # Revoke the current token
    stored_token.revoked_at = now

    user = db.get(User, stored_token.user_id)

    if user is None or not user.is_active:
        db.execute(
            update(RefreshToken)
            .where(
                RefreshToken.family_id == stored_token.family_id,
                RefreshToken.revoked_at.is_(None),
            )
            .values(revoked_at=now)
        )
        db.commit()
        raise ValueError("User account is unavailable")

    # Issue a replacement in the SAME family
    new_raw_token = create_refresh_token()

    new_record = RefreshToken(
        user_id=user.id,
        family_id=stored_token.family_id,
        token_hash=hash_refresh_token(new_raw_token),
        expires_at=now + timedelta(
            days=settings.REFRESH_TOKEN_EXPIRE_DAYS
        ),
    )

    db.add(new_record)
    db.commit()

    logger.info(
        "auth.refresh.succeeded user_id=%s",
        user.id,
    )

    return {
        "access_token": create_access_token(str(user.id)),
        "refresh_token": new_raw_token,
        "token_type": "bearer",
        "expires_in": settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
    }
    
 
def logout_user(db: Session, raw_token: str) -> None:
    token_hash = hash_refresh_token(raw_token)

    stored_token = db.scalar(
        select(RefreshToken)
        .where(RefreshToken.token_hash == token_hash)
        .with_for_update()
    )

    if stored_token and stored_token.revoked_at is None:
        now = datetime.now(timezone.utc)

        db.execute(
            update(RefreshToken)
            .where(
                RefreshToken.family_id == stored_token.family_id,
                RefreshToken.revoked_at.is_(None),
            )
            .values(revoked_at=now)
        )

        db.commit()

        logger.info(
            "auth.logout.succeeded user_id=%s",
            stored_token.user_id,
        )
        