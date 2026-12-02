import os
import pytest
from trace_mem.shared_bridge import open_shared
from trace_mem.practice_v6 import action,ACTOR
from trace_mem.site_assist import assist,grant
from scripts.site_pilot import seed,SCOPE

def test_scoped_selection_and_forgetting(tmp_path):
    s=open_shared(tmp_path/"fiction");seed(s)
    p=SCOPE|dict(op="candidates",question="Which venue?")
    r=assist(s,p)["evidence"]
    assert len(r)==1
    for field,value in [("site","chatgpt.com"),("project","other")]:
        assert assist(s,p|{field:value})["evidence"]==[]
    assert assist(s,p|dict(op="compose",ids=[]))["draft"]==p["question"]
    chosen=p|dict(op="compose",ids=[r[0]["id"]])
    assert "Lumen Hall" in assist(s,chosen)["draft"]
    grant(s,p|dict(label="venue",ids=[]))
    with pytest.raises(ValueError):assist(s,chosen)
    grant(s,p|dict(label="venue",ids=chosen["ids"]))
    t=action(s,dict(op="forget",label="venue",authorized=True),[])["proposal_id"]
    s.decide(t,True)
    assert assist(s,p)["evidence"]==[]
    with pytest.raises(ValueError):assist(s,chosen)

@pytest.mark.skipif(os.name!="nt",reason="Windows current-user DPAPI")
def test_seal_recovery_and_rollback(tmp_path):
    from trace_mem.sealed_practice import migrate,NAME
    root=tmp_path/"original";s=open_shared(root);seed(s)
    locked=tmp_path/"protected";migrate(root,locked)
    protected=open_shared(locked)
    assert not (locked/"practice.sqlite3").exists()
    assert b"Lumen Hall" not in (locked/NAME).read_bytes()
    assert protected.read(ACTOR,"history","venue")["evidence"][0]["value"].endswith("Lumen Hall.")
    assert assist(protected,SCOPE|dict(op="candidates",question="venue"))["evidence"]==[]
    with pytest.raises(RuntimeError):
        with protected.transaction() as db:
            db.execute("DELETE FROM facts")
            raise RuntimeError()
    recover=tmp_path/"restored";migrate(locked/NAME,recover,True)
    assert open_shared(recover).read(ACTOR,"history","venue")==protected.read(ACTOR,"history","venue")
    t=action(protected,dict(op="forget",label="venue",authorized=True),[])["proposal_id"]
    protected.decide(t,True)
    assert not open_shared(locked).read(ACTOR,"history","venue")["evidence"]
    damaged=bytearray((locked/NAME).read_bytes());damaged[-4]^=17
    bad=tmp_path/"bad";bad.write_bytes(damaged)
    with pytest.raises((OSError,ValueError)):migrate(bad,tmp_path/"invalid",True)
    assert not (tmp_path/"invalid").exists()
