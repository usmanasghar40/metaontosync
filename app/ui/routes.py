from typing import Optional

from fastapi import APIRouter, Depends, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from app.db import SessionLocal
from app.models import Ontology


router = APIRouter()
templates = Jinja2Templates(directory="app/ui/templates")


def get_db() -> Session:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@router.get("/", response_class=HTMLResponse)
def index(
    request: Request,
    q: Optional[str] = None,
    source: Optional[str] = None,
    db: Session = Depends(get_db),
):
    query = select(Ontology).where(Ontology.is_active.is_(True))
    if source:
        query = query.where(Ontology.source == source)
    if q:
        like = f"%{q}%"
        query = query.where(or_(Ontology.title.ilike(like), Ontology.description.ilike(like)))
    ontologies = list(db.scalars(query.order_by(Ontology.title).limit(200)))
    # Ask the database, so the filter offers every source and not only those on this page.
    sources = db.scalars(select(Ontology.source).distinct()).all()
    return templates.TemplateResponse(
        "index.html",
        {
            "request": request,
            "ontologies": ontologies,
            "q": q or "",
            "source": source or "",
            "sources": sorted(sources),
        },
    )


@router.get("/ontologies/{ontology_id}", response_class=HTMLResponse)
def ontology_detail(request: Request, ontology_id: int, db: Session = Depends(get_db)):
    ontology = db.get(Ontology, ontology_id)
    return templates.TemplateResponse(
        "ontology.html",
        {"request": request, "ontology": ontology},
    )
