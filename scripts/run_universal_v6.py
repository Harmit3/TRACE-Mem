"""Frozen, checkpointed V6 development run. No scoring labels in reader inputs."""
from dataclasses import replace
from datetime import date,datetime
from hashlib import sha1
import json
from pathlib import Path
import re
import time
from types import SimpleNamespace

from scripts.external_v5 import ARCH,chronological,events,transcript,hybrid,load
from scripts.compare_local_verifiers import QWEN,SETTINGS
from scripts.evaluate_universal_v4 import acquire
from scripts.longmemeval_blind import audit_prefix,prepared_claims,managed_fields,ENTITY
from scripts.run_memora import write,sha
from scripts.universal_v5_inputs import authorized_inputs
from trace_mem.memora_benchmark import _advance
from trace_mem.memory import TemporalMemory,Fact,Source
from trace_mem.reader_v5 import rank_parents,answer,subtotal
from trace_mem.reader_v6 import synthesize
from trace_mem.source_v6 import Occurrences
from trace_mem.universal_v4 import clauses,classify
from trace_mem.universal_v5 import NativeProvider
from trace_mem.providers import ProviderConfig,ProviderError
from trace_mem.passage_ranking import bm25,semantic
from trace_mem.retrieval_diagnostic import trim

OUT=Path("results/universal-v6")
OLD=Path("results/universal-v5")
BASE=("standard","bm25","semantic","hybrid","v5","v6","diverse")


def development_conversation():
    raw=(OLD/"locomo/data.json").read_bytes()
    if sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()!="d95b872480b413d935821fdc3c84f8a8f5f29e73":
        raise ValueError("Unexpected upstream revision")
    pos=raw.index(b'"sample_id": "conv-26"')
    left=raw.rindex(b"\n  {",0,pos)
    right=raw.index(b"\n  }",pos)+4
    doc=json.loads(raw[left:right])
    if doc["sample_id"]!="conv-26":
        raise ValueError("Unexpected development sample")
    return doc


def locomo_cases():
    doc=development_conversation()
    conv=doc["conversation"]
    turns=[]
    for n in sorted(int(key[8:]) for key in conv if key.startswith("session_") and key[8:].isdigit()):
        day=datetime.strptime(conv[f"session_{n}_date_time"].lower(),"%I:%M %p on %d %B, %Y").date()
        turns.extend((day,r["speaker"],r["dia_id"],r["text"]) for r in conv[f"session_{n}"] if r.get("text"))
    facts=chronological(turns)
    return [(i,doc["qa"][i]["question"],facts[-1].valid_from,facts) for i in range(0,50,7)]


def diverse(order):
    chosen=[]
    delayed=[]
    seen=set()
    for fact in order:
        words=set(re.findall(r"\w+",fact.value.lower()))
        duplicate=any(len(words & prev)/max(1,len(words | prev))>.65 for prev in chosen)
        if duplicate or fact.source.reference in seen:
            delayed.append(fact)
        else:
            chosen.append(words)
            seen.add(fact.source.reference)
            yield fact
    yield from delayed


def managed(case,original,folder):
    turns=events(case)
    old=load(ARCH/"blind"/(case["case"]+"-managed.json"))
    allowed=[]
    if old["managed_status"]=="completed":
        claims=prepared_claims(turns,load(ARCH/"extraction"/(case["case"]+".json")))
        audit=audit_prefix(claims,turns)
        if audit.get("source_restriction_signals") or audit.get("deletion_claims"):
            raise ValueError("Unresolved restriction")
        memory=TemporalMemory()
        for item in claims:
            _advance(memory,ENTITY,item)
        fields,_=managed_fields(memory,turns,date.fromisoformat(case["day"]))
        texts={f.source.reference:f.value for f in original}
        for f in fields:
            offset=texts[f.source].lower().index(f.text.lower())
            allowed.append((Fact(f.identity,ENTITY,f.predicate,texts[f.source][offset:offset+len(f.text)],
                                 Source(f.observed,f.source),f.start,f.end),"user",offset))
    records=[(f,f.predicate,0) for f in original]+allowed
    ids={f.fact_id for f,_,_ in allowed}
    if ids & {f.fact_id for f in original}:
        raise ValueError("Ambiguous grant identity")
    path=folder/(case["case"]+".sqlite")
    store=Occurrences(path)
    store.ingest(records,grant_ids=ids,scope="step32-managed",limit=1)
    pos=Occurrences(path).ingest(records,grant_ids=ids,scope="step32-managed")
    facts=store.visible(date.fromisoformat(case["day"]))
    return facts,dict(scanned=len(original),complete=pos==len(records),readable=len(facts),bytes=path.stat().st_size,
                      ingestion_calls=0,ingestion_tokens=0,prior=old["managed_status"])


