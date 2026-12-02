"""Opt-in current-user Windows DPAPI storage for small fictional practice profiles."""
import argparse
from contextlib import closing,contextmanager
import json
import os
from pathlib import Path
import secrets
import sqlite3
from tempfile import TemporaryDirectory,NamedTemporaryFile

from trace_mem.shared_bridge import CLIENTS,SharedPractice
from trace_mem.workspace_dpapi import transform

NAME="practice.dpapi"
MAX_BYTES=32*1024*1024

def validate(db):
    if db.execute("PRAGMA application_id").fetchone()[0]!=1414352973 or db.execute("PRAGMA user_version").fetchone()[0]!=1:
        raise ValueError("Unknown practice database")
    if db.execute("PRAGMA integrity_check").fetchone()[0]!="ok":
        raise ValueError("Invalid database")

def read_blob(path):
    if not 0<path.stat().st_size<=MAX_BYTES:raise ValueError("Unsupported protected database size")
    return transform(path.read_bytes(),decrypt=True)

def save(path,raw):
    data=transform(raw)
    if len(data)>MAX_BYTES:raise ValueError("Protected profile exceeds the practice size limit")
    with NamedTemporaryFile(dir=path.parent,delete=False) as f:
        tmp=Path(f.name)
        try:
            f.write(data);f.flush();os.fsync(f.fileno())
        except BaseException:
            f.close();tmp.unlink(missing_ok=True);raise
    try:os.replace(tmp,path)
    finally:tmp.unlink(missing_ok=True)


class ProtectedPractice(SharedPractice):
    def __init__(self,root):
        self.file=Path(root)/NAME

    @contextmanager
    def transaction(self):
        import msvcrt
        with (self.file.parent/"write.lock").open("r+b") as lock:
            msvcrt.locking(lock.fileno(),msvcrt.LK_LOCK,1)
            try:
                with closing(sqlite3.connect(":memory:")) as db:
                    db.deserialize(read_blob(self.file))
                    db.row_factory=sqlite3.Row
                    db.execute("PRAGMA temp_store=MEMORY")
                    db.execute("PRAGMA secure_delete=ON")
                    version=db.execute("PRAGMA schema_version").fetchone()[0]
                    with db:
                        db.execute("BEGIN IMMEDIATE")
                        yield db
                    if db.total_changes or db.execute("PRAGMA schema_version").fetchone()[0]!=version:
                        save(self.file,db.serialize())
            finally:
                lock.seek(0);msvcrt.locking(lock.fileno(),msvcrt.LK_UNLCK,1)


def migrate(source,dest,recover=False):
    source,dest=Path(source),Path(dest)
    if dest.exists() or not dest.parent.is_dir():raise ValueError("Choose a new profile folder under an existing parent")
    with TemporaryDirectory(dir=dest.parent) as tmp,closing(sqlite3.connect(":memory:")) as db:
        staged=Path(tmp)/"profile"
        staged.mkdir()
        if recover:
            db.deserialize(read_blob(source))
        else:
            if not (source/"extension-practice-v1").is_file():raise ValueError("Expected a fictional practice profile")
            uri=(source/"practice.sqlite3").resolve().as_uri()+"?mode=ro"
            with closing(sqlite3.connect(uri,uri=True)) as original:original.backup(db)
        validate(db)
        # A restored or migrated copy starts with new identities and requires new external grants.
        with db:
            db.execute("DELETE FROM shares")
            db.execute("DELETE FROM grants WHERE agent!='practice-ui'")
            db.execute("DROP TABLE IF EXISTS site_grants")
            db.execute("DELETE FROM proposals")
        save(staged/NAME,db.serialize())
        with closing(sqlite3.connect(":memory:")) as check:
            check.deserialize(read_blob(staged/NAME));validate(check)
        (staged/"write.lock").write_bytes(b"0")
        (staged/"extension-practice-v1").touch()
        for c in CLIENTS:
            (staged/(c+".json")).write_text(json.dumps(dict(client=c,token=secrets.token_urlsafe(32))))
        staged.rename(dest)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("operation",choices=["seal","recover"])
    p.add_argument("source",type=Path);p.add_argument("destination",type=Path)
    a=p.parse_args()
    migrate(a.source,a.destination,a.operation=="recover")
