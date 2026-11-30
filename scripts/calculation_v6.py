"""Blind deterministic comparator on the same Memora shortlist and 3000-byte budget."""
from types import SimpleNamespace
from time import perf_counter
from scripts.run_universal_v6 import OUT, authorized_inputs, acquire, rank_parents, trim, subtotal, write


def main():
    fields,questions,_,embed,_=authorized_inputs()
    sources,claims=acquire(fields)
    tags={}
    for claim in claims:
        tags.setdefault(claim.fact_id.rsplit(":",1)[0],[]).append(claim.predicate)
    folder=OUT/"calculation"
    folder.mkdir(exist_ok=True)
    for i,q in enumerate(questions,1):
        pool=[f for f in sources if f.visible_on(q.as_of) and f.source.observed_on<=q.as_of]
        order=rank_parents(q.text,pool,tags,embed)
        evidence=trim(SimpleNamespace(text=q.text),order,3000,8)
        start=perf_counter()
        result=subtotal(q.text,evidence)
        text=result.text if result else None
        row=dict(number=i,mode="subtotal",case=q.identifier,answer=text,status="answered" if text else "abstained",
                 retrieved=[f.source.reference for f in evidence],pool=sorted({f.source.reference for f in pool}),
                 answer_words=len((text or "").split()),seconds=perf_counter()-start,
                 usage=dict.fromkeys(("attempts","input_tokens","output_tokens","latency_ms","cache_hits"),0))
        write(folder/f"{i:02}.json",dict(rows=[row],ingestion=None,calculation_available=bool(text)))
    write(folder/"usage.json",dict(attempts=0,input_tokens=0,output_tokens=0))


if __name__=="__main__":
    main()
