"""Measure research-only ingestion separately from the much narrower managed grant."""
from datetime import date
from time import perf_counter
from scripts.run_universal_v6 import OUT, ARCH, load, sha, transcript, events, Occurrences, write


def main():
    if sha(ARCH/"inputs.json") != load(ARCH/"blind-freeze.json")["inputs"]:
        raise ValueError("Unexpected development inputs")
    rows = []
    for case, old in zip(load(ARCH/"inputs.json"), load(ARCH/"extraction-report.json")["cases"], strict=True):
        assert old["case"] == case["case"]
        path = OUT/"diagnostic-storage"/(case["case"]+".sqlite")
        facts = transcript(events(case))
        records = [(f, f.predicate, 0) for f in facts]
        grants = {f.fact_id for f in facts}
        opts = dict(grant_ids=grants, scope="step32-transcript-research-only", batch=64)
        start = perf_counter()
        store = Occurrences(path)
        store.ingest(records, **opts, limit=1)
        reopened = Occurrences(path)
        assert reopened.ingest(records, **opts) == len(facts)
        day = date.fromisoformat(case["day"])
        visible = reopened.visible(day)
        expected = [(f.fact_id,f.value,f.predicate,f.source) for f in facts if f.source.observed_on<=day and f.visible_on(day)]
        assert sorted(expected) == sorted((f.fact_id,f.value,f.predicate,f.source) for f in visible)
        rows.append(dict(case=case["case"], inputs=len(facts), visible=len(visible), db_bytes=path.stat().st_size,
                         elapsed_ms=round(1000*(perf_counter()-start),2), legacy=old))
    write(OUT/"diagnostic-ingestion.json",dict(histories=rows,model_calls=0,input_tokens=0,output_tokens=0))


if __name__=="__main__":
    main()
