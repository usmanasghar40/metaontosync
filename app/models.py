from datetime import datetime

from sqlalchemy import Boolean, Column, DateTime, Integer, String, Text, UniqueConstraint
from sqlalchemy.orm import declarative_base


Base = declarative_base()


class Ontology(Base):
    __tablename__ = "ontologies"
    __table_args__ = (UniqueConstraint("source", "source_id", name="uq_source_id"),)

    id = Column(Integer, primary_key=True)
    source = Column(String, nullable=False)
    source_id = Column(String, nullable=False)
    uri = Column(String)
    title = Column(String)
    description = Column(Text)
    version = Column(String)
    version_iri = Column(String)
    license = Column(String)
    homepage = Column(String)
    publisher = Column(String)
    creator = Column(String)
    prefix = Column(String)
    namespace = Column(String)
    raw_source = Column(Text)
    data_hash = Column(String, nullable=False)
    retrieved_at = Column(DateTime, default=datetime.utcnow)
    last_modified = Column(DateTime)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow)


class SyncRun(Base):
    __tablename__ = "sync_runs"

    id = Column(Integer, primary_key=True)
    source = Column(String)
    started_at = Column(DateTime, default=datetime.utcnow)
    finished_at = Column(DateTime)
    stats = Column(Text)
