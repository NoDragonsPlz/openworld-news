import json
import pathlib
import sqlite3
import tempfile
import unittest
from scripts.collect import normalize
from scripts.archive import archive

def event(i, mag=5, time=1700000000000):
    return {"id": i, "properties": {"mag": mag, "time": time, "url": "https://earthquake.usgs.gov/earthquakes/eventpage/"+i, "place": "Test location"}}

class ArchiveTests(unittest.TestCase):
    def test_normalize(self):
        rows = normalize({"features": [event("a"), event("a", 6), event("b", 3)]})
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["properties"]["mag"], 6)

    def test_reject_external_url(self):
        row = event("a")
        row["properties"]["url"] = "https://example.com/"
        with self.assertRaises(ValueError):
            normalize({"features": [row]})

    def test_history_and_corrections(self):
        with tempfile.TemporaryDirectory() as directory:
            root = pathlib.Path(directory)
            (root/"database").mkdir()
            (root/"data").mkdir()
            (root/"database/schema.sql").write_text(pathlib.Path("database/schema.sql").read_text())
            for date, rows in [("2026-12-01T00:00:00Z", [event("a"),event("b")]), ("2026-12-02T00:00:00Z", [event("a",6)])]:
                (root/"data/earthquakes.json").write_text(json.dumps({"retrieved_at":date,"features":rows}))
                archive(root)
            with sqlite3.connect(root/"database/news.sqlite3") as db:
                self.assertEqual(db.execute("SELECT count(*) FROM articles").fetchone()[0],2)
                self.assertEqual(db.execute("SELECT count(*) FROM corrections").fetchone()[0],1)
                self.assertEqual(db.execute("SELECT count(*) FROM ingestion_runs").fetchone()[0],2)
            self.assertEqual(len(json.loads((root/"data/archive.json").read_text())["features"]),2)

if __name__ == "__main__":
    unittest.main()
