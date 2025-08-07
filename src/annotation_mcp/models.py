from uuid import uuid4
from pydantic import BaseModel, Field

def _new_id() -> str:
    return uuid4().hex

class Annotation(BaseModel):
    id: str = Field(default_factory=_new_id)
    text: str
    check: bool

class Page(BaseModel):
    id: str = Field(default_factory=_new_id)
    title: str
    description: str
    annotations: list[Annotation]

class PageResume(BaseModel):
    id: str
    title: str
    description: str

class Container(BaseModel):
    pages: list[Page]
