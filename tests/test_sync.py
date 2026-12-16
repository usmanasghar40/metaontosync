import requests

from app.db import SessionLocal
from app.models import Ontology
from app.services import sync
from app.services.normalize import normalize_obo


def fake_source(monkeypatch, name, records):
    _, normalize = sync.SOURCES[name]
    monkeypatch.setitem(sync.SOURCES, name, (lambda: records, normalize))


def rows():
    with SessionLocal() as session:
        return {o.source_id: o for o in session.query(Ontology)}


GO = {"id": "go", "title": "Gene Ontology"}
HP = {"id": "hp", "title": "Human Phenotype Ontology"}


def test_second_run_reports_unchanged(monkeypatch):
    fake_source(monkeypatch, "obo", [GO, HP])
    assert sync.run_sync(["obo"])["obo"] == {"created": 2, "updated": 0, "unchanged": 0, "total": 2}
    assert sync.run_sync(["obo"])["obo"] == {"created": 0, "updated": 0, "unchanged": 2, "total": 2}


def test_edits_and_removals_are_tracked(monkeypatch):
    fake_source(monkeypatch, "obo", [GO, HP])
    sync.run_sync(["obo"])

    fake_source(monkeypatch, "obo", [{**GO, "title": "Gene Ontology (GO)"}])
    assert sync.run_sync(["obo"])["obo"]["updated"] == 1
    assert rows()["go"].title == "Gene Ontology (GO)"
    assert rows()["hp"].is_active is False


def test_a_failing_source_does_not_stop_the_others(monkeypatch):
    fake_source(monkeypatch, "lov", [{"prefix": "foaf", "uri": "http://xmlns.com/foaf/0.1/"}])
    sync.run_sync(["lov"])

    def offline():
        raise requests.HTTPError("404 Client Error")

    monkeypatch.setitem(sync.SOURCES, "lov", (offline, sync.SOURCES["lov"][1]))
    fake_source(monkeypatch, "obo", [GO])
    stats = sync.run_sync(["lov", "obo"])

    assert "404" in stats["lov"]["error"]
    assert stats["obo"]["created"] == 1
    assert rows()["foaf"].is_active is True


def test_normalize_picks_text_from_nested_values():
    record = normalize_obo({"id": "x", "title": [{"label": "X ontology"}], "license": {"label": "CC BY 4.0"}})
    assert record["title"] == "X ontology"
    assert record["license"] == "CC BY 4.0"
