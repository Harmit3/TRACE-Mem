from datetime import date
import json
import sqlite3
from pathlib import Path
import pytest

from trace_mem.memory import Fact, Source
from trace_mem.source_v6 import Occurrences
from trace_mem.reader_v6 import synthesize

DAY=date(2025,1,3)


def fact(key,text,ref=None):
    return Fact(key,"fictional","excerpt",text,Source(DAY,ref or key),DAY)


def test_resume_projection_forget_and_restrictions(tmp_path):
    file=tmp_path/"sources.sqlite3"
    records=[(fact("one","crimson","message"),"A",9),(fact("secret","private word"),"B",0),
             (fact("two","second occurrence","message"),"A",19)]
    params=dict(grant_ids={"one","two"},scope="reviewed",batch=1)
    store=Occurrences(file)
    assert store.ingest(records,**params,limit=1)==1
    assert store.visible(DAY)==[]
    assert Occurrences(file).ingest(records,**params)==3
    assert [f.fact_id for f in store.visible(DAY)]==["one","two"]
    with sqlite3.connect(file) as db:
        assert db.execute("SELECT speaker,offset FROM occurrence ORDER BY rowid").fetchall()==[("A",9),("A",19)]
    assert b"private word" not in file.read_bytes()
    store.forget("message")
    assert Occurrences(file).ingest(records,**params)==3
    assert not store.visible(DAY)
    with pytest.raises(ValueError):
        store.ingest(records,grant_ids={"secret"},scope="reviewed")


class Fake:
    schema=None
    def __init__(self,parts):
        self.parts=parts
    def generate(self,task,system,payload,validate):
        raw=json.dumps({"parts":self.parts})
        validate(raw)
        return raw


def test_short_spans_citations_and_context():
    f=fact("s","I might move to Arden. The label is jade.")
    assert synthesize(Fake([{"id":0,"span":"jade"}]),"which label?",[f],DAY).text=="jade"
    tentative=synthesize(Fake([{"id":0,"span":"Arden"}]),"Where might I go?",[f],DAY)
    assert "might" in tentative.text and tentative.citations==("s",)
    for row in ({"id":0,"span":"invented"},{"id":1,"span":"jade"},{"id":0,"span":"ade"}):
        with pytest.raises(ValueError):
            synthesize(Fake([row]),"which?",[f],DAY)
    with pytest.raises(ValueError):
        synthesize(Fake([]),"which?",[f],date(2024,1,1))
    assert synthesize(Fake([]),"which?",[],DAY).text is None


def test_deferred_predicates_follow_forgetting(tmp_path):
    store=Occurrences(tmp_path/"open.sqlite")
    record=fact("p","Palette: jade; Seat: seven")
    store.ingest([(record,"owner",0)],grant_ids={"p"},scope="local")
    pairs=store.enrichment(DAY)
    assert [(p["predicate"],p["value"]) for p in pairs]==[("Palette","jade"),("Seat","seven")]
    assert all(record.value[p["relative_start"]:p["relative_end"]]==p["value"] for p in pairs)
    store.forget("p")
    assert store.enrichment(DAY)==[]


def test_practice_rejects_existing_profiles_and_unapproved_sources(tmp_path):
    from trace_mem.practice_v6 import open_practice,action
    with pytest.raises(ValueError):
        open_practice(tmp_path)
    store=open_practice(tmp_path/"fiction")
    with pytest.raises(ValueError):
        action(store,{"label":"fiction","op":"propose"},[])
    assert action(store,{"op":"pending"},[])=={"pending":[]}


def test_review_correction_forgetting_and_stale_review_after_restart(tmp_path):
    from datetime import timedelta
    from trace_mem.practice_v6 import open_practice, action
    path=tmp_path/"fiction"
    def call(op, **fields):
        return action(open_practice(path),{"op":op,"label":"material","authorized":True,**fields},[])
    yesterday=str(date.today()-timedelta(days=1))
    ticket=call("propose",date=yesterday,text="amber")["proposal_id"]
    assert not call("history")["evidence"]
    call("approve",ticket=ticket)
    change=call("correct",date=str(date.today()),text="violet")["proposal_id"]
    stale=call("correct",date=str(date.today()),text="draft")["proposal_id"]
    call("approve",ticket=change)
    assert {x["value"] for x in call("history")["evidence"]}=={"amber","violet"}
    with pytest.raises(ValueError):
        call("approve",ticket=stale)
    delete=call("forget")["proposal_id"]
    call("approve",ticket=delete)
    assert not call("history")["evidence"] and not call("pending")["pending"]
