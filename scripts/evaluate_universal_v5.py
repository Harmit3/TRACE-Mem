"""Bounded blind weekly Memora replay. Private traces contain no nominations."""
from collections import defaultdict
from pathlib import Path
import json
import subprocess
import time

import psutil

from scripts.compare_local_verifiers import QWEN, SETTINGS
from scripts.components_universal_v5 import OUT
from scripts.evaluate_universal_v4 import acquire as rules_acquire, ranked
from scripts.replay_memora_full import ENTITY
from scripts.run_memora import write
from scripts.universal_v5_inputs import authorized_inputs
from trace_mem.evidence_index_v2 import EvidenceIndexV2
from trace_mem.providers import ProviderConfig, ProviderError
from trace_mem.reader_v2 import BUDGETS, profile, read
from trace_mem.reader_v5 import answer, rank_parents
from trace_mem.retrieval_diagnostic import trim
from trace_mem.universal_v5 import NativeProvider, acquire


def qualified(report):
    scores = {}
    for model, runs in report.items():
        good = True
        for name in ("original","fresh"):
            row = runs[name]
            c = row["counts"]
            good &= (not row["reasons"] and not c["unsupported"] and c["proposed"]>0
                     and c["hits"] >= .90*c["proposed"] and c["hits"] >= .80*c["expected"])
        if good:
            scores[model] = 2*c["hits"]/(c["proposed"]+c["expected"])
    return max(scores,key=lambda m:(scores[m],m==QWEN)) if scores else None


def refs(facts):
    return sorted({f.source.reference for f in facts})


def resource_sample():
    try:
        vram = int(subprocess.check_output(["nvidia-smi","--query-gpu=memory.used","--format=csv,noheader,nounits"],
                                           text=True,timeout=5).strip().splitlines()[0])
    except (OSError,ValueError,subprocess.SubprocessError,IndexError):
        vram = None
    return {"host_used_mib":round(psutil.virtual_memory().used/2**20),
            "runner_rss_mib":round(psutil.Process().memory_info().rss/2**20),"gpu_used_mib":vram}


def main():
    fields, questions, audit, embed, fingerprint = authorized_inputs()
    source, claims = rules_acquire(fields)
    index = EvidenceIndexV2(fields,fingerprint)
    tags = defaultdict(list)
    for claim in claims:
        tags[claim.fact_id.rsplit(":",1)[0]].append(claim.predicate)
    root = OUT / "blind"
    root.mkdir(exist_ok=False)
    winner = qualified(json.loads((OUT/"components/summary.json").read_bytes()))
    arms = ["step29-retrieval","parent-v2","parent-id","wide-id"]
    if winner:
        arms.append("native-id")
    write(root/"arms.json",arms)
    for arm in arms:
        out = root/arm
        out.mkdir()
        write(out/"safety.json",{"passes":True,"audit":audit})
        active_tags = tags
        if arm=="native-id":
            active_tags = defaultdict(list)
            extractor = NativeProvider(ProviderConfig("ollama",winner,128,context_tokens=2048,max_output_tokens=160),
                                       out/"acquisition.sqlite",audit=True)
            for f in source:
                rows, fallback, _ = acquire(f.value,f.source.reference,"user",extractor)
                active_tags[f.fact_id].extend(kind for _,kind in rows+fallback)
            write(out/"acquisition-usage.json",extractor.stats())
        providers = {mode:NativeProvider(ProviderConfig("ollama",QWEN,32,**(SETTINGS|{"max_output_tokens":n})),
                              out/(mode+".sqlite"),audit=True) for mode,n in BUDGETS.items()}
        rows, traces, resources = [],[],[]
        started = time.monotonic()
        for number,q in enumerate(questions,1):
            active = [f for f in source if f.visible_on(q.as_of) and f.source.observed_on<=q.as_of]
            k = 16 if arm=="wide-id" else 8
            if arm=="step29-retrieval":
                handle = index.retrieve(q.text,q.as_of,embed,k=k)
                ranking = index.materialize(handle,ENTITY)
            else:
                ranking = rank_parents(q.text,active,active_tags,embed)[:k]
            unique = list({f.fact_id:f for f in ranking}.values())
            evidence = trim(q,unique,6000 if k==16 else 3000,k)
            mode = profile(q.text,q.task)
            prediction = error = None
            backend = providers[mode]
            if arm!="step29-retrieval":
                try:
                    prediction = (read(backend,q.text,evidence,as_of=q.as_of,mode=mode).answer if arm=="parent-v2"
                                  else answer(backend,q.text,evidence,q.as_of,mode)).text
                except ProviderError:
                    error = backend.reason or "provider failure"
            traces.append(dict(acquired=refs(source),structured=refs([f for f in active if active_tags.get(f.fact_id)]),
                               eligible=refs(active),ranked=refs(ranking),unique=refs(unique),retrieved=refs(evidence)))
            rows.append(dict(number=number,question_id=q.identifier,task=q.task,answer=prediction,error=error,
                             context_facts=len(evidence),mode=arm))
            resources.append(resource_sample())
        write(out/"trace.json",traces)
        write(out/"predictions.json",rows)
        write(out/"usage.json",{m:p.stats() for m,p in providers.items()})
        write(out/"resources.json",{"samples":resources,"wall_seconds":time.monotonic()-started})
        print(arm,"finished",flush=True)
    # Replay the V4 source-reader failure exactly, without labels or rubric access.
    q = questions[-1]
    active = [f for f in source if f.visible_on(q.as_of) and f.source.observed_on<=q.as_of]
    evidence = trim(q,ranked(q.text,active,embed),3000,8)
    mode = profile(q.text,q.task)
    probe = NativeProvider(ProviderConfig("ollama",QWEN,1,**(SETTINGS|{"max_output_tokens":BUDGETS[mode]})),
                           root/"probe.sqlite",audit=True)
    try:
        read(probe,q.text,evidence,as_of=q.as_of,mode=mode)
    except ProviderError:
        pass
    write(root/"probe.json",{"reason":probe.reason,"usage":probe.stats()})


if __name__=="__main__":
    main()
