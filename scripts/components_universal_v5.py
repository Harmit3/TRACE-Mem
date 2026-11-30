from collections import Counter
import json
from pathlib import Path

from scripts.run_memora import write
from trace_mem.providers import ProviderConfig
from trace_mem.universal_v4 import clauses, extract
from trace_mem.universal_v5 import NativeProvider, acquire

OUT = Path("results/universal-v5")
MODELS = ("qwen2.5:7b-instruct-q4_K_M", "llama3.2:3b")


def main():
    folder = OUT / "components"
    folder.mkdir(parents=True, exist_ok=False)
    original = [("user", text, labels) for text,labels in json.loads(Path("research/universal_v4/fixtures.json").read_bytes())]
    fresh = json.loads(Path("research/universal_v5/fresh.json").read_bytes())
    report = {}
    for model in MODELS:
        config = ProviderConfig("ollama", model, 32, max_output_tokens=160, context_tokens=2048)
        for split, cases in (("replay", original), ("original",original), ("fresh",fresh)):
            provider = NativeProvider(config, folder / (model.split(":")[0] + "-" + split + ".sqlite"),audit=True)
            counts, reasons = Counter(), Counter()
            for n,(speaker,text,labels) in enumerate(cases):
                spans = list(clauses(text,str(n),speaker))
                gold = {(s.start,k) for s,k in zip(spans,labels,strict=True) if k}
                if split == "replay":
                    _, failures = extract(text,str(n),speaker,provider)
                    if failures:
                        reasons[provider.reason] += 1
                    continue
                rows, fallback, failures = acquire(text,str(n),speaker,provider)
                reasons.update(failures)
                pred = {(s.start,k) for s,k in rows}
                combined = pred | {(s.start,k) for s,k in fallback}
                counts.update(hits=len(pred & gold), proposed=len(pred), expected=len(gold),
                              fallback_hits=len(combined & gold), fallback_proposed=len(combined),
                              unsupported=sum(s.text!=text[s.start:s.end] or s.speaker!=speaker for s,k in rows),
                              empty=int(not rows and not failures))
            report.setdefault(model,{})[split] = {"counts":dict(counts),"reasons":dict(reasons),"usage":provider.stats()}
            write(folder / "summary.json", report)
            print(model,split,dict(counts),dict(reasons),flush=True)


if __name__ == "__main__":
    main()
