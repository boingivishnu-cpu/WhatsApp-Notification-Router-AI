from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

try:
    from .config import DATABASE_URL
    from .models import Base
except ImportError:  # pragma: no cover - fallback for direct script execution
    from config import DATABASE_URL
    from models import Base

engine = create_engine(
    DATABASE_URL,
    echo=False,
)

SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    autocommit=False,
)


def create_database():

    Base.metadata.create_all(engine)


def get_db():

    db = SessionLocal()

    try:

        yield db

    finally:

        db.close()