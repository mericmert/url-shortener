from pydantic import BaseModel


class UrlCreate(BaseModel):
    value: str


class UrlUpdate(BaseModel):
    url: str
