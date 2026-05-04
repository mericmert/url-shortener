from app.core.config import get_database_url
from app.core.models import Base
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker


engine = create_engine(get_database_url(), pool_pre_ping=True)

SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    autocommit=False,
    expire_on_commit=False,
)


def init_db() -> None:
    Base.metadata.create_all(bind=engine)
