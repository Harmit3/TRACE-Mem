"""Blind text-only diagnostic on previously scoped LongMemEval and one LoCoMo conversation."""
from datetime import date, datetime
from hashlib import sha1
import json
from pathlib import Path
import time
from types import SimpleNamespace

from scripts.components_universal_v5 import OUT
from scripts.compare_local_verifiers import QWEN, SETTINGS
from collections import Counter
from scripts.longmemeval_blind import bm25, semantic, transcript, audit_prefix, prepared_claims, managed_fields, ENTITY
from scripts.longmemeval_inputs import events
from scripts.run_memora import sha, write
from trace_mem.features_v3 import CachedMiniLM
from trace_mem.memory import Fact,Source,TemporalMemory
from trace_mem.memora_benchmark import _advance
from trace_mem.reader_v5 import answer,rank_parents
from trace_mem.retrieval_diagnostic import trim
from trace_mem.universal_v5 import NativeProvider
from trace_mem.providers import ProviderConfig,ProviderError
from trace_mem.universal_v4 import clauses,classify

ROOT=OUT/"external"
ARCH=Path("results/step32")
MODES=("standard","bm25","semantic","hybrid","trace")
INDICES=(0,7,14,21)


def hybrid(q,facts,embed):
    scores=Counter()
    for order in (bm25(q,facts),semantic(q,facts,embed)):
        for rank,fact in enumerate(order,1):
            scores[fact]+=1/(60+rank)
    return sorted(facts,key=lambda f:(-scores[f],f.fact_id))


def load(path):
    return json.loads(path.read_bytes())


def chronological(turns):
    """Project only date, speaker, stable source ID and utterance into dated research evidence."""
    facts=[]
    for day,speaker,reference,text in turns:
        if text.strip():
            facts.append(Fact(reference,"conversation",speaker,f"{speaker}: {text}",Source(day,reference),day))
    return sorted(facts,key=lambda f:f.valid_from)


def locomo():
    raw=(OUT/"locomo/data.json").read_bytes()
    if sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()!="d95b872480b413d935821fdc3c84f8a8f5f29e73":
        raise ValueError("Unexpected LoCoMo dataset revision")
    sample=min(json.loads(raw),key=lambda x:x["sample_id"])
    conv=sample["conversation"]
    turns=[]
    for n in sorted(int(k[8:]) for k in conv if k.startswith("session_") and k[8:].isdigit()):
        day=datetime.strptime(conv[f"session_{n}_date_time"].lower(),"%I:%M %p on %d %B, %Y").date()
        for row in conv[f"session_{n}"]:
            if row.get("text"):
                turns.append((day,row["speaker"],row["dia_id"],row["text"]))
    pool=chronological(turns)
    return [(i,sample["qa"][i]["question"],pool[-1].valid_from,pool) for i in INDICES]


def main():
    import torch
    torch.set_num_threads(4)
    ROOT.mkdir(exist_ok=False)
    enc=CachedMiniLM()
    cache={}
    def embed(items):
        missing=list(dict.fromkeys(t for t in items if t not in cache))
        for i in range(0,len(missing),32):
            batch=missing[i:i+32]
            cache.update(zip(batch,enc(batch),strict=True))
        return [cache[t] for t in items]
    if sha(ARCH/"inputs.json")!=load(ARCH/"blind-freeze.json")["inputs"]:
        raise ValueError("Archived blind inputs changed")
    cases=load(ARCH/"inputs.json")
    long=[(r["case"],r["question"],date.fromisoformat(r["day"]),transcript(events(r))) for r in cases]
    for name,dataset in (("locomo",locomo()),("longmemeval",long)):
        out=ROOT/name
        out.mkdir()
        provider=NativeProvider(ProviderConfig("ollama",QWEN,80,**(SETTINGS|{"max_output_tokens":192})),out/"usage.sqlite")
        rows=[]
        for case,q,day,facts in dataset:
            cache.clear()
            active=[f for f in facts if f.visible_on(day) and f.source.observed_on<=day]
            def predict(mode,pool,order,started):
                passages=trim(SimpleNamespace(text=q),order,2600,8)
                before=provider.stats()
                error=None
                try:
                    value=answer(provider,q,passages,day,"reasoning" if mode in ("trace","managed") else "short").text
                except ProviderError as exc:
                    value=None
                    error=str(exc)
                after=provider.stats()
                rows.append(dict(case=case,mode=mode,text=value,status="invalid" if error else "answered" if value else "abstained",
                                 retrieved=[f.source.reference for f in passages],seconds=time.perf_counter()-started,
                                 input_tokens=after["input_tokens"]-before["input_tokens"],output_tokens=after["output_tokens"]-before["output_tokens"],
                                 source_bytes=sum(len(f.value.encode()) for f in pool)))
            for mode in MODES:
                started=time.perf_counter()
                if mode=="standard":
                    order=reversed(active)
                elif mode=="bm25":
                    order=bm25(q,active)
                elif mode=="semantic":
                    order=semantic(q,active,embed)
                elif mode=="hybrid":
                    order=hybrid(q,active,embed)
                else:
                    tags={f.fact_id:[kind for s in clauses(f.value,f.fact_id,f.predicate) if (kind:=classify(s))] for f in active}
                    order=rank_parents(q,active,tags,embed)
                predict(mode,active,order,started)
            if name=="longmemeval":
                state=load(ARCH/"blind"/(case+"-managed.json"))["managed_status"]
                if state!="completed":
                    rows.append(dict(case=case,mode="managed",text=None,status=state,retrieved=[],seconds=0,
                                     input_tokens=0,output_tokens=0,source_bytes=0))
                else:
                    turns=events(next(r for r in cases if r["case"]==case))
                    claims=prepared_claims(turns,load(ARCH/"extraction"/(case+".json")))
                    audit=audit_prefix(claims,turns)
                    if audit.get("source_restriction_signals") or audit.get("deletion_claims"):
                        raise ValueError("Unresolved restriction")
                    memory=TemporalMemory()
                    for item in claims:
                        _advance(memory,ENTITY,item)
                    fields,_=managed_fields(memory,turns,day)
                    allowed=[Fact(f.identity,ENTITY,f.predicate,f.text,Source(f.observed,f.source),f.start,f.end) for f in fields]
                    started=time.perf_counter()
                    predict("managed",allowed,rank_parents(q,allowed,{},embed),started)
            write(out/"predictions.json",rows)
            print(name,case,"checkpoint",flush=True)
        write(out/"usage.json",provider.stats())


if __name__=="__main__":
    main()
