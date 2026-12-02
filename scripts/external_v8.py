"""Replay on frozen V5 evidence. Private inputs and predictions stay under results."""
from datetime import date
from pathlib import Path
from time import perf_counter
from types import SimpleNamespace

from scripts import run_universal_v6 as v6
from trace_mem.reader_v8 import decide
from trace_mem.providers import ProviderError

ROOT = Path("results/universal-v8")
PUBLIC = Path("research/universal_v8")


def run():
    fields, questions, _, embed, _ = v6.authorized_inputs()
    sources, claims = v6.acquire(fields)
    cases = v6.load(v6.ARCH/"inputs.json")
    assert v6.sha(v6.ARCH/"inputs.json") == v6.load(v6.ARCH/"blind-freeze.json")["inputs"]
    datasets = {"memora":[(q.identifier,q.text,q.as_of,sources) for q in questions],
                "longmemeval":[(c["case"],c["question"],date.fromisoformat(c["day"]),v6.transcript(v6.events(c))) for c in cases],
                "locomo":v6.locomo_cases()}
    public = {}
    for study, data in datasets.items():
        folder = ROOT/study
        folder.mkdir(parents=True,exist_ok=True)
        provider = v6.NativeProvider(v6.ProviderConfig("ollama",v6.QWEN,40,**(v6.SETTINGS|{"max_output_tokens":192})),folder/"reader.sqlite")
        outputs = []
        for n,(key,q,day,raw) in enumerate(data,1):
            pool = [f for f in raw if f.visible_on(day) and f.source.observed_on<=day]
            tags = {}
            if study=="memora":
                for f in claims:
                    tags.setdefault(f.fact_id.rsplit(":",1)[0],[]).append(f.predicate)
            else:
                tags={f.fact_id:[k for s in v6.clauses(f.value,f.fact_id,f.predicate) if (k:=v6.classify(s))] for f in pool}
            order=v6.rank_parents(q,pool,tags,embed)
            evidence=v6.trim(SimpleNamespace(text=q),order,3000 if study=="memora" else 2600,8)
            old=next(r for r in v6.load(v6.OUT/study/f"{n:02}.json")["rows"] if r["mode"]=="v5")
            assert old["retrieved"]==[f.source.reference for f in evidence] and old["case"]==key
            start=perf_counter()
            decision=decide(q,day,evidence,{f.fact_id:f for f in pool}.get)
            if decision.status=="unsupported":
                # Use the frozen comparator verbatim, including invalid/abstained outcomes.
                text=old["answer"]
                status=old["status"]
            else:
                text=decision.text
                status="answered" if text else "abstained"
            outputs.append(dict(n=n,route=decision.route,status=status,answer=text,decision=decision.status,
                                ms=(perf_counter()-start)*1000,same=(text,status)==(old["answer"],old["status"])))
        dest=folder/"locked.json"
        v6.write(dest,outputs)
        # Identical predictions inherit the frozen scorer judgment only after locking.
        if not all(r["same"] for r in outputs):
            raise RuntimeError("Changed external predictions require separate scoring")
        old=v6.load(v6.OUT/study/"public.json")
        public[study]=dict(n=len(outputs),score=old["arms"]["v5"]["failure_inclusive"],frozen_cost=old["arms"]["v5"],
                           replay_calls=provider.stats()["attempts"],locked_sha256=v6.sha(dest),
                           routes=[{k:r[k] for k in ("n","route","decision","ms")} for r in outputs])
    v6.write(PUBLIC/"external.json",public)

if __name__=="__main__":
    run()
