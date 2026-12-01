"""SQLite storage. One file, stdlib only. Everything downstream reads from here."""
import sqlite3

SCHEMA = """
CREATE TABLE IF NOT EXISTS stores(store_id TEXT PRIMARY KEY, name TEXT, city TEXT, lat REAL, lng REAL);
CREATE TABLE IF NOT EXISTS keywords(keyword TEXT PRIMARY KEY, monthly_searches INTEGER);
-- One row per (store, keyword, day) search. status: pending | complete | partial | failed
CREATE TABLE IF NOT EXISTS searches(
  store_id TEXT, keyword TEXT, day TEXT,
  status TEXT NOT NULL DEFAULT 'pending',
  total INTEGER, pages_ok INTEGER NOT NULL DEFAULT 0, attempts INTEGER NOT NULL DEFAULT 0,
  last_error TEXT, updated_at TEXT,
  PRIMARY KEY(store_id, keyword, day));
-- One row per fetched page, committed together with its results (so a kill never leaves half a page).
CREATE TABLE IF NOT EXISTS pages(
  store_id TEXT, keyword TEXT, day TEXT, page INTEGER,
  total INTEGER, has_next INTEGER, n_results INTEGER, fetched_at TEXT, raw TEXT,
  PRIMARY KEY(store_id, keyword, day, page));
CREATE TABLE IF NOT EXISTS results(
  store_id TEXT, keyword TEXT, day TEXT, position INTEGER, page INTEGER,
  product_id TEXT, title TEXT, brand TEXT, price REAL, mrp REAL, in_stock INTEGER, sponsored INTEGER,
  PRIMARY KEY(store_id, keyword, day, position));
CREATE TABLE IF NOT EXISTS crawl_events(ts TEXT, store_id TEXT, keyword TEXT, day TEXT, page INTEGER, kind TEXT, detail TEXT);
"""


def connect(path):
    con = sqlite3.connect(path, timeout=30)
    con.row_factory = sqlite3.Row
    con.execute("PRAGMA journal_mode=WAL")
    con.executescript(SCHEMA)
    return con
