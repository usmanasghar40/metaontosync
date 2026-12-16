import hashlib
import json
import logging
from datetime import datetime
from typing import Dict, Iterable, List, Optional

import requests
from sqlalchemy import select

from app.db import SessionLocal, engine
from app.models import Base, Ontology, SyncRun
from app.services.harvest.lov import fetch_lov
from app.services.harvest.obo import fetch_obo
from app.services.harvest.sparql import fetch_wikidata
from app.services.normalize import normalize_lov, normalize_obo, normalize_wikidata


logger = logging.getLogger(__name__)

# source name -> (fetch raw records, map one record to the shared schema)
SOURCES = {
    "obo": (fetch_obo, normalize_obo),
    "lov": (fetch_lov, normalize_lov),
    "wikidata": (fetch_wikidata, normalize_wikidata),
}


def _hash_payload(payload: Dict[str, str]) -> str:
    stable = json.dumps(payload, ensure_ascii=True, sort_keys=True)
    return hashlib.sha256(stable.encode("utf-8")).hexdigest()


def _upsert_ontologies(records: Iterable[Dict[str, str]], source: str) -> Dict[str, int]:
    created = 0
    updated = 0
    unchanged = 0
    seen_source_ids: List[str] = []
    dedupe_ids = set()

    with SessionLocal() as session:
        for record in records:
            source_id = record.get("source_id")
            if not source_id:
                continue
            if source_id in dedupe_ids:
                continue
            dedupe_ids.add(source_id)
            seen_source_ids.append(source_id)
            payload_for_hash = {k: v for k, v in record.items() if k != "raw_source"}
            data_hash = _hash_payload(payload_for_hash)

            existing = session.scalar(
                select(Ontology).where(
                    Ontology.source == source,
                    Ontology.source_id == source_id,
                )
            )
            if existing is None:
                ontology = Ontology(
                    source=source,
                    source_id=source_id,
                    uri=record.get("uri"),
                    title=record.get("title"),
                    description=record.get("description"),
                    version=record.get("version"),
                    version_iri=record.get("version_iri"),
                    license=record.get("license"),
                    homepage=record.get("homepage"),
                    publisher=record.get("publisher"),
                    creator=record.get("creator"),
                    prefix=record.get("prefix"),
                    namespace=record.get("namespace"),
                    raw_source=record.get("raw_source"),
                    data_hash=data_hash,
                    retrieved_at=datetime.utcnow(),
                    last_modified=datetime.utcnow(),
                    is_active=True,
                    created_at=datetime.utcnow(),
                    updated_at=datetime.utcnow(),
                )
                session.add(ontology)
                created += 1
                continue

            if existing.data_hash != data_hash:
                existing.uri = record.get("uri")
                existing.title = record.get("title")
                existing.description = record.get("description")
                existing.version = record.get("version")
                existing.version_iri = record.get("version_iri")
                existing.license = record.get("license")
                existing.homepage = record.get("homepage")
                existing.publisher = record.get("publisher")
                existing.creator = record.get("creator")
                existing.prefix = record.get("prefix")
                existing.namespace = record.get("namespace")
                existing.raw_source = record.get("raw_source")
                existing.data_hash = data_hash
                existing.retrieved_at = datetime.utcnow()
                existing.updated_at = datetime.utcnow()
                existing.is_active = True
                updated += 1
            else:
                existing.retrieved_at = datetime.utcnow()
                existing.is_active = True
                unchanged += 1

        if seen_source_ids:
            session.query(Ontology).filter(
                Ontology.source == source,
                ~Ontology.source_id.in_(seen_source_ids),
            ).update({"is_active": False, "updated_at": datetime.utcnow()}, synchronize_session=False)

        session.commit()

    return {"created": created, "updated": updated, "unchanged": unchanged, "total": created + updated + unchanged}


def run_sync(sources: Optional[List[str]] = None) -> Dict[str, Dict]:
    Base.metadata.create_all(engine)

    sources = sources or list(SOURCES)
    stats: Dict[str, Dict] = {}

    with SessionLocal() as session:
        sync_run = SyncRun(started_at=datetime.utcnow(), source=",".join(sources))
        session.add(sync_run)
        session.commit()
        sync_run_id = sync_run.id

    for source in sources:
        if source not in SOURCES:
            continue
        fetch, normalize = SOURCES[source]

        # One unavailable registry must not abort the others. Skipping the upsert
        # also keeps that source's existing records active.
        try:
            records = [normalize(item) for item in fetch()]
        except (requests.RequestException, ValueError) as exc:
            logger.warning("Harvest from %s failed: %s", source, exc)
            stats[source] = {"error": str(exc)}
            continue

        stats[source] = _upsert_ontologies(records, source)

    with SessionLocal() as session:
        sync_run = session.get(SyncRun, sync_run_id)
        sync_run.finished_at = datetime.utcnow()
        sync_run.stats = json.dumps(stats, ensure_ascii=True, sort_keys=True)
        session.commit()

    return stats
