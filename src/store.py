"""Decision store: SQLite at data/decisions.db.

Tables
- proposals:       every proposal the pipeline has ever produced (proposal_id PK, json, first_seen, last_seen)
- decisions:       a human's approve/reject per proposal, plus what happened when it was applied
- match_overrides: website slug -> account_id, saved when a human approves a CONFIRM_MATCH

How re-runs behave
- Each pipeline run UPSERTS proposals: new ids are inserted, known ids just get last_seen bumped.
- The review queue shows only proposals with NO row in decisions.
- A proposal_id is a hash of what the proposal would do (see proposals.proposal_id). So a rejected
  proposal comes back with the same id on every run and stays rejected forever. It only reappears
  in the queue if the underlying data changes, because then the proposal (and its id) is different.
"""
import json
import sqlite3
from datetime import datetime, timezone
from pathlib import Path

DB_PATH = Path("data/decisions.db")

SCHEMA = """
CREATE TABLE IF NOT EXISTS proposals (
    proposal_id TEXT PRIMARY KEY,
    json        TEXT NOT NULL,
    first_seen  TEXT NOT NULL,
    last_seen   TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS decisions (
    proposal_id TEXT PRIMARY KEY,
    decision    TEXT NOT NULL CHECK (decision IN ('approved', 'rejected')),
    decided_at  TEXT NOT NULL,
    reviewer    TEXT,
    applied_at  TEXT,
    result      TEXT,
    error       TEXT
);
CREATE TABLE IF NOT EXISTS match_overrides (
    website_slug TEXT PRIMARY KEY,
    account_id   TEXT NOT NULL,
    created_at   TEXT NOT NULL
);
"""


def now():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


class Store:
    def __init__(self, path=DB_PATH):
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        self.db = sqlite3.connect(str(path))
        self.db.executescript(SCHEMA)

    # -- proposals ---------------------------------------------------------
    def upsert_proposals(self, proposals):
        """Insert new proposals, bump last_seen on known ones. Returns the list of NEW proposal_ids."""
        known = {row[0] for row in self.db.execute("SELECT proposal_id FROM proposals")}
        stamp = now()
        new_ids = []
        for p in proposals:
            if p["proposal_id"] in known:
                self.db.execute("UPDATE proposals SET last_seen = ?, json = ? WHERE proposal_id = ?",
                                (stamp, json.dumps(p, sort_keys=True), p["proposal_id"]))
            else:
                self.db.execute("INSERT INTO proposals VALUES (?, ?, ?, ?)",
                                (p["proposal_id"], json.dumps(p, sort_keys=True), stamp, stamp))
                new_ids.append(p["proposal_id"])
        self.db.commit()
        return new_ids

    def get_proposal(self, proposal_id):
        row = self.db.execute("SELECT json FROM proposals WHERE proposal_id = ?", (proposal_id,)).fetchone()
        return json.loads(row[0]) if row else None

    def pending(self, proposal_ids=None):
        """Proposals with no decision (the review queue). Optionally limited to the given ids."""
        rows = self.db.execute(
            "SELECT p.json FROM proposals p LEFT JOIN decisions d USING (proposal_id) WHERE d.proposal_id IS NULL"
        ).fetchall()
        out = [json.loads(r[0]) for r in rows]
        if proposal_ids is not None:
            out = [p for p in out if p["proposal_id"] in set(proposal_ids)]
        return out

    def decided_ids(self):
        return {row[0] for row in self.db.execute("SELECT proposal_id FROM decisions")}

    # -- decisions ---------------------------------------------------------
    def decide(self, proposal_id, decision, reviewer=""):
        self.db.execute(
            "INSERT OR REPLACE INTO decisions (proposal_id, decision, decided_at, reviewer) VALUES (?, ?, ?, ?)",
            (proposal_id, decision, now(), reviewer),
        )
        self.db.commit()

    def record_result(self, proposal_id, result, error=None):
        self.db.execute(
            "UPDATE decisions SET applied_at = ?, result = ?, error = ? WHERE proposal_id = ?",
            (now(), json.dumps(result, sort_keys=True), error, proposal_id),
        )
        self.db.commit()

    def get_decision(self, proposal_id):
        row = self.db.execute(
            "SELECT decision, decided_at, reviewer, applied_at, result, error FROM decisions WHERE proposal_id = ?",
            (proposal_id,),
        ).fetchone()
        if not row:
            return None
        keys = ["decision", "decided_at", "reviewer", "applied_at", "result", "error"]
        return dict(zip(keys, row))

    # -- match overrides ---------------------------------------------------
    def save_override(self, website_slug, account_id):
        self.db.execute("INSERT OR REPLACE INTO match_overrides VALUES (?, ?, ?)", (website_slug, account_id, now()))
        self.db.commit()

    def get_overrides(self):
        """{website_slug: account_id}"""
        return dict(self.db.execute("SELECT website_slug, account_id FROM match_overrides ORDER BY website_slug"))
