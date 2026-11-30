"""Reopen a fictional database in fresh Python processes and switch models on the same bytes."""
import json
from pathlib import Path
import subprocess
import sys

from scripts.components_universal_v5 import OUT,MODELS
from scripts.run_memora import sha,write
from trace_mem.providers import ProviderConfig
from trace_mem.time_lab import setup,evaluate
from trace_mem.universal_v5 import NativeProvider


def worker(path,model,mode,task):
    provider=NativeProvider(ProviderConfig("ollama",model,1,context_tokens=4096,max_output_tokens=192,seed=23),
                            path.parent/(model.split(":")[0]+mode+task+".sqlite"))
    result=evaluate(path,{"task":task,"mode":mode},provider)
    print(json.dumps({k:v for k,v in result.items() if k not in ("included","timeline")}))


def main():
    if len(sys.argv)>1:
        worker(Path(sys.argv[1]),*sys.argv[2:])
        return
    root=OUT/"lab-pilot"
    root.mkdir(exist_ok=False)
    rows=[]
    for count,horizon,seed,task in ((12,"month",23,"current"),(100,"year",24,"expenses"),
                                  (1000,"5years",31,"historical"),(10000,"10years",38,"current")):
        folder=root/str(count)
        folder.mkdir()
        path=setup(folder,seed,count,horizon)
        digest=sha(path)
        for model,mode in [(MODELS[0],m) for m in ("standard","rag","trace")]+([(MODELS[1],"trace")] if count==10000 else []):
            result=json.loads(subprocess.check_output([sys.executable,"-m","scripts.lab_pilot_v5",str(path),model,mode,task]))
            if sha(path)!=digest:
                raise ValueError("Profile changed across process boundary")
            rows.append(dict(seed=seed,count=count,horizon=horizon,model=model,mode=mode,task=task,**result))
            write(OUT/"lab-pilot.json",rows)
            print(count,mode,model,result["passed"],flush=True)


if __name__=="__main__":
    main()
