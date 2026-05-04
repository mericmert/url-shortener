from pwdlib import PasswordHash
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.models import User
from app.jwt_utils import create_jwt_token


class AuthService:
    def __init__(self) -> None:
        self._password_hash = PasswordHash.recommended()

    def register_user(self, session: Session, username: str, password: str) -> bool:
        """Register a new user."""
        session.add(
            User(username=username, password_hash=self._password_hash.hash(password))
        )
        try:
            session.commit()
            return True
        except IntegrityError:
            session.rollback()
            return False

    def change_password(
        self,
        session: Session,
        username: str,
        old_password: str,
        new_password: str,
    ) -> bool:
        """Change user password."""
        user = session.execute(
            select(User).where(User.username == username)
        ).scalar_one_or_none()
        if not user or not self._password_hash.verify(old_password, user.password_hash):
            return False
        user.password_hash = self._password_hash.hash(new_password)
        try:
            session.commit()
        except IntegrityError:
            session.rollback()
            return False
        return True

    def login(self, session: Session, username: str, password: str) -> str | None:
        """Authenticate user and return JWT token if successful."""
        user = session.execute(
            select(User).where(User.username == username)
        ).scalar_one_or_none()
        if not user or not self._password_hash.verify(password, user.password_hash):
            return None
        return create_jwt_token(username)
