"""Run a seven-persona public transcript diagnostic; preserve private predictions locally."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
from statistics import mean
import subprocess

from scripts.compare_local_verifiers import QWEN, SETTINGS, local_json
from scripts.score_memora_checks import aggregate_checks, pinned_formula, TYPES
from scripts.updateset_v2_pilot import QWEN_DIGEST
from trace_mem.data.memora import replay
from trace_mem.local_rubric import judge
from trace_mem.memora_benchmark import questions
from trace_mem.memory import Fact, Source
from trace_mem.passage_ranking import bm25
from trace_mem.providers import ChatProvider, ProviderConfig, ProviderError
from trace_mem.reader_v5 import answer
from trace_mem.retrieval_diagnostic import trim
from trace_mem.universal_v5 import NativeProvider

REV = "a6493188efc836d6511ed5e4163fe3ba87da30ff"
PERSONAS = ("creative_designer", "financial_analyst", "management_consultant",
            "marketing_manager", "sales_manager", "software_engineer", "startup_founder")
ARMS = ("v5", "bm25_first")
ROOT = Path(__file__).resolve().parents[1]


def save(path, value):
    with path.open("x", encoding="utf-8") as f:
        json.dump(value, f, indent=2, allow_nan=False)
        f.write("\n")


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def rubric(history):
    return history / f"evaluation_questions_{history.name}.json"


def selectors(path):
    return {task:list(range(len(group))) for task,group in json.loads(path.read_bytes())["questions"].items()}


def predict(history, reader):
    events = list(replay(history))
    facts = []
    for e in events:
        if e.role == "user":
            ref = f"{e.session_id}/{e.turn}"
            facts.append(Fact(ref, history.name, "utterance", e.message, Source(e.observed_on, ref), e.observed_on))
    rows = []
    for q in questions(rubric(history), selectors(rubric(history))):
        pool = [f for f in facts if f.source.observed_on <= q.as_of]
        packet = trim(q, bm25(q.text, pool), 3000, 8)
        failure = None
        try:
            result = answer(reader, q.text, packet, q.as_of, "short").text
        except ProviderError as exc:
            result, failure = None, type(exc).__name__
        rows.append(dict(key=q.identifier, v5=result, bm25_first=packet[0].value if packet else None,
                         error=failure, retrieved=len(packet)))
    return dict(rows=rows, sessions=len({e.session_id for e in events}), user_turns=len(facts))


def score(history, predictions, backend, formula):
    groups=json.loads(rubric(history).read_bytes())["questions"]
    refs={q["question_id"]:q for group in groups.values() for q in group}
    rows=predictions["rows"]
    if len(rows)!=len(refs) or {r["key"] for r in rows}!=set(refs):
        raise ValueError("Incomplete prediction lock")
    out={}
    for arm in ARMS:
        scores=[]
        counts=Counter()
        for r in rows:
            counts["abstained"]+=not r[arm] and not (arm=="v5" and r["error"])
            if arm=="v5" and r["error"]:
                counts["reader_failures"]+=1
                scores.append(0.)
                continue
            q=refs[r["key"]]
            try:
                verdicts={c["evaluation_question_id"]:judge(backend,r[arm],c["evaluation_question"])
                          for c in q["evaluation"]["evaluation_questions"]}
            except ProviderError:
                scores.append(0.)
                counts["judge_failures"]+=1
                continue
            m=aggregate_checks(q,verdicts,formula)
            scores.append(m["fama_arithmetic"])
            for t in TYPES:
                counts[t+"_correct"]+=m["correct"][t]
                counts[t+"_total"]+=m["totals"][t]
        out[arm]=dict(n=len(rows),fama=mean(scores),scores=scores,**counts)
    return out


def main(repo, folder, public):
    repo=repo.resolve()
    folder=folder.resolve()
    if (ROOT/"results") not in folder.parents or public.exists():
        raise ValueError("Use an ignored private folder and fresh aggregate destination")
    def git(*args):
        return subprocess.check_output(["git","-C",repo,*args],text=True).strip()
    paths=["data/weekly/"+p for p in PERSONAS]
    if git("rev-parse","HEAD")!=REV or git("status","--porcelain","--",*paths):
        raise ValueError("Expected clean, pinned benchmark inputs")
    tags={m["name"]:m["digest"] for m in local_json("/api/tags")["models"]}
    if tags.get(QWEN)!=QWEN_DIGEST:
        raise ValueError("Pinned local checkpoint unavailable")
    folder.mkdir(parents=True,exist_ok=True)
    reader=NativeProvider(ProviderConfig("ollama",QWEN,256,**SETTINGS),folder/"reader.sqlite")
    judge_backend=ChatProvider(ProviderConfig("ollama",QWEN,12000,**SETTINGS),folder/"judge.sqlite")
    locks={}
    for name in PERSONAS:
        f=folder/(name+".json")
        if not f.exists():save(f,predict(repo/"data/weekly"/name,reader))
        locks[name]=digest(f)
        print("Predictions ready",name,flush=True)
    lock=folder/"lock.json"
    if not lock.exists():save(lock,locks)
    if json.loads(lock.read_bytes())!=locks:raise ValueError("Changed predictions")
    formula=pinned_formula(repo,REV)
    results={}
    for name in PERSONAS:
        pred=json.loads((folder/(name+".json")).read_bytes())
        scores=folder/(name+".score.json")
        if not scores.exists():save(scores,score(repo/"data/weekly"/name,pred,judge_backend,formula))
        results[name]=dict(sessions=pred["sessions"],user_turns=pred["user_turns"],
                           arms=json.loads(scores.read_bytes()))
        print("Scored",name,flush=True)
    save(public,dict(revision=REV,model=QWEN_DIGEST,prediction_hashes=locks,personas=results,
                     reader=reader.stats(),judge=judge_backend.stats(),
                     macro={a:mean(p["arms"][a]["fama"] for p in results.values()) for a in ARMS}))


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    for k in ("repo","private","public"):p.add_argument(k,type=Path)
    a=p.parse_args()
    main(a.repo,a.private,a.public)