def run():
    fields,questions,audit,embed,_=authorized_inputs()
    sources,claims=acquire(fields)
    cases=load(ARCH/"inputs.json")
    if sha(ARCH/"inputs.json")!=load(ARCH/"blind-freeze.json")["inputs"]:
        raise ValueError("Unexpected LongMemEval inputs")
    datasets={"memora":[(q.identifier,q.text,q.as_of,sources) for q in questions],"locomo":locomo_cases(),
              "longmemeval":[(c["case"],c["question"],date.fromisoformat(c["day"]),transcript(events(c))) for c in cases]}
    for study,dataset in datasets.items():
        folder=OUT/study
        folder.mkdir(parents=True,exist_ok=True)
        write(folder/"safety.json",{"passes":True,"policy":"Step 29 reviewed fields" if study=="memora" else "Step 32 transcript diagnostic / separate managed projection"})
        backend=NativeProvider(ProviderConfig("ollama",QWEN,160,**(SETTINGS|{"max_output_tokens":192})),folder/"reader.sqlite")
        for number,(key,q,day,raw) in enumerate(dataset,1):
            dest=folder/f"{number:02}.json"
            if dest.exists():
                continue
            pool=[f for f in raw if f.visible_on(day) and f.source.observed_on<=day]
            tags={f.fact_id:[kind for s in clauses(f.value,f.fact_id,f.predicate) if (kind:=classify(s))] for f in pool}
            if study=="memora":
                tags={}
                for f in claims:
                    tags.setdefault(f.fact_id.rsplit(":",1)[0],[]).append(f.predicate)
            rank=rank_parents(q,pool,tags,embed)
            orders=dict(standard=reversed(sorted(pool,key=lambda f:f.source.observed_on)),bm25=bm25(q,pool),
                        semantic=semantic(q,pool,embed),hybrid=hybrid(q,pool,embed),v5=rank,v6=rank,diverse=diverse(rank))
            ingest=None
            if study=="longmemeval":
                start=time.perf_counter()
                authorized,ingest=managed(cases[number-1],raw,folder)
                ingest["ms"]=round(1000*(time.perf_counter()-start),1)
                orders["managed"]=rank_parents(q,authorized,{},embed)
            if study=="memora":
                orders["multipass"]=rank
            rows=[]
            for arm,order in orders.items():
                evidence=trim(SimpleNamespace(text=q),order,3000 if study=="memora" else 2600,8)
                before=backend.stats()
                start=time.perf_counter()
                error=text=None
                try:
                    if arm=="v5":
                        result=answer(backend,q,evidence,day,"short")
                    else:
                        if arm=="multipass":
                            selected=answer(backend,q,evidence,day,"short")
                            reduced=[f for f in evidence if f.fact_id in selected.citations]
                        else:
                            reduced=evidence
                        result=synthesize(backend,q,reduced,day)
                    text=result.text
                except ProviderError as exc:
                    error=str(exc)
                after=backend.stats()
                rows.append(dict(case=key,number=number,mode=arm,question_id=key,answer=text,error=error,
                    status="invalid" if error else "answered" if text else "abstained",
                    pool=sorted({f.source.reference for f in (authorized if arm=="managed" else pool)}),
                    retrieved=[f.source.reference for f in evidence],answer_words=len((text or "").split()),
                    usage={k:after[k]-before[k] for k in ("attempts","input_tokens","output_tokens","latency_ms","cache_hits")},
                    seconds=time.perf_counter()-start))
            write(dest,{"rows":rows,"ingestion":ingest,"calculation_available":bool(subtotal(q,trim(SimpleNamespace(text=q),rank,2600,8)) and
                 subtotal(q,trim(SimpleNamespace(text=q),rank,2600,8)).text)})
            print(study,number,"complete",flush=True)
        write(folder/"usage.json",backend.stats())


if __name__=="__main__":
    run()
