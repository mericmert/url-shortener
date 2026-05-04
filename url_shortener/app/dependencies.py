from collections.abc import Generator

from sqlalchemy.orm import Session

from app.core.db import SessionLocal
from app.services.url_shortener import UrlShortenerService

# Create a single instance of the service
_url_shortener_service = UrlShortenerService()


def get_db() -> Generator[Session, None, None]:
    """Get database session dependency."""
    session = SessionLocal()
    try:
        yield session
    finally:
        session.close()


def get_url_shortener_service() -> UrlShortenerService:
    """Get the URL shortener service instance."""
    return _url_shortener_service
