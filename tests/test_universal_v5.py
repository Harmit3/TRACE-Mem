from datetime import date
import json

import pytest

from trace_mem.memory import Fact, Source
from trace_mem.providers import ProviderConfig, ProviderError
from trace_mem.reader_v5 import answer, subtotal, subqueries
from trace_mem.universal_v5 import NativeProvider, acquire, selected


def fake_provider(tmp_path, content, *, done="stop"):
    p = NativeProvider(ProviderConfig("ollama","fiction",4),tmp_path/"test.sqlite")
    requests = []
    def transport(url, headers, body, timeout):
        requests.append(body)
        return {"message":{"content":content},"done":True,"done_reason":done,"model":"fiction",
                "prompt_eval_count":16,"eval_count":8}
    p.transport=transport
    return p,requests


def test_native_schema_on_wire_and_cache_identity(tmp_path):
    p, requests = fake_provider(tmp_path,'{"selected":[]}')
    assert p.select("test","system","data",1)=={}
    assert p.select("test","system","data",1)=={}
    assert p.select("test","system","data",2)=={}
    assert len(requests)==2
    assert requests[0]["format"]["properties"]["selected"]["items"]["enum"]==[0]
    assert requests[1]["format"]["properties"]["selected"]["items"]["enum"]==[0,1]
    assert requests[0]["options"]["num_predict"]==256


def test_malformed_truncated_and_empty_are_distinct(tmp_path):
    for n,(response,stop,reason) in enumerate((("{","stop","malformed JSON"),
            ('{"selected":[]}',"length","incomplete"),('{"selected":[2]}',"stop","unknown"))):
        p,_=fake_provider(tmp_path/str(n),response,done=stop)
        with pytest.raises(ProviderError):
            p.select("t","s","p",1)
        assert reason in p.reason
    p,_=fake_provider(tmp_path/"empty",'{"selected":[]}')
    assert acquire("A message.","fictional/8","assistant",p)==([],[],[])


def test_offsets_and_attribution(tmp_path):
    p,_=fake_provider(tmp_path,'{"selected":[{"id":1,"kind":"expense"}]}')
    message="Hello. I paid $3."
    rows,fallback,errors=acquire(message,"f/2","assistant",p)
    span,kind=rows[0]
    assert not fallback and not errors and kind=="expense"
    assert span.text==message[span.start:span.end]=="I paid $3."
    assert span.speaker=="assistant" and span.source=="f/2"
    for indices in ([False],[0,0],[1],["0"]):
        with pytest.raises(ValueError):
            selected(json.dumps({"selected":indices}),1)


def test_unsupported_schema_distinguishable(monkeypatch):
    from io import BytesIO
    from urllib.error import HTTPError
    import trace_mem.providers as module
    class FakeOpener:
        def open(self, req, timeout):
            raise HTTPError(req.full_url, 400, "bad request", {}, BytesIO(b'{"error":"unsupported schema"}'))
    monkeypatch.setattr(module,"build_opener",lambda *args:FakeOpener())
    with pytest.raises(ProviderError,match="rejected the requested structured format"):
        module.http_transport("http://127.0.0.1:11434/api/chat",{},{"format":{}},2,diagnose_format=True)


def test_subtotal_distinct_events_and_interval():
    day=date(2025,1,1)
    fact=Fact("field","practice","excerpt","I paid $4; I paid $5; I did not pay $10.",Source(day,"turn"),day)
    result=subtotal("How much was spent altogether?",[fact,fact])
    assert "$9.00" in result.text and "subtotal" in result.text
    assert subtotal("How much was spent last week?",[fact]).text is None
    with pytest.raises(ValueError,match="Ineligible"):
        answer(None,"Where?",[fact],date(2024,1,1),"short")
    assert len(subqueries("Which projects were delayed and which inspections passed?"))==3
