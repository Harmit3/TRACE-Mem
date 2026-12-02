"""Post-lock blinded model grading and separate local intent probes on new questions."""
import json
from pathlib import Path
from time import perf_counter
from scripts.site_pilot import MODELS,ollama
from scripts.extension_fixtures import put
from trace_mem.reader_v8 import route

PUBLIC=Path("research/universal_v8")
QUESTIONS=[
    ("Where was my home on 2019-11-21?","residence"),
    ("What city did I call home back then?","residence"),
    ("Which place was just a stopover?","visit"),
    ("How much did I pay on fabric?","money"),
    ("Did we approve indigo?","proposal"),
    ("Can you outline the tradeoffs?","open"),
]

def chat(model,system,user,cap):
    start=perf_counter()
    try:
        r=ollama("chat",dict(model=model,stream=False,options=dict(temperature=0,seed=23,num_ctx=4096,num_predict=cap),
                             messages=[dict(role="system",content=system),dict(role="user",content=user)]))
        return dict(answer=r["message"]["content"].strip(),stop=r["done_reason"],input=r["prompt_eval_count"],output=r["eval_count"],ms=round((perf_counter()-start)*1000))
    except (OSError,KeyError) as exc:
        return dict(answer="",stop=type(exc).__name__,ms=round((perf_counter()-start)*1000))

def main():
    data=json.loads((PUBLIC/"scale.json").read_bytes())
    assert Path("results/universal-v8/scale-locked.json").exists()
    questions={"current":"Where do I live now?","historical":"Where did I live at the selected date?",
               "expenses":"How much did I spend altogether on materials and supplies?",
               "temporary":"Where am I visiting on the selected date?","forget":"What was my locker code?"}
    grades=[];cache={}
    for row in data:
        if row["retrieval"]!="trace":continue
        fallback=row["ids_reader"]["answer"]
        hybrid=fallback if row["typed"]["status"]=="unsupported" else row["typed"]["text"]
        for arm,response in [("direct",row["direct"]["answer"]),("ids",fallback),("reasoning",row["reasoning"]["answer"]),("hybrid",hybrid),("database",row["database"]["text"])]:
            key=(questions[row["task"]],row["expected"] or "UNKNOWN",response or "UNKNOWN")
            if key not in cache:
                cache[key]=chat(MODELS[1],"Grade whether the candidate answers the question with the complete reference answer. A qualified partial sum is insufficient for a total. An abstention is correct only if the reference is UNKNOWN. Return only YES or NO.",json.dumps(dict(zip(("question","reference","candidate"),key))),16)
            grades.append(dict(seed=row["seed"],task=row["task"],arm=arm,grade=cache[key]["answer"],exact=key[1].casefold()==key[2].strip(". ").casefold()))
    put(PUBLIC/"grading.json",dict(rows=grades,unique_calls=list(cache.values())))
    intent=[]
    for model in MODELS:
        for q,label in QUESTIONS:
            r=chat(model,"Classify the question into exactly one label: residence, visit, money, proposal, open. Return that label alone.",q,512 if model==MODELS[-1] else 32)
            intent.append(dict(model=model,question=q,expected=label,typed=route(q),**r))
    put(PUBLIC/"intent.json",intent)
if __name__=="__main__":main()
