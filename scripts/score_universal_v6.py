"""Separate scoring process. Aggregate counts only; no benchmark content in public outputs."""
from collections import Counter,defaultdict
import sys
from pathlib import Path
from scripts.run_universal_v6 import OUT,OLD,ARCH,QWEN,SETTINGS,load,development_conversation
from scripts.run_memora import write,sha
from scripts.score_external_v5 import selected_records,official_locomo,DESIGN,official_prompt,judge_prediction,evidence_labels
from scripts.summarize_authorized_evidence import input_history,read_rubric,pinned_formula,judge,aggregate_checks
from scripts.extract_memora_full import seed_cache
from scripts.run_memora_failure_isolation import DESIGN as NOM
from trace_mem.providers import ProviderConfig,ChatProvider,ProviderError


def main(study):
    folder=OUT/study
    if study=="calculation":
        study="memora"
    count={"memora":15,"locomo":8,"longmemeval":14}[study]
    locked=[folder/f"{i:02}.json" for i in range(1,count+1)]
    fingerprint={p.name:sha(p) for p in locked}
    lock=folder/"lock.json"
    if lock.exists() and load(lock)!=fingerprint:
        raise ValueError("Locked predictions changed")
    if not lock.exists():
        write(lock,fingerprint)
    blobs=[load(p) for p in locked]
    backend=ChatProvider(ProviderConfig("ollama",QWEN,1200,**(SETTINGS if study=="memora" else SETTINGS|{"max_output_tokens":16})),
                         folder/"judge.sqlite")
    if study=="memora":
        repo=Path("third_party/Memora")
        design,hist,rev=input_history(repo)
        rubric=read_rubric(hist/f"evaluation_questions_{hist.name}.json",design["question_indices"])
        formula=pinned_formula(repo,rev)
        targets=load(NOM)["questions"]
        for old in (OLD/"blind").glob("*/scoring/judge.sqlite"):
            seed_cache(backend.database,old)
        denied=[x["span"].casefold().strip() for x in load(Path("results/memora-step29-grants/span-plan-v1.json"))["deny"]]
    elif study=="locomo":
        doc=development_conversation()
        official=official_locomo()
    else:
        config=load(DESIGN)
        data=Path("data/longmemeval/s.json")
        if sha(data)!=config["dataset_sha256"]:
            raise ValueError("Unexpected release")
        refs=dict(zip([c["case"] for c in load(ARCH/"inputs.json")],selected_records(data,config["selected"]),strict=True))
        prompt=official_prompt(Path("third_party/LongMemEval"),config)
        seed_cache(backend.database,OLD/"external/longmemeval/v5judge.sqlite")
    groups=defaultdict(Counter)
    public=[]
    for blob in blobs:
        for r in blob["rows"]:
            value=0.
            problem=r["status"]=="invalid"
            g=groups[r["mode"]]
            if study=="memora":
                ref=rubric[r["case"]]
                gold=set(targets[r["number"]-1]["spans"])
                leaks=sum(s in (r["answer"] or "").casefold() for s in denied)
                if leaks:
                    raise ValueError("Restricted span detected")
                if not problem:
                    try:
                        checks={q["evaluation_question_id"]:judge(backend,r["answer"],q["evaluation_question"])
                                for q in ref["evaluation"]["evaluation_questions"]}
                        m=aggregate_checks(ref,checks,formula)
                        value=m["fama_arithmetic"]
                        for kind in ("memory_presence","forgetting_absence"):
                            g[kind+"_hits"]+=m["correct"][kind]
                            g[kind+"_checks"]+=m["totals"][kind]
                    except ProviderError:
                        problem=True
            elif study=="locomo":
                qa=dict(doc["qa"][r["case"]])
                qa.setdefault("answer","")
                gold=set(qa.get("evidence",[]))
                qa["prediction"]=r["answer"] or "No information available."
                value=0. if problem else float(official([qa])[0][0])
            else:
                ref=refs[r["case"]]
                _,gold=evidence_labels(ref)
                if "_abs" in ref["question_id"]:
                    gold=set()
                gated=r["mode"]=="managed" and not r["pool"]
                verdict="unavailable" if gated else judge_prediction(backend,prompt,ref,dict(text=r["answer"],status=r["status"]))
                problem=problem or verdict in ("invalid-judge","unavailable")
                value=float(verdict=="correct")
            eligible=len(gold.intersection(r["pool"]))
            delivered=len(gold.intersection(r["retrieved"]))
            g.update(n=1,score_sum=value,errors=int(problem),abstentions=int(r["status"]=="abstained"),seconds=r["seconds"],
                     words=r["answer_words"],eligible=eligible,delivered=delivered,nominated=len(gold),**r["usage"])
            public.append(dict(number=r["number"],arm=r["mode"],score=value,eligible=eligible,delivered=delivered,
                               outcome="unavailable" if problem and r["status"]=="abstained" else "invalid" if problem else r["status"],
                               words=r["answer_words"]))
    for g in groups.values():
        g["failure_inclusive"]=g["score_sum"]/g["n"]
    write(folder/"public.json",dict(arms=groups,questions=public,judge=backend.stats(),reader=load(folder/"usage.json"),
         ingestion=[b["ingestion"] for b in blobs if b["ingestion"]],calculation_questions=[i for i,b in enumerate(blobs,1) if b["calculation_available"]]))


if __name__=="__main__":
    main(sys.argv[1])
