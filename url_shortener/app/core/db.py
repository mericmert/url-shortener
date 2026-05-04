from app.core.config import get_database_url
from app.core.models import Base
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker


engine = create_engine(get_database_url(), pool_pre_ping=True)
URL_HI_SEQUENCE = "url_shortener_hi_seq"

SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    autocommit=False,
    expire_on_commit=False,
)


def init_db() -> None:
    Base.metadata.create_all(bind=engine)
    if engine.dialect.name == "postgresql":
        with engine.begin() as connection:
            connection.execute(
                text(
                    f"CREATE SEQUENCE IF NOT EXISTS {URL_HI_SEQUENCE} START 0 INCREMENT 1 MINVALUE 0"
                )
            )
