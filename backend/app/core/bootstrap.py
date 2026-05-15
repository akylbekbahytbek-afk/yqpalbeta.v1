from sqlalchemy.orm import Session

from app.models import Role
from app.core.logging import logger


DEFAULT_ROLES = [
    ("user", "Standard user role"),
    ("admin", "Administrator role"),
]

def bootstrap_reference_data(db: Session) -> None:
    for role_name, role_desc in DEFAULT_ROLES:
        existing_role = db.query(Role).filter(Role.name == role_name).first()
        if existing_role is None:
            db.add(Role(name=role_name, description=role_desc))

    db.commit()
    logger.info("Bootstrap complete: ensured default roles")
