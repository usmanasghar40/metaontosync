from typing import Any, Dict, List

import requests

from app.config import settings


LOV_URL = "https://lov.linkeddata.es/dataset/lov/api/v2/vocabulary/list"


def _extract_vocabularies(payload: Any) -> List[Dict[str, Any]]:
    if isinstance(payload, list):
        return payload
    if "vocabularies" in payload and isinstance(payload["vocabularies"], list):
        return payload["vocabularies"]
    embedded = payload.get("_embedded")
    if isinstance(embedded, dict):
        vocabularies = embedded.get("vocabularies")
        if isinstance(vocabularies, list):
            return vocabularies
    results = payload.get("results")
    if isinstance(results, list):
        return results
    return []


def fetch_lov() -> List[Dict[str, Any]]:
    response = requests.get(
        LOV_URL,
        headers={"User-Agent": settings.user_agent},
        params={"page": 1, "size": 2000},
        timeout=30,
    )
    response.raise_for_status()
    payload = response.json()
    vocabularies = _extract_vocabularies(payload)
    return [entry for entry in vocabularies if isinstance(entry, dict)]
