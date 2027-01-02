"""Fail-closed source registry for automated collection."""
from urllib.parse import urlsplit

SOURCES = {
    "usgs": {
        "enabled": True,
        "kind": "government_agency",
        "policy": "https://www.usgs.gov/information-policies-and-instructions/copyrights-and-credits",
        "feed": "https://earthquake.usgs.gov/earthquakes/feed/v1.0/summary/4.5_day.geojson",
        "host": "earthquake.usgs.gov",
    },
}

def approved_feed(source_id):
    source = SOURCES.get(source_id)
    if not source or source["enabled"] is not True:
        raise ValueError("Source not approved")
    return source["feed"]

def approved_article(source_id, url):
    source = SOURCES.get(source_id)
    if not source or source["enabled"] is not True or not isinstance(url, str):
        return False
    try:
        parsed = urlsplit(url)
        return (parsed.scheme == "https" and parsed.netloc == source["host"]
                and not any(c.isspace() or ord(c) < 32 for c in url)
                and bool(parsed.path))
    except ValueError:
        return False
