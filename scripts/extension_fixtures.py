"""Materialize fictional development inputs and separate exact scoring keys before running models."""
import json
from pathlib import Path
import random

def put(p,data):
    p.parent.mkdir(exist_ok=True,parents=True)
    p.write_text(json.dumps(data,ensure_ascii=True,indent=2),encoding="utf8")


def create(out):
    rng=random.Random(56931)
    names=["Alder","Beryl","Cobalt","Dune","Elm","Flint","Grove","Halo","Iris","Juniper","Kite","Larch","Moss","Nettle","Opal","Pearl","Quartz","Reed","Sable","Thyme"]
    slots=[("venue","Workshop meetings took place in {}.","Our new meeting room is {}.","Which room hosts the workshop now?","Which room originally hosted the workshop?"),
           ("limit","The lab allocated {} units.","The approved allowance rose to {} units.","How many units are authorized now?","How many units did the lab first allocate?"),
           ("tool","The crew edited its plans with {}.","The approved replacement editor is {}.","Which editor does the crew currently use?","Which editor did the crew first use?"),
           ("route","Deliveries originally followed route {}.","The current route designation is {}.","What route do deliveries use now?","What route did deliveries originally use?"),
           ("event","Our first review day was {}.","We rescheduled the review to {}.","What is the revised review day?","What was the previous review day?")]
    for i,name in enumerate(names,1):
        kind,first,second,now,then=slots[(i-1)%len(slots)]
        x,y=rng.sample(range(110,980),2)
        if kind=="event":
            a,b=rng.sample(["Monday","Tuesday","Wednesday","Thursday","Friday"],2)
        elif kind=="limit":
            a,b=str(x),str(y)
        else:
            a,b=f"{name}-{x}",f"{name}-{y}"
        previous=i%3==0
        entries=[[kind,"2024-01-01",first.format(a)], [kind,"2025-01-01",second.format(b)],
                 ["detail","2024-01-02",f"The {name} rehearsal included {rng.randrange(2,10)} visitors."]]
        put(out/f"G{i:02}.json",dict(entries=entries,questions=[then if previous else now]))
        put(out/"keys"/f"G{i:02}.json",[[a if previous else b]])
