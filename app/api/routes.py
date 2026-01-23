from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from app.db import SessionLocal
from app.models import Ontology, SyncRun
from app.schemas import OntologyOut, SyncRunOut
from app.services.sync import run_sync


router = APIRouter(prefix="/api")


def get_db() -> Session:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@router.get("/ontologies", response_model=List[OntologyOut])
def list_ontologies(
    q: Optional[str] = Query(default=None),
    source: Optional[str] = Query(default=None),
    active: Optional[bool] = Query(default=True),
    limit: int = Query(default=200, ge=1, le=1000),
    db: Session = Depends(get_db),
) -> List[Ontology]:
    query = select(Ontology)
    if active is not None:
        query = query.where(Ontology.is_active == active)
    if source:
        query = query.where(Ontology.source == source)
    if q:
        like = f"%{q}%"
        query = query.where(or_(Ontology.title.ilike(like), Ontology.description.ilike(like)))
    query = query.limit(limit)
    return list(db.scalars(query))


@router.get("/ontologies/{ontology_id}", response_model=OntologyOut)
def get_ontology(ontology_id: int, db: Session = Depends(get_db)) -> Ontology:
    ontology = db.get(Ontology, ontology_id)
    if ontology is None:
        raise HTTPException(status_code=404, detail="Ontology not found")
    return ontology


@router.get("/sync/runs", response_model=List[SyncRunOut])
def list_sync_runs(db: Session = Depends(get_db)) -> List[SyncRun]:
    return list(db.scalars(select(SyncRun).order_by(SyncRun.started_at.desc()).limit(20)))


@router.post("/sync/run")
def trigger_sync() -> dict:
    stats = run_sync()
    return {"status": "ok", "stats": stats}
