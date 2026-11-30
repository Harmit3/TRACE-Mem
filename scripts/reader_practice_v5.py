"""Single-user, fictional V5 reader lab. Only a human operator can approve passages."""
from argparse import ArgumentParser
from datetime import date
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from uuid import uuid4

from trace_mem.passage_ranking import bm25, semantic
from trace_mem.features_v3 import CachedMiniLM
from trace_mem.memory import Fact, Source
from trace_mem.providers import ProviderConfig, ProviderError
from trace_mem.reader_v2 import profile
from trace_mem.reader_v5 import answer, rank_parents
from trace_mem.retrieval_diagnostic import trim
from trace_mem.universal_store import ReviewedExcerpts
from trace_mem.universal_v4 import extract
from trace_mem.universal_v5 import NativeProvider
from trace_mem.workspace_chat import discover
from trace_mem.workspace import NoRedirect
from urllib.request import ProxyHandler, build_opener

ACTOR = "fictional-practice"


def approved(store, text, effective, replaces=None):
    reference = uuid4().hex
    store.approve(reference,"user",text,0,len(text),date.today().isoformat(),effective,replaces=replaces)
    store.grant(reference,ACTOR,history=True)
    return reference


def ask(store, question, day, model, mode, encoder):
    if mode not in ("standard","rag","trace") or not question.strip() or len(question.encode())>1200:
        raise ValueError("Choose a valid mode and enter a question of up to 1200 UTF-8 bytes")
    facts, tags = [], {}
    if mode != "standard":
        for row in store.visible(ACTOR,day.isoformat()):
            facts.append(Fact(row["id"],ACTOR,"excerpt",row["text"],Source(date.fromisoformat(row["observed"]),row["id"]),
                              date.fromisoformat(row["start"]),date.fromisoformat(row["end"]) if row["end"] else None))
        for row in store.visible(ACTOR,day.isoformat(),structured=True):
            tags.setdefault(row["id"],[]).append(row["kind"])
    if encoder and facts:
        ranked = rank_parents(question,facts,tags,encoder) if mode=="trace" else semantic(question,facts,encoder)
        reason = "semantic plus lexical rank across question parts" if mode=="trace" else "semantic similarity"
    else:
        ranked = bm25(question,facts)
        reason = "offline word matching"
    selected = trim(SimpleNamespace(text=question),ranked,3000,8)
    with TemporaryDirectory() as folder:
        p = NativeProvider(ProviderConfig("ollama",model,1,max_output_tokens=192,context_tokens=4096,seed=23),
                           Path(folder)/"session.sqlite")
        if mode=="standard":
            text = p.generate("practice-chat","Answer concisely. Say when you lack evidence.",question,
                              lambda raw: raw.strip() or None)
            citations = ()
        else:
            result = answer(p,question,selected,day,profile(question) if mode=="trace" else "short")
            text,citations = result.text,result.citations
        return {"answer":text or "Insufficient authorized evidence.","citations":citations,
                "selected":[(f.fact_id,f.value) for f in selected],"reason":reason,
                "eligible":len(facts),"usage":p.stats()}


def main():
    parser=ArgumentParser(description=__doc__)
    parser.add_argument("--profile",type=Path,default=Path.home()/".trace-mem-v5-fictional")
    args=parser.parse_args()
    store=ReviewedExcerpts(args.profile)
    models=discover(build_opener(ProxyHandler({}),NoRedirect()))
    model=models[0] if models else None
    try:
        encoder=CachedMiniLM()
    except (ImportError,OSError,RuntimeError):
        encoder=None
    mode="trace"
    day=date.today()
    print("Fictional reader practice. Enter help for commands. Approved passages can be shared with the selected local model.")
    while True:
        try:
            op=input(f"[{mode} | {day} | {model or 'offline'}] > ").strip().lower()
            if op=="quit":
                return
            if op=="help":
                print("add · correct · list · forget · date · model · mode · ask · quit")
            elif op in ("add","correct"):
                prior=input("Current passage ID to replace: ").strip() if op=="correct" else None
                text=input("New fictional passage: ")
                effective=date.fromisoformat(input("Effective date (YYYY-MM-DD): ")).isoformat()
                found,_=extract(text,"pending","user")
                print("Proposed passage:",text)
                print("Rule categories:",", ".join(k for _,k in found) or "unclassified")
                if input("Retain this whole passage and allow local-model retrieval? [yes/no] ")=="yes":
                    print("Approved",approved(store,text,effective,prior))
            elif op=="list":
                for row in store.visible(ACTOR,day.isoformat()):
                    print(row["id"],row["start"],"to",row["end"] or "current",row["text"])
            elif op=="forget":
                ref=input("Passage ID: ").strip()
                if input("Forget this passage and its derived claims? [yes/no] ")=="yes":
                    store.forget(ref)
            elif op=="date":
                value=date.fromisoformat(input("View as of (YYYY-MM-DD): "))
                if value>date.today():
                    raise ValueError("Choose today or an earlier date")
                day=value
            elif op=="model":
                print(models)
                choice=input("Installed model tag: ").strip()
                if choice in models:
                    model=choice
            elif op=="mode":
                choice=input("standard / rag / trace: ").strip()
                if choice in ("standard","rag","trace"):
                    mode=choice
            elif op=="ask":
                if not model:
                    raise ValueError("Start local Ollama with an installed model, then restart practice")
                out=ask(store,input("Question: "),day,model,mode,encoder)
                print(out["answer"])
                for ref,text in out["selected"]:
                    print("*" if ref in out["citations"] else "-",ref,text)
                print(out["reason"],"| eligible passages omitted by budget/rank:",out["eligible"]-len(out["selected"]))
                print("Retrieved passages may be incomplete. A subtotal covers only the entries counted.")
            elif op:
                print("Enter help for commands.")
        except (ValueError,ProviderError) as err:
            print(str(err))
        except (EOFError,KeyboardInterrupt):
            return


if __name__=="__main__":
    main()
