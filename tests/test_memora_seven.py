from datetime import date
from types import SimpleNamespace

from scripts import memora_seven as pilot


def test_separate_personas_and_time_cutoff(monkeypatch,tmp_path):
    assert len(set(pilot.PERSONAS))==7
    assert not set(pilot.PERSONAS)&{"academic_researcher","business_executive","content_writer"}
    day=date(2025,1,1)
    def event(txt,role="user",d=day):
        return SimpleNamespace(role=role,message=txt,observed_on=d,session_id=1,turn=1)
    monkeypatch.setattr(pilot,"replay",lambda _: [event("allowed"),event("assistant","assistant"),
                                                  event("future",d=date(2026,1,1))])
    monkeypatch.setattr(pilot,"selectors",lambda _: {})
    monkeypatch.setattr(pilot,"questions",lambda *_: [SimpleNamespace(as_of=day,identifier="id",text="query")])
    class Reader:
        def select(self,task,system,payload,count):
            assert payload["evidence"]==[{"id":0,"text":"allowed"}]
            assert set(payload)=={"question","as_of","mode","evidence"}
            return [0]
    result=pilot.predict(tmp_path,Reader())
    assert result["rows"][0]["v5"]=="allowed"
    assert result["rows"][0]["bm25_first"]=="allowed"
