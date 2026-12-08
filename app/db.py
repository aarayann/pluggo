from contextlib import contextmanager

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from app.config import settings

#db engine
engine = create_engine(
    settings.sqlalchemy_url,
    pool_pre_ping=True,
    pool_size=2,
    max_overflow=3,
)

#session factory
SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    expire_on_commit=False,
)

class Base(DeclarativeBase):
    """Every table class inherits from this."""

#db dependency
def get_db():
    db = SessionLocal()

    try:
        yield db
    finally:
        db.close()

#transaction management
@contextmanager
def transaction(db: Session):
    try:
        yield
        db.commit()
    except Exception:
        db.rollback()
        raise

