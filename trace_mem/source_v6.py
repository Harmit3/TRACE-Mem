"""Local checkpointed occurrence store. Caller supplies the authorized projection."""
from contextlib import closing, contextmanager
from datetime import date
import hashlib
import json
import re
from pathlib import Path
import sqlite3

from trace_mem.memory import Fact,Source


def occurrence_fields(fact, speaker, offset=0):
    """Serialize a reviewed verbatim occurrence for a transaction in either store."""
    if type(offset) is not int or offset < 0:
        raise ValueError("Invalid source offset")
    return dict(id=fact.fact_id, source=fact.source.reference, agent=speaker, value=fact.value,
                observed=str(fact.source.observed_on), start=str(fact.valid_from),
                end=str(fact.valid_to) if fact.valid_to else None, offset=offset)


class Occurrences:
    def __init__(self,path):
        self.path=Path(path)
        self.path.parent.mkdir(parents=True,exist_ok=True)
        with self.tx() as db:
            version=db.execute("PRAGMA user_version").fetchone()[0]
            if version==0 and not db.execute("SELECT 1 FROM sqlite_master LIMIT 1").fetchone():
                db.execute("PRAGMA application_id=1414354486")
                db.execute("PRAGMA user_version=1")
            elif version!=1 or db.execute("PRAGMA application_id").fetchone()[0]!=1414354486:
                raise ValueError("Unrecognized occurrence database")
            db.execute("CREATE TABLE IF NOT EXISTS run(id INTEGER PRIMARY KEY CHECK(id=1), manifest TEXT, pos INTEGER, total INTEGER)")
            db.execute("CREATE TABLE IF NOT EXISTS occurrence(id TEXT PRIMARY KEY,source TEXT,speaker TEXT,body TEXT,"
                       "observed TEXT,start TEXT,end TEXT,offset INTEGER)")
            db.execute("CREATE TABLE IF NOT EXISTS denied(source TEXT PRIMARY KEY)")

    @contextmanager
    def tx(self):
        with closing(sqlite3.connect(self.path)) as db,db:
            db.execute("PRAGMA secure_delete=ON")
            db.execute("BEGIN IMMEDIATE")
            yield db

    def ingest(self,records,*,grant_ids,scope,batch=64,limit=None):
        """Resume only the identical approved input. Unapproved payloads are never written."""
        if batch<1 or limit is not None and limit<0:
            raise ValueError("Invalid batch limit")
        allow=frozenset(grant_ids)
        stream=hashlib.sha256(scope.encode())
        for fact,speaker,offset in records:
            if not isinstance(offset,int) or offset<0:
                raise ValueError("Invalid original span offset")
            entry=[fact.fact_id, fact.source.reference]
            if fact.fact_id in allow:
                entry.extend([fact.value,speaker,offset,str(fact.source.observed_on),str(fact.valid_from),str(fact.valid_to)])
            stream.update(json.dumps(entry,ensure_ascii=True).encode()+b"\n")
        manifest=stream.hexdigest()
        batches=0
        while True:
            with self.tx() as db:
                db.execute("INSERT OR IGNORE INTO run VALUES(1,?,0,?)",(manifest,len(records)))
                old,pos,total=db.execute("SELECT manifest,pos,total FROM run").fetchone()
                if old!=manifest or total!=len(records):
                    raise ValueError("Inputs or authorization changed; open a separate projection")
                if pos==total or limit is not None and batches>=limit:
                    return pos
                stop=min(total,pos+batch)
                for fact,speaker,offset in records[pos:stop]:
                    if fact.fact_id in allow:
                        db.execute("INSERT INTO occurrence SELECT :id,:source,:agent,:value,:observed,:start,:end,:offset "
                                   "WHERE NOT EXISTS(SELECT 1 FROM denied WHERE source=:source)",
                                   occurrence_fields(fact,speaker,offset))
                db.execute("UPDATE run SET pos=? WHERE id=1",(stop,))
            batches+=1

    def forget(self,source):
        with self.tx() as db:
            db.execute("INSERT OR IGNORE INTO denied VALUES(?)",(source,))
            db.execute("DELETE FROM occurrence WHERE source=?",(source,))

    def visible(self,day):
        with self.tx() as db:
            checkpoint=db.execute("SELECT pos,total FROM run").fetchone()
            if checkpoint is None or checkpoint[0]!=checkpoint[1]:
                return []
            rows=db.execute("SELECT id,speaker,body,source,observed,start,end FROM occurrence WHERE "
                            "observed<=? AND start<=? AND (end IS NULL OR end>?) ORDER BY observed,rowid",(str(day),)*3)
            return [Fact(i,"conversation",role,text,Source(date.fromisoformat(observed),ref),date.fromisoformat(start),
                         date.fromisoformat(end) if end else None) for i,role,text,ref,observed,start,end in rows]

    def enrichment(self,day):
        """Optional open predicates for literal key/value clauses; recompute on an authorized view."""
        pairs=[]
        for fact in self.visible(day):
            for match in re.finditer(r"(?:^|[;\n])\s*([\w][\w -]{0,39}):\s*([^;\n]{1,180})",fact.value):
                pairs.append({"occurrence":fact.fact_id,"predicate":match[1],"value":match[2],
                              "relative_start":match.start(2),"relative_end":match.end(2)})
        return pairs
