from uuid import UUID

from pydantic import BaseModel, EmailStr, Field, ConfigDict
from workspace_backend.models.user import UserRole

class UserCreate(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)
    
class UserResponse(BaseModel):
    id: UUID
    email: EmailStr
    is_active: bool
    role: UserRole

    model_config = ConfigDict(from_attributes=True)

class Token(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int
    
class RefreshRequest(BaseModel):
    refresh_token: str
    