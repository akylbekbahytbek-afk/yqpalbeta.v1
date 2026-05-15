"""
DEV-ONLY helper.

This script uses SQLAlchemy create_all() and is not the canonical deployment path.
Use Alembic migrations for real initialization and deployment.
"""

import os
from sqlalchemy import select
from app.core.database import SessionLocal, engine, Base
from app.models import *
from app.models.therapy import Therapy
from sqlalchemy import select
from app.core.logging import logger

def init_db():
    """Initialize database with default roles for local development only."""
    # Create tables
    Base.metadata.create_all(bind=engine)
    logger.info("Database tables created")
    
    # Create default roles
    db = SessionLocal()
    try:
        # Check if roles exist
        user_role = db.query(Role).filter(Role.name == "user").first()
        admin_role = db.query(Role).filter(Role.name == "admin").first()
        
        if not user_role:
            user_role = Role(name="user", description="Standard user role")
            db.add(user_role)
            logger.info("Created 'user' role")
        
        if not admin_role:
            admin_role = Role(name="admin", description="Administrator role")
            db.add(admin_role)
            logger.info("Created 'admin' role")
        
        db.commit()
        logger.info("Database initialization complete")
        # seed therapies if none exist
        existing = db.execute(select(Therapy)).scalars().first()
        if not existing:
            for name, scope, desc in [
                ("FOLFOX", "colorectal", "FOLFOX regimen"),
                ("Cisplatin", "various", "Cisplatin regimen"),
                ("Carboplatin", "various", "Carboplatin regimen"),
            ]:
                t = Therapy(name=name, cancer_type_scope=scope, description=desc)
                db.add(t)
            db.commit()
            logger.info("Seeded default therapies")
    except Exception as e:
        logger.error(f"Error initializing database: {str(e)}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    init_db()
