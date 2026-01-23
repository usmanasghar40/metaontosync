from typing import Any, Dict, List

import requests

from app.config import settings


SPARQL_ENDPOINT = "https://query.wikidata.org/sparql"


QUERY = """
SELECT ?item ?itemLabel ?itemDescription ?officialWebsite ?license WHERE {
  ?item wdt:P31 wd:Q324254 .
  OPTIONAL { ?item wdt:P856 ?officialWebsite . }
  OPTIONAL { ?item wdt:P275 ?license . }
  SERVICE wikibase:label { bd:serviceParam wikibase:language "en". }
}
LIMIT 200
"""


def fetch_wikidata() -> List[Dict[str, Any]]:
    response = requests.get(
        SPARQL_ENDPOINT,
        headers={"User-Agent": settings.user_agent, "Accept": "application/sparql-results+json"},
        params={"query": QUERY, "format": "json"},
        timeout=30,
    )
    response.raise_for_status()
    payload = response.json()
    bindings = payload.get("results", {}).get("bindings", [])
    results: List[Dict[str, Any]] = []
    for row in bindings:
        uri = row.get("item", {}).get("value")
        qid = uri.rsplit("/", 1)[-1] if uri else None
        results.append(
            {
                "qid": qid,
                "uri": uri,
                "label": row.get("itemLabel", {}).get("value"),
                "description": row.get("itemDescription", {}).get("value"),
                "homepage": row.get("officialWebsite", {}).get("value"),
                "license": row.get("license", {}).get("value"),
            }
        )
    return results
