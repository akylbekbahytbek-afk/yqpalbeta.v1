"""
User role model overview.

Business role:
- User.role (doctor | director)

System roles:
- User.roles many-to-many (for example: admin)

Provisioning chain:
- ADMIN creates DIRECTOR accounts
- DIRECTOR creates DOCTOR accounts
"""

from sqlalchemy import Column, String, Boolean, Integer, ForeignKey, Enum as SQLEnum
from sqlalchemy.orm import relationship
from enum import Enum
from .base import BaseModel
from .role import user_roles


class UserRole(str, Enum):
    DOCTOR = "doctor"
    DIRECTOR = "director"


class User(BaseModel):
    __tablename__ = "user"
    
    email = Column(String(255), unique=True, nullable=False, index=True)
    username = Column(String(100), unique=True, nullable=False, index=True)
    full_name = Column(String(255), nullable=True)
    hashed_password = Column(String(255), nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)
    
    # Role-based access control: doctor or director
    role = Column(SQLEnum(UserRole), nullable=False, index=True)
    
    # Director ID: links doctor to their director, NULL for directors
    director_id = Column(Integer, ForeignKey("user.id", ondelete="SET NULL"), nullable=True, index=True)
    
    # Relationships
    roles = relationship("Role", secondary=user_roles, back_populates="users")
    
    # Self-referential relationship for director->doctors
    director = relationship("User", remote_side="User.id", backref="doctors")

