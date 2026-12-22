import json
import sqlite3
import os
from datetime import datetime, timezone

def connection():
    db = sqlite3.connect(os.getenv("EVIDENCE_DB", "evidence/runs.sqlite"))
    db.execute("CREATE TABLE IF NOT EXISTS runs (id TEXT PRIMARY KEY, created TEXT, payload TEXT)")
    return db

def save(run):
    run["created_at"] = datetime.now(timezone.utc).isoformat()
    with connection() as db:
        db.execute("INSERT INTO runs VALUES (?, ?, ?)", (run["run_id"], run["created_at"], json.dumps(run)))
    return run

def list_runs():
    with connection() as db:
        return [json.loads(row[0]) for row in db.execute("SELECT payload FROM runs ORDER BY created DESC LIMIT 50")]

def get_run(id):
    with connection() as db:
        row = db.execute("SELECT payload FROM runs WHERE id=?", (id,)).fetchone()
        return json.loads(row[0]) if row else None
