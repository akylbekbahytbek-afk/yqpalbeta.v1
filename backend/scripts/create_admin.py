import argparse
import os
import sys

# Ensure backend package is importable when running this script directly.
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Create first admin user for local/dev bootstrap.")
    parser.add_argument("--email", required=True, help="Admin user email")
    parser.add_argument("--username", required=True, help="Admin username")
    parser.add_argument("--password", required=True, help="Admin password")
    parser.add_argument("--full-name", default=None, help="Optional full name")
    parser.add_argument(
        "--user-role",
        choices=["doctor", "director"],
        default="director",
        help="Business role stored in user.role (default: director)",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    from app.core.database import SessionLocal
    from app.models import Role, User, UserRole
    from app.core.bootstrap import bootstrap_reference_data
    from app.services.auth_service import AuthService

    db = SessionLocal()
    try:
        print(f"Bootstrap admin provisioning start email={args.email} user_role={args.user_role}")
        bootstrap_reference_data(db)
        target_role = UserRole(args.user_role)
        user = db.query(User).filter(User.email == args.email).first()
        created = False

        if user is not None:
            if user.username != args.username:
                print(
                    f"Failed to create admin user: email {args.email} already exists with username {user.username}"
                )
                return 1
            if user.role != target_role:
                print(
                    f"Failed to create admin user: email {args.email} already exists with role {user.role.value}"
                )
                return 1
        else:
            existing_username = db.query(User).filter(User.username == args.username).first()
            if existing_username is not None:
                print(
                    f"Failed to create admin user: username {args.username} already exists for email {existing_username.email}"
                )
                return 1

            user = AuthService.register(
                db=db,
                email=args.email,
                username=args.username,
                password=args.password,
                full_name=args.full_name,
                role=target_role,
                director_id=None,
            )
            created = True

        admin_role = db.query(Role).filter(Role.name == "admin").first()
        if admin_role is None:
            admin_role = Role(name="admin", description="Administrator role")
            db.add(admin_role)
            db.commit()
            db.refresh(admin_role)

        if admin_role not in user.roles:
            user.roles.append(admin_role)
            db.commit()
            db.refresh(user)

        print(
            f"{'Created' if created else 'Reused existing'} admin user id={user.id} email={user.email} user_role={user.role.value} "
            f"system_roles={[r.name for r in user.roles]}"
        )
        return 0
    except Exception as exc:
        print(f"Failed to create admin user: {exc}")
        return 1
    finally:
        db.close()


if __name__ == "__main__":
    raise SystemExit(main())
