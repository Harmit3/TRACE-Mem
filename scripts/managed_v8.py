"""Managed projection replay using the original grants and scorer."""
from datetime import date
from time import perf_counter
from types import SimpleNamespace
from scripts.external_v8 import ROOT,PUBLIC,v6
from scripts import score_universal_v6 as score
from trace_mem.reader_v8 import hybrid
from trace_mem.providers import ProviderError

def main():
    folder=ROOT/"managed"/"longmemeval"
    folder.mkdir(parents=True,exist_ok=True)
    assert v6.sha(v6.ARCH/"inputs.json")==v6.load(v6.ARCH/"blind-freeze.json")["inputs"]
    backend=v6.NativeProvider(v6.ProviderConfig("ollama",v6.QWEN,14,**(v6.SETTINGS|{"max_output_tokens":192})),folder/"reader.sqlite")
    for n,c in enumerate(v6.load(v6.ARCH/"inputs.json"),1):
        pool,ingestion=v6.managed(c,v6.transcript(v6.events(c)),folder)
        q=c["question"];day=date.fromisoformat(c["day"])
        evidence=v6.trim(SimpleNamespace(text=q),v6.bm25(q,pool) if pool else [],2600,8)
        store=v6.Occurrences(folder/(c["case"]+".sqlite"))
        def resolve(i):
            return next((f for f in store.visible(day) if f.fact_id==i),None)
        before=backend.stats();start=perf_counter()
        try:
            ans=hybrid(q,day,evidence,resolve,lambda question,fields,d:v6.answer(backend,question,fields,d,"short")).text
            status="answered" if ans else "abstained"
        except ProviderError:
            ans=None;status="invalid"
        after=backend.stats()
        row=dict(number=n,case=c["case"],mode="managed",answer=ans,status=status,answer_words=len((ans or "").split()),
                 pool=[f.source.reference for f in pool],retrieved=[f.source.reference for f in evidence],seconds=perf_counter()-start,
                 usage={k:after[k]-before[k] for k in ("attempts","input_tokens","output_tokens","latency_ms","cache_hits")})
        v6.write(folder/f"{n:02}.json",dict(rows=[row],ingestion=ingestion,calculation_available=False))
    v6.write(folder/"usage.json",backend.stats())
    score.OUT=folder.parent
    score.main("longmemeval")
    v6.write(PUBLIC/"managed.json",v6.load(folder/"public.json"))
if __name__=="__main__":main()
