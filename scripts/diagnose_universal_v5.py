"""Offline diagnosis after blind prediction lock. Export aggregate counts only."""
from collections import Counter
import json

from scripts.components_universal_v5 import OUT
from scripts.evaluate_universal_v4 import acquire, ranked
from scripts.longmemeval_blind import bm25, semantic
from scripts.run_memora import write
from scripts.run_memora_failure_isolation import DESIGN
from scripts.universal_v5_inputs import authorized_inputs
from trace_mem.retrieval_diagnostic import trim


def main():
    root = OUT/"blind"
    if not (root/"probe.json").is_file():
        raise ValueError("Blind replay must finish first")
    fields, questions, _, embed, _ = authorized_inputs()
    source, claims = acquire(fields)
    nominations = json.loads(DESIGN.read_bytes())["questions"]
    stats = Counter()
    for q, ref in zip(questions,nominations,strict=True):
        pool = [f for f in source+claims if f.visible_on(q.as_of) and f.source.observed_on<=q.as_of]
        scores = Counter()
        for order in (bm25(q.text,pool),semantic(q.text,pool,embed)):
            for i,fact in enumerate(order,1):
                scores[fact] += 1/(60+i)
        raw = sorted(scores,key=lambda f:(-scores[f],f.fact_id))
        unique = list(ranked(q.text,pool,embed))
        final = trim(q,unique,3000,8)
        for name,facts in (("eligible",pool),("ranked",raw[:8]),("dedup",unique[:8]),("trimmed",final)):
            stats[name] += len(set(ref["spans"]).intersection(f.source.reference for f in facts))
        stats["delivered_children"] += sum(f.predicate!="excerpt" for f in final)
    q = questions[-1]
    pool = [f for f in source if f.visible_on(q.as_of) and f.source.observed_on<=q.as_of]
    evidence = {f.fact_id:f.value for f in trim(q,ranked(q.text,pool,embed),3000,8)}
    raw = json.loads((root/"probe.private.jsonl").read_text())["raw"]
    body = json.loads(raw["message"]["content"])
    diagnostic = Counter()
    for pair in body.get("quotes",[]):
        key = pair.get("fact_id")
        if key not in evidence:
            diagnostic["unknown_id"] += 1
        elif pair.get("quote") not in evidence[key]:
            diagnostic["nonverbatim_quote"] += 1
        else:
            diagnostic["valid"] += 1
    write(OUT/"diagnosis.json",{"v4":dict(stats),"reader_replay":{"finish":raw.get("done_reason"),
          "quotes":dict(diagnostic),"status":body.get("status")}})


if __name__=="__main__":
    main()
