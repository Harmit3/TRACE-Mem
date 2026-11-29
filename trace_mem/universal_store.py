"""Experimental single-profile excerpt store, operated by trusted review code only."""
from contextlib import closing, contextmanager
from datetime import date
from pathlib import Path
import sqlite3

from trace_mem.universal_v4 import extract


class ReviewedExcerpts:
    """Store only reviewed spans. No raw chat import or external-agent admin API."""

    def __init__(self, directory):
        root = Path(directory)
        root.mkdir(parents=True, exist_ok=True)
        self.path = root / "reviewed-excerpts-v4.sqlite3"
        with self.transaction() as db:
            version = db.execute("PRAGMA user_version").fetchone()[0]
            if version == 0:
                if db.execute("SELECT 1 FROM sqlite_master LIMIT 1").fetchone():
                    raise ValueError("Unexpected database")
                db.execute("CREATE TABLE excerpt(id TEXT PRIMARY KEY,speaker TEXT,body TEXT,offset INTEGER,"
                           "observed TEXT,start TEXT,end TEXT,blocked INTEGER NOT NULL DEFAULT 0)")
                db.execute("CREATE TABLE claim(parent TEXT REFERENCES excerpt(id),lo INTEGER,hi INTEGER,kind TEXT)")
                db.execute("CREATE TABLE access(parent TEXT REFERENCES excerpt(id),actor TEXT,history INTEGER,"
                           "PRIMARY KEY(parent,actor))")
                db.execute("CREATE TABLE restrictions(ticket TEXT PRIMARY KEY)")
                db.execute("PRAGMA application_id=1414354484")
                db.execute("PRAGMA user_version=1")
            elif version != 1 or db.execute("PRAGMA application_id").fetchone()[0] != 1414354484:
                raise ValueError("Unsupported database")

    @contextmanager
    def transaction(self):
        with closing(sqlite3.connect(self.path)) as db, db:
            db.execute("PRAGMA foreign_keys=ON")
            db.execute("PRAGMA secure_delete=ON")
            db.execute("BEGIN IMMEDIATE")
            yield db

    def approve(self, reference, speaker, message, lo, hi, observed, effective, *, replaces=None):
        if not reference or not speaker or not 0 <= lo < hi <= len(message) or hi-lo > 8000:
            raise ValueError("Invalid reviewed excerpt")
        start, seen = date.fromisoformat(effective), date.fromisoformat(observed)
        if seen > date.today() or start > seen:
            raise ValueError("Future observations or effective dates are unsupported")
        text = message[lo:hi]
        claims, _ = extract(text, reference, speaker)
        with self.transaction() as db:
            if replaces:
                changed = db.execute("UPDATE excerpt SET end=? WHERE id=? AND start<? AND end IS NULL "
                                     "AND observed<=? AND blocked=0", (effective,replaces,effective,observed))
                if changed.rowcount != 1:
                    raise ValueError("Stale or invalid correction")
            db.execute("INSERT INTO excerpt VALUES(?,?,?,?,?,?,NULL,0)",
                       (reference,speaker,text,lo,observed,effective))
            db.executemany("INSERT INTO claim VALUES(?,?,?,?)",
                           [(reference,s.start,s.end,kind) for s,kind in claims])

    def grant(self, reference, actor, *, history=False):
        with self.transaction() as db:
            if not db.execute("SELECT 1 FROM excerpt WHERE id=? AND blocked=0", (reference,)).fetchone():
                raise ValueError("Excerpt unavailable")
            db.execute("INSERT OR REPLACE INTO access VALUES(?,?,?)", (reference,actor,int(history)))

    def revoke(self, reference, actor):
        with self.transaction() as db:
            db.execute("DELETE FROM access WHERE parent=? AND actor=?", (reference,actor))

    def quarantine(self, ticket):
        with self.transaction() as db:
            db.execute("INSERT OR IGNORE INTO restrictions VALUES(?)", (ticket,))

    def resolve(self, ticket):
        """Trusted reviewer clears a restriction after applying its decisions."""
        with self.transaction() as db:
            db.execute("DELETE FROM restrictions WHERE ticket=?", (ticket,))

    def forget(self, reference):
        with self.transaction() as db:
            db.execute("DELETE FROM claim WHERE parent=?", (reference,))
            db.execute("DELETE FROM access WHERE parent=?", (reference,))
            db.execute("UPDATE excerpt SET blocked=1,body=NULL,speaker=NULL,offset=NULL WHERE id=?", (reference,))

    def visible(self, actor, as_of=None, *, structured=False):
        today = date.today()
        cutoff = date.fromisoformat(as_of) if as_of else today
        if cutoff > today:
            raise ValueError("Future lookup unsupported")
        with self.transaction() as db:
            db.row_factory = sqlite3.Row
            fields = ("c.kind,substr(e.body,c.lo+1,c.hi-c.lo) AS text,e.offset+c.lo AS lo,e.offset+c.hi AS hi"
                      if structured else "'excerpt' AS kind,e.body AS text,e.offset AS lo,e.offset+length(e.body) AS hi")
            join = " JOIN claim c ON e.id=c.parent" if structured else ""
            return [dict(r) for r in db.execute("SELECT e.id,e.speaker,e.observed,e.start,e.end," + fields
                + " FROM excerpt e JOIN access a ON a.parent=e.id" + join
                + " WHERE NOT EXISTS(SELECT 1 FROM restrictions) AND a.actor=? AND e.blocked=0 AND (a.history=1 OR ?=0) AND e.observed<=? AND "
                "e.start<=? AND (e.end IS NULL OR ?<e.end) ORDER BY e.start,e.id,lo",
                (actor,int(cutoff<today),cutoff.isoformat(),cutoff.isoformat(),cutoff.isoformat()))]
