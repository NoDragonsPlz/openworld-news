"""Persist the latest validated snapshot in a historical SQLite archive."""
import datetime, json, pathlib, sqlite3
def archive(root=pathlib.Path(".")):
    snapshot=json.loads((root/"data/earthquakes.json").read_text())
    now=snapshot["retrieved_at"]
    with sqlite3.connect(root/"database/news.sqlite3") as db:
        db.executescript((root/"database/schema.sql").read_text())
        db.execute("INSERT OR IGNORE INTO sources VALUES (?,?,?,?)",("usgs","USGS","https://www.usgs.gov/","https://www.usgs.gov/information-policies-and-instructions/copyrights-and-credits"))
        for f in snapshot["features"]:
            p=f["properties"]
            payload=json.dumps(p,sort_keys=True,ensure_ascii=False)
            old=db.execute("SELECT payload FROM articles WHERE source_id=? AND external_id=?",("usgs",f["id"])).fetchone()
            if old and old[0]!=payload:
                db.execute("INSERT INTO corrections(source_id,external_id,recorded_at,previous_payload) VALUES (?,?,?,?)",("usgs",f["id"],now,old[0]))
            db.execute("""INSERT INTO articles VALUES (?,?,?,?,?,?,?,?)
                ON CONFLICT(source_id,external_id) DO UPDATE SET url=excluded.url,title=excluded.title,published_ms=excluded.published_ms,payload=excluded.payload,last_seen=excluded.last_seen""",
                ("usgs",f["id"],p["url"],"Magnitude "+str(p["mag"])+" earthquake",p["time"],payload,now,now))
        db.execute("INSERT INTO ingestion_runs(source_id,completed_at,item_count) VALUES (?,?,?)",("usgs",now,len(snapshot["features"])))
        assert db.execute("PRAGMA integrity_check").fetchone()[0]=="ok"
        rows=db.execute("SELECT external_id,payload FROM articles ORDER BY published_ms DESC LIMIT 500").fetchall()
    target=root/"data/archive.json"
    temp=target.with_suffix(".tmp")
    temp.write_text(json.dumps({"retrieved_at":now,"features":[{"id":i,"properties":json.loads(p)} for i,p in rows]},ensure_ascii=False),encoding="utf-8")
    temp.replace(target)
if __name__=="__main__":
    archive()
