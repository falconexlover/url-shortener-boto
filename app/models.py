from datetime import datetime

from pydantic import BaseModel, HttpUrl


class Link(BaseModel):
    id: int
    code: str
    original_url: HttpUrl
    created_at: datetime
    clicks: int


class ShortenRequest(BaseModel):
    url: str


class ShortenWithCodeRequest(BaseModel):
    url: str
    code: str


class UpdateLinkRequest(BaseModel):
    url: str


class ShortenResponse(BaseModel):
    short_url: str
    code: str


class MessageResponse(BaseModel):
    detail: str

