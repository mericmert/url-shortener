from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.api.schemas import UserCreate, UserLogin, UserUpdate
from app.dependencies import get_auth_service, get_db
from app.services.auth import AuthService

router = APIRouter(tags=["users"])
DbSession = Annotated[Session, Depends(get_db)]
AuthServiceDep = Annotated[AuthService, Depends(get_auth_service)]


@router.post("/", status_code=201)
def register_user(user: UserCreate, db: DbSession, auth_service: AuthServiceDep):
    if not auth_service.register_user(db, user.username, user.password):
        raise HTTPException(status_code=409, detail="duplicate")
    return {"message": "User created"}


@router.put("/")
def change_password(user: UserUpdate, db: DbSession, auth_service: AuthServiceDep):
    if not auth_service.change_password(db, user.username, user.old_password, user.new_password):
        raise HTTPException(status_code=403, detail="forbidden")
    return {"message": "Password updated"}


@router.post("/login")
def login(user: UserLogin, db: DbSession, auth_service: AuthServiceDep):
    token = auth_service.login(db, user.username, user.password)
    if not token:
        raise HTTPException(status_code=403, detail="forbidden")
    return {"access_token": token, "token_type": "bearer"}
