"""Three bounded fictional component probes per installed model. No remote providers."""
from datetime import date
import json
from pathlib import Path
from urllib.request import Request,build_opener,ProxyHandler
from scripts.compare_local_verifiers import local_json
from scripts.evaluate_universal_v5 import resource_sample
from scripts.run_memora import write
from trace_mem.memory import Fact,Source
from trace_mem.reader_v6 import synthesize
from trace_mem.universal_v5 import NativeProvider
from trace_mem.providers import ProviderConfig,ProviderError

MODELS=("qwen2.5:7b-instruct-q4_K_M","llama3.2:3b","qwen3:4b")


def main():
    folder=Path("results/universal-v6/models")
    folder.mkdir(parents=True,exist_ok=True)
    tags={r["name"]:r for r in local_json("/api/tags")["models"]}
    summary={}
    for model in MODELS:
        info=json.load(build_opener(ProxyHandler({})).open(Request("http://127.0.0.1:11434/api/show",
            json.dumps({"model":model}).encode(),{"Content-Type":"application/json"})))
        p=NativeProvider(ProviderConfig("ollama",model,3,max_output_tokens=192,context_tokens=4096,seed=23),
                         folder/(model.split(":")[0]+".sqlite"),audit=True)
        cases={}
        for label,question,expected in (
            ("coarse","Choose the stated occurrence, copying exactly its text: I paid 6 euros. Perhaps I will travel. /no_think","I paid 6 euros."),
            ("reason","A receipt has three maps at 7 dollars each and a refund of 2 dollars. Give the net amount as digits only. /no_think","19")):
            p.schema={"type":"object","properties":{"value":{"type":"string"}},"required":["value"],"additionalProperties":False}
            try:
                def validate(raw):
                    obj=json.loads(raw)
                    if not isinstance(obj,dict) or set(obj)!={"value"} or not isinstance(obj["value"],str):
                        raise ValueError("Invalid object")
                raw=p.generate("v6-component","Answer in the supplied schema.",question,validate)
                cases[label]=dict(valid=True,correct=json.loads(raw)["value"].strip()==expected)
            except ProviderError as exc:
                cases[label]=dict(valid=False,correct=False,reason=str(exc))
        day=date(2025,1,1)
        fact=Fact("1","practice","user","The new binder is blue; the older one was red.",Source(day,"s1"),day)
        try:
            result=synthesize(p,"What color is the new binder? /no_think",[fact],day)
            cases["concise"]=dict(valid=True,correct=(result.text or "").strip().lower()=="blue",cited=bool(result.citations))
        except ProviderError as exc:
            cases["concise"]=dict(valid=False,correct=False,reason=str(exc))
        license_text=info.get("license","").strip().splitlines()
        summary[model]=dict(digest=tags[model]["digest"],bytes=tags[model]["size"],details=info["details"],
                            license_header=license_text[:3],usage=p.stats(),cases=cases,after=resource_sample(),
                            resident=[{k:r.get(k) for k in ("name","size_vram","context_length")} for r in local_json("/api/ps")["models"]])
        write(folder/"summary.json",summary)
        print(model,cases,flush=True)


if __name__=="__main__":
    main()
