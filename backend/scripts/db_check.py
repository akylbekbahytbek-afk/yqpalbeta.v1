"""
DEV-ONLY diagnostic helper.

This script is for local inspection only and is not part of the canonical
deployment, migration, smoke, or readiness verification path.
"""

from app.core.database import SessionLocal
from app.models.role import Role
from app.models.user import User

if __name__ == '__main__':
    db = SessionLocal()
    try:
        roles = db.query(Role).all()
        users = db.query(User).all()
        print('Roles:')
        for r in roles:
            print(r.id, r.name)
        print('\nUsers:')
        for u in users:
            print(u.id, u.email, u.username)
    except Exception as e:
        print('Error querying DB:', e)
    finally:
        db.close()
