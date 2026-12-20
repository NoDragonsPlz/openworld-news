PRAGMA foreign_keys=ON;
CREATE TABLE IF NOT EXISTS sources(id TEXT PRIMARY KEY, name TEXT NOT NULL, homepage TEXT NOT NULL, policy_url TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS articles(source_id TEXT NOT NULL REFERENCES sources(id), external_id TEXT NOT NULL, url TEXT NOT NULL, title TEXT NOT NULL, published_ms INTEGER NOT NULL, payload TEXT NOT NULL, first_seen TEXT NOT NULL, last_seen TEXT NOT NULL, PRIMARY KEY(source_id,external_id));
CREATE INDEX IF NOT EXISTS articles_published ON articles(published_ms DESC);
CREATE TABLE IF NOT EXISTS ingestion_runs(id INTEGER PRIMARY KEY, source_id TEXT NOT NULL REFERENCES sources(id), completed_at TEXT NOT NULL, item_count INTEGER NOT NULL);
CREATE TABLE IF NOT EXISTS stories(id INTEGER PRIMARY KEY, title TEXT NOT NULL, created_at TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS story_articles(story_id INTEGER REFERENCES stories(id), source_id TEXT NOT NULL, external_id TEXT NOT NULL, PRIMARY KEY(story_id,source_id,external_id), FOREIGN KEY(source_id,external_id) REFERENCES articles(source_id,external_id));
CREATE TABLE IF NOT EXISTS corrections(id INTEGER PRIMARY KEY, source_id TEXT NOT NULL, external_id TEXT NOT NULL, recorded_at TEXT NOT NULL, previous_payload TEXT NOT NULL, FOREIGN KEY(source_id,external_id) REFERENCES articles(source_id,external_id));
