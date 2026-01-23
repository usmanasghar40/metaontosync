import json
from typing import Any, Dict, Optional


def _pick_text(value: Any) -> Optional[str]:
    if value is None:
        return None
    if isinstance(value, str):
        return value
    if isinstance(value, list):
        for item in value:
            text = _pick_text(item)
            if text:
                return text
        return None
    if isinstance(value, dict):
        if "value" in value and isinstance(value["value"], str):
            return value["value"]
        for key in ("label", "title", "name", "prefLabel"):
            if key in value and isinstance(value[key], str):
                return value[key]
        return None
    return str(value)


def normalize_obo(raw: Dict[str, Any]) -> Dict[str, Any]:
    return {
        "source": "obo",
        "source_id": raw.get("id"),
        "uri": raw.get("ontology_purl") or raw.get("uri"),
        "title": _pick_text(raw.get("title")),
        "description": _pick_text(raw.get("description")),
        "version": _pick_text(raw.get("version")),
        "version_iri": raw.get("versionIRI") or raw.get("version_iri"),
        "license": _pick_text(raw.get("license") or raw.get("license_url")),
        "homepage": _pick_text(raw.get("homepage")),
        "publisher": _pick_text(raw.get("publisher")),
        "creator": _pick_text(raw.get("owner") or raw.get("creator")),
        "prefix": raw.get("preferredPrefix") or raw.get("preferred_prefix"),
        "namespace": raw.get("namespace") or raw.get("id"),
        "raw_source": json.dumps(raw, ensure_ascii=True, sort_keys=True),
    }


def normalize_lov(raw: Dict[str, Any]) -> Dict[str, Any]:
    return {
        "source": "lov",
        "source_id": raw.get("prefix") or raw.get("uri"),
        "uri": raw.get("uri"),
        "title": _pick_text(raw.get("title") or raw.get("titles")),
        "description": _pick_text(raw.get("description") or raw.get("descriptions")),
        "version": _pick_text(raw.get("version") or raw.get("versionInfo")),
        "version_iri": raw.get("versionIRI") or raw.get("version_iri"),
        "license": _pick_text(raw.get("license") or raw.get("licenses")),
        "homepage": _pick_text(raw.get("homepage")),
        "publisher": _pick_text(raw.get("publisher")),
        "creator": _pick_text(raw.get("creator")),
        "prefix": raw.get("prefix"),
        "namespace": raw.get("namespace") or raw.get("nsp") or raw.get("uri"),
        "raw_source": json.dumps(raw, ensure_ascii=True, sort_keys=True),
    }


def normalize_wikidata(raw: Dict[str, Any]) -> Dict[str, Any]:
    return {
        "source": "wikidata",
        "source_id": raw.get("qid"),
        "uri": raw.get("uri"),
        "title": raw.get("label"),
        "description": raw.get("description"),
        "version": None,
        "version_iri": None,
        "license": raw.get("license"),
        "homepage": raw.get("homepage"),
        "publisher": None,
        "creator": None,
        "prefix": None,
        "namespace": None,
        "raw_source": json.dumps(raw, ensure_ascii=True, sort_keys=True),
    }
