import os
import sys

# Ensure backend package is importable when running this script directly.
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))


def main() -> int:
    from app.core.bootstrap import bootstrap_reference_data
    from app.core.database import SessionLocal

    db = SessionLocal()
    try:
        bootstrap_reference_data(db)
        print("Reference data bootstrap complete.")
        return 0
    except Exception as exc:
        print(f"Reference data bootstrap failed: {exc}")
        return 1
    finally:
        db.close()


if __name__ == "__main__":
    raise SystemExit(main())
