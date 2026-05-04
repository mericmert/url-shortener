from sqlalchemy import String, Text
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    pass


class UrlMapping(Base):
    __tablename__ = "urls"

    short_code: Mapped[str] = mapped_column(String(16), primary_key=True)
    owner: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    long_url: Mapped[str] = mapped_column(Text, nullable=False, index=True)
