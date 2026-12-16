# MetaOntoSync

[![tests](https://github.com/usmanasghar40/metaontosync/actions/workflows/tests.yml/badge.svg)](https://github.com/usmanasghar40/metaontosync/actions/workflows/tests.yml)
![Python 3.12](https://img.shields.io/badge/python-3.12-blue)

A small ontology registry. It harvests metadata from several public catalogues, maps each one to a
single schema, records what changed between runs, and serves the result through a REST API and a
web page.

![Searching the registry for "gene"](docs/registry-ui.png)

## How it works

```mermaid
flowchart LR
    subgraph Sources
        A[OBO Foundry<br/>JSON-LD]
        B[Wikidata<br/>SPARQL]
        C[Linked Open Vocabularies<br/>REST]
    end
    A --> N[Normalise to<br/>one schema]
    B --> N
    C --> N
    N --> H{Hash differs<br/>from stored?}
    H -->|new| D[(SQLite)]
    H -->|changed| D
    H -->|gone| D
    D --> API[FastAPI<br/>/api/ontologies]
    D --> UI[Search page]
```

- **Change tracking.** Each record is hashed, so a run reports what was created, updated or left
  unchanged, and entries that disappear upstream are marked inactive rather than deleted.
- **Fault isolation.** If one catalogue is unreachable, the run records the error, keeps that
  source's existing records and carries on with the others.
- **History.** Every run is stored with its statistics and exposed at `/api/sync/runs`.

On 16 December 2026 a fresh run stored 269 ontologies from OBO Foundry and 164 from Wikidata
(the Wikidata query is capped at 200 rows). The LOV list API returned 404 that day, which the run
reported without stopping.

## Run it

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

PYTHONPATH=. python scripts/sync_once.py                  # harvest
PYTHONPATH=. uvicorn app.main:app --reload --port 8000    # serve
```

Then open <http://localhost:8000/> for the search page and <http://localhost:8000/docs> for the
interactive API documentation.

```bash
curl "http://localhost:8000/api/ontologies?q=health&source=obo"
curl "http://localhost:8000/api/sync/runs"
curl -X POST "http://localhost:8000/api/sync/run"
```

## Tests

```bash
pip install pytest httpx
python -m pytest
```

The tests replace the three catalogues with fixtures, so they run offline against a temporary
database. They cover change tracking, a failing source, the API filters and the search page.

## Layout

```
app/services/harvest/   one fetcher per catalogue
app/services/normalize.py   mapping to the shared schema
app/services/sync.py    upsert, change detection, run statistics
app/api/, app/ui/       REST endpoints and Jinja2 pages
tests/                  pytest suite
```
