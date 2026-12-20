"""Mirror the SQLite archive to PostgreSQL, including historical records."""
import os
import sqlite3
import psycopg

def sync():
    with sqlite3.connect("database/news.sqlite3") as local, psycopg.connect(os.environ["DATABASE_URL"], connect_timeout=15) as remote:
        local.row_factory = sqlite3.Row
        with remote.cursor() as cur:
            for row in local.execute("SELECT * FROM sources"):
                cur.execute("INSERT INTO sources VALUES (%s,%s,%s,%s) ON CONFLICT(id) DO UPDATE SET name=excluded.name,homepage=excluded.homepage,policy_url=excluded.policy_url",tuple(row))
            for row in local.execute("SELECT * FROM articles"):
                cur.execute("""INSERT INTO articles VALUES (%s,%s,%s,%s,%s,%s,%s,%s)
                    ON CONFLICT(source_id,external_id) DO UPDATE SET url=excluded.url,title=excluded.title,published_ms=excluded.published_ms,payload=excluded.payload,last_seen=excluded.last_seen
                    WHERE articles.last_seen <= excluded.last_seen""",tuple(row))
            for row in local.execute("SELECT source_id,external_id,recorded_at,previous_payload FROM corrections"):
                cur.execute("""INSERT INTO corrections(source_id,external_id,recorded_at,previous_payload)
                    SELECT %s,%s,%s,%s WHERE NOT EXISTS (SELECT 1 FROM corrections WHERE source_id=%s AND external_id=%s AND recorded_at=%s AND previous_payload=%s)""",tuple(row)*2)
            for row in local.execute("SELECT source_id,completed_at,item_count FROM ingestion_runs"):
                cur.execute("""INSERT INTO ingestion_runs(source_id,completed_at,item_count)
                    SELECT %s,%s,%s WHERE NOT EXISTS (SELECT 1 FROM ingestion_runs WHERE source_id=%s AND completed_at=%s AND item_count=%s)""",tuple(row)*2)
            cur.execute("SELECT count(*) FROM articles")
            print("PostgreSQL archive records:",cur.fetchone()[0])

if __name__ == "__main__":
    sync()
