from typing import Any, Dict, List

import requests

from app.config import settings


OBO_URL = "http://purl.obolibrary.org/meta/ontologies.jsonld"


def fetch_obo() -> List[Dict[str, Any]]:
    response = requests.get(OBO_URL, headers={"User-Agent": settings.user_agent}, timeout=30)
    response.raise_for_status()
    payload = response.json()
    ontologies = payload.get("ontologies", [])
    return [entry for entry in ontologies if isinstance(entry, dict)]
