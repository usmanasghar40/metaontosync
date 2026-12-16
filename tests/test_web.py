from fastapi.testclient import TestClient

from app.main import app
from app.services import sync


def seed(monkeypatch):
    for name, records in {
        "obo": [{"id": "go", "title": "Gene Ontology"}],
        "wikidata": [{"qid": "Q1", "label": "Health ontology"}],
    }.items():
        monkeypatch.setitem(sync.SOURCES, name, (lambda r=records: r, sync.SOURCES[name][1]))
    sync.run_sync(["obo", "wikidata"])


def test_api_filters_by_source_and_text(monkeypatch):
    seed(monkeypatch)
    client = TestClient(app)
    assert [o["title"] for o in client.get("/api/ontologies?source=obo").json()] == ["Gene Ontology"]
    assert [o["source"] for o in client.get("/api/ontologies?q=health").json()] == ["wikidata"]
    assert client.get("/api/ontologies/999").status_code == 404
    assert len(client.get("/api/sync/runs").json()) == 1


def test_ui_offers_every_source(monkeypatch):
    seed(monkeypatch)
    page = TestClient(app).get("/?source=obo").text
    assert 'value="wikidata"' in page and "Gene Ontology" in page
