from sqlalchemy.orm import Session
from sqlalchemy import select
from app.models import User, Role, UserRole


class UserRepository:
    @staticmethod
    def get_by_email(db: Session, email: str) -> User | None:
        return db.query(User).filter(User.email == email).first()
    
    @staticmethod
    def get_by_username(db: Session, username: str) -> User | None:
        return db.query(User).filter(User.username == username).first()
    
    @staticmethod
    def get_by_id(db: Session, user_id: int) -> User | None:
        return db.query(User).filter(User.id == user_id).first()
    
    @staticmethod
    def create(db: Session, email: str, username: str, hashed_password: str, full_name: str | None = None, role: UserRole | None = None, director_id: int | None = None) -> User:
        if role is None:
            raise ValueError("role must be provided explicitly")
        user = User(
            email=email,
            username=username,
            hashed_password=hashed_password,
            full_name=full_name,
            role=role,
            director_id=director_id
        )
        db.add(user)
        db.commit()
        db.refresh(user)
        return user
    
    @staticmethod
    def assign_role(db: Session, user_id: int, role_id: int):
        user = db.query(User).filter(User.id == user_id).first()
        role = db.query(Role).filter(Role.id == role_id).first()
        if user and role:
            user.roles.append(role)
            db.commit()
            db.refresh(user)
        return user
    
    @staticmethod
    def list_all(db: Session):
        return db.query(User).all()

    @staticmethod
    def list_for_admin(db: Session, role: str | None = None, is_active: bool | None = None):
        users = db.query(User).all()
        if role:
            if role in {r.value for r in UserRole}:
                users = [u for u in users if u.role and u.role.value == role]
            elif role == "admin":
                users = [u for u in users if any(r.name == "admin" for r in u.roles)]
        if is_active is not None:
            users = [u for u in users if u.is_active == is_active]
        return users

    @staticmethod
    def set_active(db: Session, user_id: int, is_active: bool) -> User | None:
        user = UserRepository.get_by_id(db, user_id)
        if user is None:
            return None
        user.is_active = is_active
        db.add(user)
        db.commit()
        db.refresh(user)
        return user
    
    @staticmethod
    def list_doctors_by_director(db: Session, director_id: int):
        """List all doctors created by a specific director"""
        return db.query(User).filter(
            User.director_id == director_id,
            User.role == UserRole.DOCTOR
        ).all()
