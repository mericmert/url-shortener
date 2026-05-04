import os
from urllib.parse import quote_plus

from dotenv import load_dotenv


load_dotenv()


def normalize_database_url(url: str) -> str:
    if url.startswith("postgres://"):
        return url.replace("postgres://", "postgresql+psycopg://", 1)
    if url.startswith("postgresql://"):
        return url.replace("postgresql://", "postgresql+psycopg://", 1)
    return url


def get_database_url() -> str:
    url = os.getenv("DATABASE_URL")
    if url:
        return normalize_database_url(url)

    host = os.getenv("AUTH_DB_HOST", "localhost")
    name = os.getenv("AUTH_DB_NAME", "auth")
    user = os.getenv("AUTH_DB_USER", "postgres")
    password = os.getenv("AUTH_DB_PASSWORD", "postgres")
    port = os.getenv("DB_PORT", "5432")

    return normalize_database_url(
        f"postgresql://{quote_plus(user)}:{quote_plus(password)}@{host}:{port}/{name}"
    )
