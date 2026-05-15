from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
from .config import get_settings

# Use the project-wide Base declared in app.models.base to keep a single metadata
# source-of-truth. This prevents having multiple declarative_base() instances
# which lead to tables not being created/recognized across modules.
settings = get_settings()

engine = create_engine(
    settings.DATABASE_URL,
    echo=settings.DEBUG,
    pool_pre_ping=True
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Import the Base defined in app.models.base so all models share the same metadata
try:
    from app.models.base import Base as Base
except Exception:
    # Fallback: create a local Base if import fails (should not happen in normal usage)
    from sqlalchemy.ext.declarative import declarative_base
    Base = declarative_base()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def check_database_connection() -> None:
    with engine.connect() as connection:
        connection.execute(text("SELECT 1"))
