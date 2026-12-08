from typing import Annotated

from fastapi import Depends, HTTPException, status

from workspace_backend.api.dependencies import get_current_user
from workspace_backend.models.user import User, UserRole

def require_role(*allowed_roles: UserRole):
    
    def role_checker(
        current_user: Annotated[User, Depends(get_current_user)]
    ) -> User:
        
        if current_user.role not in allowed_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You don't have permission to perform this action"
            )
        return current_user
    return role_checker
    