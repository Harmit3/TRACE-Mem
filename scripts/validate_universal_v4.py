"""Compare fixed development acquisition fixtures using local Ollama only."""
import json
from pathlib import Path

from trace_mem.providers import ChatProvider, ProviderConfig
from trace_mem.universal_v4 import clauses, extract


def main():
    out = Path("results/universal-v4/components")
    out.mkdir(parents=True, exist_ok=False)
    fixtures = json.loads(Path("research/universal_v4/fixtures.json").read_bytes())
    summary = {}
    for name in ("rules", "qwen2.5:7b-instruct-q4_K_M", "llama3.2:3b"):
        provider = None if name == "rules" else ChatProvider(
            ProviderConfig("ollama", name, len(fixtures), max_output_tokens=160, context_tokens=2048),
            out / (name.split(":")[0] + ".sqlite"))
        hits = proposed = expected = failures = unsupported = 0
        for n, (message, labels) in enumerate(fixtures):
            spans = list(clauses(message, str(n), "user"))
            gold = {(s.start, label) for s, label in zip(spans, labels, strict=True) if label}
            rows, errors = extract(message, str(n), "user", provider)
            actual = {(s.start, label) for s, label in rows}
            hits += len(actual & gold)
            proposed += len(actual)
            expected += len(gold)
            failures += len(errors)
            unsupported += sum(s.text != message[s.start:s.end] for s, _ in rows)
        summary[name] = dict(hits=hits, proposed=proposed, expected=expected, failures=failures,
                             unsupported=unsupported, usage=provider.stats() if provider else {})
        print(name, hits, proposed, expected, failures, flush=True)
        (out / "summary.json").write_text(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
