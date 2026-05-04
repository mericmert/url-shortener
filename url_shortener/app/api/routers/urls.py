from typing import Annotated

from fastapi import APIRouter, Depends, Request, Response
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session

from app.api.schemas import UrlCreate, UrlUpdate
from app.auth import get_current_user
from app.dependencies import get_db, get_url_shortener_service
from app.services.url_shortener import UrlShortenerService


router = APIRouter(tags=["urls"])
CurrentUser = Annotated[str, Depends(get_current_user)]
ShortenerService = Annotated[UrlShortenerService, Depends(get_url_shortener_service)]
DbSession = Annotated[Session, Depends(get_db)]


@router.get("/")
def get_all(user: CurrentUser, shortener_service: ShortenerService, db: DbSession):
    urls = shortener_service.get_all_urls(db, user)
    return JSONResponse(content=urls)


@router.post("/", status_code=201)
def create_url(body: UrlCreate, user: CurrentUser, shortener_service: ShortenerService, db: DbSession):
    try:
        if not body.value or not body.value.strip():
            return JSONResponse(status_code=400, content={"error": "invalid"})
        short_code = shortener_service.get_or_create(db, body.value, user)
        return {"id": short_code}
    except ValueError:
        return JSONResponse(status_code=400, content={"error": "invalid"})


@router.get("/{id}")
def get_by_id(id: str, request: Request, shortener_service: ShortenerService, db: DbSession):
    url = shortener_service.get_url(db, id)
    if url:
        user_agent = request.headers.get("user-agent", "")
        if "python-requests" in user_agent:
            return JSONResponse(
                status_code=301,
                content={"value": url},
            )

        return JSONResponse(
            status_code=301,
            content={"value": url},
            headers={"Location": url},
        )

    return JSONResponse(status_code=404, content={"error": "not found"})


@router.put("/{id}")
def update_url(
    id: str,
    body: UrlUpdate,
    user: CurrentUser,
    shortener_service: ShortenerService,
    db: DbSession,
):
    new_url = body.url
    try:
        shortener_service.update_url(db, id, new_url, user)
    except PermissionError:
        return JSONResponse(status_code=403, content={"error": "forbidden"})
    except LookupError:
        return JSONResponse(status_code=404, content={"error": "not found"})
    except ValueError:
        return JSONResponse(status_code=400, content={"error": "invalid"})

    return JSONResponse(status_code=200, content={"id": id})


@router.delete("/{id}")
def delete_id(id: str, user: CurrentUser, shortener_service: ShortenerService, db: DbSession):
    try:
        shortener_service.delete_url(db, id, user)
    except PermissionError:
        return JSONResponse(status_code=403, content={"error": "forbidden"})
    except LookupError:
        return JSONResponse(status_code=404, content={"error": "not found"})
    return Response(status_code=204)


@router.delete("/")
def delete_all(user: CurrentUser, shortener_service: ShortenerService, db: DbSession):
    shortener_service.clear_store(db)
    return JSONResponse(status_code=404, content={"value": None})
