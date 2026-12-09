"""Human-reviewed, local-only practice API. Profile path is chosen at process startup."""
from datetime import date
from pathlib import Path
from tempfile import TemporaryDirectory
import re

from trace_mem.mcp_store import LABEL,Practice,initialize
from trace_mem.memory import Fact,Source
from trace_mem.providers import ProviderConfig
from trace_mem.reader_v6 import synthesize
from trace_mem.universal_v5 import NativeProvider

ACTOR="practice-ui"


def open_practice(root):
    root=Path(root)
    if not root.exists():
        initialize(root)
        (root/"v6-fictional-profile").touch(exist_ok=False)
    if not (root/"v6-fictional-profile").is_file():
        raise ValueError("Expected a dedicated V6 fictional practice profile")
    return Practice(root)


def action(store,p,models,*,source="practice:owner",kind="permanent",expires=None):
    op=p.get("op")
    if op=="pending":
        return {"pending":store.pending()}
    if op in ("approve","reject"):
        ticket=p.get("ticket")
        if not isinstance(ticket,str) or not re.fullmatch(r"[a-f0-9]{32}",ticket):
            raise ValueError("Choose an available proposal")
        return {"state":store.decide(ticket,op=="approve")}
    label=p.get("label")
    if not isinstance(label,str) or not re.fullmatch(LABEL,label):
        raise ValueError("Use a lowercase label of up to 64 characters")
    if op in ("propose","correct","forget"):
        if p.get("authorized") is not True:
            raise ValueError("Confirm this fictional label may be stored and shared with local inference")
        if op!="forget":
            value=p.get("text")
            day=date.fromisoformat(p["date"])
            if kind not in ("permanent","temporary","uncertain") or (kind=="temporary") != bool(expires):
                raise ValueError("Temporary events require an exclusive end date.")
            if expires and date.fromisoformat(expires)<=day:
                raise ValueError("Expiry must follow the effective date.")
            if kind=="temporary" and op=="correct":
                raise ValueError("Use a separate event label for temporary visits.")
            if not isinstance(value,str) or not value.strip() or not value.isprintable() or len(value)>240 or day>date.today():
                raise ValueError("Use a printable fictional passage of 1 to 240 characters and a valid past or current date")
        with store.transaction() as db:
            # Two first proposals for the same label may arrive together. Initialize
            # once without replacing an existing grant or invalidating its tickets.
            db.execute("INSERT INTO grants(agent,label,can_read,history,propose) VALUES(?,?,1,1,1) "
                       "ON CONFLICT(agent,label) DO NOTHING", (ACTOR, label))
        if op=="forget":
            return store.propose(ACTOR,op,label,None,None,None,None,"practice:request")
        return store.propose(ACTOR,"add" if op=="propose" else "correct",label,value,str(day),expires,kind,source)
    if op not in ("history","ask"):
        raise ValueError("Unknown practice action")
    if op=="history":
        return store.read(ACTOR,"history",label,limit=12)
    day=date.fromisoformat(p["date"])
    question=p.get("question")
    if not isinstance(question,str) or not 0<len(question.strip())<=500 or p.get("model") not in models:
        raise ValueError("Enter a question and choose an installed local model")
    rows=store.read(ACTOR,"recall",label,str(day),1)["evidence"]
    facts=[Fact(r["id"],"practice",label,r["value"],Source(date.fromisoformat(r["observed"]),r["source"]),
                date.fromisoformat(r["start"]),date.fromisoformat(r["end"]) if r["end"] else None) for r in rows]
    with TemporaryDirectory() as folder:
        pvd=NativeProvider(ProviderConfig("ollama",p["model"],1,context_tokens=4096,max_output_tokens=192,seed=23),
                           Path(folder)/"usage.sqlite")
        # An effective-time lookup may expose a backdated reviewed record; never send observations from the future.
        evidence=[f for f in facts if f.source.observed_on<=day]
        result=synthesize(pvd,question,evidence,day)
        return {"answer":result.text,"retrieved":[{"id":f.fact_id,"text":f.value,"observed":str(f.source.observed_on),
                "effective":str(f.valid_from),"source":f.source.reference} for f in evidence],
                "citations":result.citations,"usage":pvd.stats()}
