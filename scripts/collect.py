"""Collect approved USGS public factual data; preserve last good snapshot on failure."""
import json, pathlib, urllib.request, datetime, math
URL = "https://earthquake.usgs.gov/earthquakes/feed/v1.0/summary/4.5_day.geojson"
def normalize(payload):
    if not isinstance(payload.get("features"), list):
        raise ValueError("Invalid feed")
    out = {}
    for f in payload["features"]:
        p = f["properties"]
        if not isinstance(p["mag"], (int,float)) or not math.isfinite(p["mag"]) or p["mag"] < 4.5:
            continue
        if not isinstance(p["time"], (int,float)) or not isinstance(p["url"], str) or not p["url"].startswith("https://earthquake.usgs.gov/"):
            raise ValueError("Invalid event")
        out[f["id"]] = {"id": f["id"], "properties": {k:p[k] for k in ("mag","time","url","place")}}
    return sorted(out.values(), key=lambda f:f["properties"]["time"], reverse=True)
def main():
    with urllib.request.urlopen(URL, timeout=30) as response:
        raw = response.read(10000001)
    if len(raw)>10000000: raise ValueError("Feed too large")
    features = normalize(json.loads(raw))
    target = pathlib.Path("data/earthquakes.json")
    target.parent.mkdir(exist_ok=True)
    temp = target.with_suffix(".tmp")
    temp.write_text(json.dumps({"retrieved_at":datetime.datetime.now(datetime.timezone.utc).isoformat(),"features":features},ensure_ascii=False,allow_nan=False),encoding="utf-8")
    temp.replace(target)
if __name__ == "__main__":
    main()
