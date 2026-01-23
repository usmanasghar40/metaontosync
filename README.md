# MetaOntoSync

MetaOntoSync harvests, normalizes, and synchronizes ontology metadata
from multiple sources (OBO Foundry, LOV, and Wikidata SPARQL).
It exposes a REST API and a small UI for browsing the registry.

## Features
- Harvest from JSON APIs and SPARQL endpoints
- Normalize into a single schema
- Track changes across sync runs
- Simple FastAPI + Jinja2 UI
- Search/filter by source and keywords

## Setup
```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Run a sync
```bash
PYTHONPATH=. python scripts/sync_once.py
```

## Start the server
```bash
PYTHONPATH=. uvicorn app.main:app --reload --port 8000
```

Open `http://localhost:8000/` for the UI.  
API base: `http://localhost:8000/api/ontologies`

## API examples
```bash
curl "http://localhost:8000/api/ontologies?limit=2"
curl "http://localhost:8000/api/ontologies?q=health&source=obo"
curl "http://localhost:8000/api/sync/runs"
```

## Data sources
- OBO Foundry (JSON-LD): http://purl.obolibrary.org/meta/ontologies.jsonld
- LOV API: https://lov.linkeddata.es/dataset/lov/api/v2/vocabulary/list
- Wikidata SPARQL: https://query.wikidata.org/sparql

## Notes
- Wikidata queries are capped at 200 results for fast demo runs.
- The local SQLite database is `metaontosync.db`.
