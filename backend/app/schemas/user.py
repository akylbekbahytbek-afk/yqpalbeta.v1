from pydantic import BaseModel, EmailStr
from datetime import datetime
from typing import List


class RoleSchema(BaseModel):
    id: int
    name: str
    
    model_config = {"from_attributes": True}


class UserRegisterSchema(BaseModel):
    email: EmailStr
    username: str
    full_name: str | None = None
    password: str


class UserLoginSchema(BaseModel):
    email: EmailStr
    password: str


class DirectorCreateSchema(BaseModel):
    email: EmailStr
    username: str
    full_name: str | None = None
    password: str


class DoctorCreateSchema(BaseModel):
    email: EmailStr
    username: str
    full_name: str | None = None
    password: str
    director_id: int | None = None


class UserActiveUpdateSchema(BaseModel):
    is_active: bool


class UserResponseSchema(BaseModel):
    id: int
    email: str
    username: str
    full_name: str | None
    is_active: bool
    role: str  # "doctor" or "director"
    director_id: int | None = None  # Only populated for doctors
    roles: List[RoleSchema] = []
    created_at: datetime
    
    model_config = {"from_attributes": True}


class TokenResponseSchema(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserResponseSchema
