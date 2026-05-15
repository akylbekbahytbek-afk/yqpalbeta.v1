"""
DEV-ONLY helper.

This script grants the admin role to an existing local user. It is not part of
the canonical deployment, migration, smoke, or readiness verification path.
"""

import sys
from app.core.database import SessionLocal
from app.models.role import Role
from app.models.user import User

if len(sys.argv) < 2:
    print('Usage: python grant_admin.py user_email')
    sys.exit(1)

email = sys.argv[1]

db = SessionLocal()
try:
    user = db.query(User).filter(User.email == email).first()
    if not user:
        print('User not found')
        sys.exit(1)
    admin_role = db.query(Role).filter(Role.name == 'admin').first()
    if not admin_role:
        print('Admin role not found')
        sys.exit(1)
    if admin_role in user.roles:
        print('User already admin')
    else:
        user.roles.append(admin_role)
        db.commit()
        print('Granted admin to', user.email)
finally:
    db.close()
