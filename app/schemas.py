from datetime import datetime
from typing import Optional

from pydantic import BaseModel


class OntologyOut(BaseModel):
    id: int
    source: str
    source_id: str
    uri: Optional[str] = None
    title: Optional[str] = None
    description: Optional[str] = None
    version: Optional[str] = None
    version_iri: Optional[str] = None
    license: Optional[str] = None
    homepage: Optional[str] = None
    publisher: Optional[str] = None
    creator: Optional[str] = None
    prefix: Optional[str] = None
    namespace: Optional[str] = None
    retrieved_at: Optional[datetime] = None
    last_modified: Optional[datetime] = None
    is_active: bool
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class SyncRunOut(BaseModel):
    id: int
    source: Optional[str] = None
    started_at: datetime
    finished_at: Optional[datetime] = None
    stats: Optional[str] = None

    class Config:
        from_attributes = True
