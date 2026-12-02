"""Predict on the existing blind development inputs and lock each dataset before scoring."""
from datetime import date
from pathlib import Path
from types import SimpleNamespace
from time import perf_counter
import argparse
from scripts import run_universal_v6 as v6, score_universal_v6 as metrics
from trace_mem.context_v7 import respond
from trace_mem.providers import ProviderError

OUT=Path("results/universal-v7")

def run():
    fields,questions,_,embed,_=v6.authorized_inputs()
    sources,claims=v6.acquire(fields)
    tags={}
    for f in claims:tags.setdefault(f.fact_id.rsplit(":",1)[0],[]).append(f.predicate)
    cases=v6.load(v6.ARCH/"inputs.json")
    assert v6.sha(v6.ARCH/"inputs.json")==v6.load(v6.ARCH/"blind-freeze.json")["inputs"]
    studies={"memora":[(q.identifier,q.text,q.as_of,sources) for q in questions],"locomo":v6.locomo_cases(),
             "longmemeval":[(c["case"],c["question"],date.fromisoformat(c["day"]),v6.transcript(v6.events(c))) for c in cases]}
    for study,cases in studies.items():
        folder=OUT/study;folder.mkdir(parents=True,exist_ok=True)
        provider=v6.NativeProvider(v6.ProviderConfig("ollama",v6.QWEN,100,**(v6.SETTINGS|{"max_output_tokens":192})),folder/"reader.sqlite")
        for n,(key,q,day,raw) in enumerate(cases,1):
            dest=folder/f"{n:02}.json"
            if dest.exists():continue
            pool=[f for f in raw if f.visible_on(day) and f.source.observed_on<=day]
            enrich=tags if study=="memora" else {f.fact_id:[k for s in v6.clauses(f.value,f.fact_id,f.predicate) if (k:=v6.classify(s))] for f in pool}
            rows=[]
            for mode,order in (("direct",v6.hybrid(q,pool,embed)),("reasoning",v6.rank_parents(q,pool,enrich,embed))):
                budget=3000 if study=="memora" else 2600
                fields=v6.trim(SimpleNamespace(text=q),order,budget,8)
                before=provider.stats();start=perf_counter()
                delivered=[];error=None;answer=None
                try:
                    answer,delivered=respond(provider,q,day,fields,reasoning=mode=="reasoning",budget=3800)
                except ProviderError as exc:error=str(exc)
                after=provider.stats()
                rows.append(dict(number=n,case=key,mode=mode,answer=answer,error=error,status="invalid" if error else "answered" if answer else "abstained",
                    answer_words=len((answer or "").split()),pool=list({f.source.reference for f in pool}),retrieved=[r["source"] for r in delivered],
                    seconds=perf_counter()-start,usage={k:after[k]-before[k] for k in ("attempts","input_tokens","output_tokens","latency_ms","cache_hits")}))
            v6.write(dest,dict(rows=rows,ingestion=None,calculation_available=False))
        v6.write(folder/"usage.json",provider.stats())
        metrics.OUT=OUT
        metrics.main(study)
        print(study,"complete",flush=True)

def managed_replay():
    folder=OUT/"managed"/"longmemeval"
    folder.mkdir(parents=True,exist_ok=True)
    assert v6.sha(v6.ARCH/"inputs.json")==v6.load(v6.ARCH/"blind-freeze.json")["inputs"]
    provider=v6.NativeProvider(v6.ProviderConfig("ollama",v6.QWEN,30,**(v6.SETTINGS|{"max_output_tokens":192})),folder/"reader.sqlite")
    for n,c in enumerate(v6.load(v6.ARCH/"inputs.json"),1):
        pool,ingestion=v6.managed(c,v6.transcript(v6.events(c)),folder)
        q=c["question"]
        from trace_mem.passage_ranking import bm25
        order=bm25(q,pool) if pool else []
        fields=v6.trim(SimpleNamespace(text=q),order,2600,8)
        before=provider.stats()
        start=perf_counter()
        ans,rows=respond(provider,q,date.fromisoformat(c["day"]),fields)
        after=provider.stats()
        row=dict(number=n,case=c["case"],mode="managed",answer=ans,status="answered" if ans else "abstained",
                 answer_words=len((ans or "").split()),pool=[f.source.reference for f in pool],retrieved=[r["source"] for r in rows],
                 seconds=perf_counter()-start,usage={k:after[k]-before[k] for k in ("attempts","input_tokens","output_tokens","latency_ms","cache_hits")})
        v6.write(folder/f"{n:02}.json",dict(rows=[row],ingestion=ingestion,calculation_available=False))
    v6.write(folder/"usage.json",provider.stats())
    metrics.OUT=folder.parent
    metrics.main("longmemeval")

if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--managed",action="store_true")
    if parser.parse_args().managed:managed_replay()
    else:run()
