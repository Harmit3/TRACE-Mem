"""Verify the surviving owner practice sources across three real V5 reader switches."""
import asyncio
from datetime import date
import json
from trace_mem.shared_bridge import local_answer
from trace_mem.providers import ProviderError
from scripts.extension_pilot import OUT, MODELS, serving, client, call
from scripts.extension_fixtures import put


async def main():
    path=OUT/"profiles/owner"
    fixture=json.loads((OUT/"fixtures/owner.json").read_bytes())
    label=fixture["entries"][0][0]
    results=[]
    with serving(path) as store:
        async with client(path,"codex") as session:
            baseline=await call(session,"history",{"label":label})
            assert baseline
            for model in MODELS:
                try:
                    result=local_answer(store,dict(model=model,question=fixture["questions"][0],label=label,date=str(date.today())))
                    results.append(dict(model=model,selected=len(result["citations"]),usage=result["usage"]))
                except ProviderError as err:
                    results.append(dict(model=model,error=str(err)))
                assert await call(session,"history",{"label":label})==baseline
                assert not await call(session,"search",{"query":"Japan"})
    put(OUT/"switch.json",results)
    print(results)

if __name__=="__main__":
    asyncio.run(main())
