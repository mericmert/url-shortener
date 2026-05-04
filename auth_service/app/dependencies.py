from collections.abc import Generator

from sqlalchemy.orm import Session

from app.core.db import SessionLocal
from app.services.auth import AuthService

# Create a single instance of the service
_auth_service = AuthService()


def get_db() -> Generator[Session, None, None]:
    """Get database session dependency."""
    session = SessionLocal()
    try:
        yield session
    finally:
        session.close()


def get_auth_service() -> AuthService:
    """Get the auth service instance."""
    return _auth_service
