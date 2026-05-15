from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from app.models import User, Role, UserRole
from app.repositories.user_repository import UserRepository
from app.core.security import SecurityUtils, pwd_context
from app.core.logging import logger


class AuthService:
    @staticmethod
    def register(db: Session, email: str, username: str, password: str, full_name: str | None = None, role: str | UserRole | None = None, director_id: int | None = None) -> User:
        SecurityUtils.validate_password_policy(password)

        # Check if user exists
        existing_user = UserRepository.get_by_email(db, email)
        if existing_user:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email already registered"
            )
        
        existing_username = UserRepository.get_by_username(db, username)
        if existing_username:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Username already taken"
            )
        
        # Role must be explicit to avoid accidental default doctor creation.
        if role is None:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Role must be provided explicitly"
            )

        # Validate role
        try:
            user_role = UserRole(role)
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Invalid role. Must be one of: {', '.join([r.value for r in UserRole])}"
            )
        
        # If creating a doctor, director_id can be set; if director, director_id must be None
        if user_role == UserRole.DIRECTOR and director_id is not None:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Directors cannot have a director_id"
            )
        
        # Validate director_id exists if provided
        if director_id is not None:
            director = UserRepository.get_by_id(db, director_id)
            if not director or director.role != UserRole.DIRECTOR:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Invalid director_id or director not found"
                )
        
        # Hash password and create user
        hashed_password = SecurityUtils.hash_password(password)
        user = UserRepository.create(
            db=db,
            email=email,
            username=username,
            hashed_password=hashed_password,
            full_name=full_name,
            role=user_role,
            director_id=director_id
        )
        
        # Assign default 'user' role if exists
        try:
            user_role_obj = db.query(Role).filter(Role.name == "user").first()
            if user_role_obj:
                user.roles.append(user_role_obj)
                db.commit()
                db.refresh(user)
        except Exception:
            # If role assignment fails, continue without blocking registration
            db.rollback()

        return user
    
    @staticmethod
    def authenticate(db: Session, email: str, password: str) -> User:
        user = UserRepository.get_by_email(db, email)

        if not user:
            logger.warning("Authentication failed email=%s reason=user_not_found", email)
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail={
                    "detail": "Authentication failed",
                    "error_code": "user_not_found",
                },
            )

        if not SecurityUtils.verify_password(password, user.hashed_password):
            logger.warning("Authentication failed email=%s reason=invalid_password", email)
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail={
                    "detail": "Authentication failed",
                    "error_code": "invalid_password",
                },
            )
        
        if not user.is_active:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="User account is disabled"
            )
        
        return user
    
    @staticmethod
    def get_user(db: Session, user_id: int) -> User:
        user = UserRepository.get_by_id(db, user_id)
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found"
            )
        return user
