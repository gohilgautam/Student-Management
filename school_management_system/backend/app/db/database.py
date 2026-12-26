from collections.abc import Generator

from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from app.core.config import settings


# Create database engine
engine = create_engine(
    settings.sqlalchemy_url,

    # Check reused connections
    pool_pre_ping=True,

    # Maintain up to 3 pooled connections
    pool_size=3,

    # Allow 2 additional temporary connections
    max_overflow=2,

    # Maximum wait for a pooled connection
    pool_timeout=10,

    # Database connection timeout
    connect_args={"connect_timeout": 10},

    # Hide SQL parameter values in logs
    hide_parameters=True,
)


# Create session factory
SessionLocal = sessionmaker(
    bind=engine,
    expire_on_commit=False,
)


# FastAPI database dependency
def get_db() -> Generator[Session, None, None]:

    with SessionLocal() as db:
        yield db