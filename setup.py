#!/usr/bin/env python3
"""
DEV-ONLY setup script.

This script uses SQLAlchemy create_all() for local convenience and is not the
canonical deployment path. Use Alembic migrations for real initialization.
"""
import os
import sys
from pathlib import Path

# Add backend to path
backend_path = Path(__file__).parent / "backend"
sys.path.insert(0, str(backend_path))

from app.core.database import SessionLocal, engine, Base
from app.models import Role
from app.core.logging import logger

def init_database():
    """Initialize database with schema and default data for local development only."""
    print("🔧 Initializing YqpalAI database...")
    
    try:
        # Create all tables
        Base.metadata.create_all(bind=engine)
        print("✅ Tables created successfully")
        
        # Initialize default roles
        db = SessionLocal()
        
        # Check and create roles
        user_role = db.query(Role).filter(Role.name == "user").first()
        admin_role = db.query(Role).filter(Role.name == "admin").first()
        
        if not user_role:
            user_role = Role(name="user", description="Standard user role")
            db.add(user_role)
            print("✅ Created 'user' role")
        
        if not admin_role:
            admin_role = Role(name="admin", description="Administrator role")
            db.add(admin_role)
            print("✅ Created 'admin' role")
        
        db.commit()
        db.close()
        
        print("\n✅ Database initialization complete!")
        print("\n📋 Next steps:")
        print("1. Start backend: cd backend && python main.py")
        print("2. Start frontend: cd frontend && npm run dev")
        print("3. Access at http://localhost:3000")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    init_database()
