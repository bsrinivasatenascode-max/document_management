from pydantic import BaseModel, EmailStr
from datetime import datetime
from app.models.user import UserRole

from pydantic import BaseModel, EmailStr, Field

class UserCreate(BaseModel):
    email: EmailStr
    password: str = Field(min_length=6, max_length=72)
    role: UserRole


class UserBase(BaseModel):
    email: EmailStr
    role: UserRole


# class UserCreate(UserBase):
#     password: str


class UserInDB(UserBase):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True


class UserResponse(UserInDB):
    pass