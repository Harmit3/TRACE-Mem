"""One bounded weekly development replay. All raw predictions stay in ignored results."""
import json
from dataclasses import replace
from pathlib import Path

from scripts.compare_local_verifiers import QWEN, SETTINGS, local_json
from scripts.longmemeval_blind import bm25, semantic
from scripts.extract_memora_full import input_history
from scripts.replay_memora_full import ENTITY, questions as load_questions
from trace_mem.data.memora import replay
from scripts.run_authorized_evidence import DESIGN, fields_from_review, safety
from scripts.run_memora import sha, write
from scripts.run_memora_failure_isolation import PRIOR
from scripts.updateset_v2_pilot import QWEN_DIGEST
from trace_mem.features_v3 import CachedMiniLM
from trace_mem.memory import Fact, Source
from trace_mem.providers import ChatProvider, ProviderConfig, ProviderError
from trace_mem.reader_v2 import BUDGETS, profile, read
from trace_mem.retrieval_diagnostic import trim
from trace_mem.universal_v4 import extract

OUT = Path("results/universal-v4")
REPO = Path("third_party/Memora")
ARMS = ("source", "structured", "dual")


def acquire(fields):
    sources, claims = [], []
    for field in fields:
        fact = Fact(field.identity, ENTITY, "excerpt", field.text, Source(field.observed, field.source),
                    field.start, field.end)
        sources.append(fact)
        selections, _ = extract(field.text, field.source, "user")
        for span, kind in selections:
            claims.append(replace(fact, fact_id=f"{field.identity}:{span.start}", predicate=kind, value=span.text))
    return sources, claims


def ranked(query, facts, embed):
    scores = {}
    for ordering in (bm25(query, facts), semantic(query, facts, embed)):
        for i, fact in enumerate(ordering, 1):
            scores[fact] = scores.get(fact, 0) + 1 / (60 + i)
    # One representation per authorized field prevents double counting its expense.
    parents = set()
    for fact in sorted(scores, key=lambda f: (-scores[f], f.fact_id)):
        parent = fact.fact_id.rsplit(":", 1)[0] if fact.predicate != "excerpt" else fact.fact_id
        if parent not in parents:
            parents.add(parent)
            yield fact


def run():
    import torch
    prior = Path("results/memora-step24-final")
    if sha(prior / "predictions.json") != PRIOR:
        raise ValueError("Unexpected development inputs")
    grant = Path("results/memora-step29-grants/span-plan-v1.json")
    design, history, revision = input_history(REPO)
    archived = json.loads(Path("results/memora-step29/freeze.json").read_bytes())
    if archived["memora_revision"] != revision:
        raise ValueError("Unexpected development revision")
    for name, digest in archived["session_hashes"].items():
        if sha(prior / "sessions" / name) != digest:
            raise ValueError("Development checkpoint mismatch")
    events = tuple(replay(history))
    questions = load_questions(history / f"evaluation_questions_{history.name}.json", design["question_indices"])
    if len({e.session_id for e in events}) != 151 or len(archived["session_hashes"]) != 151 or len(questions) != 15:
        raise ValueError("Unexpected development scope")
    by_source = {f"{e.session_id}/{e.turn}": e for e in events if e.role == "user"}
    fields, *policy = fields_from_review(json.loads(DESIGN.read_bytes()),
        Path("results/memora-step27/review-annotations-v1.json"), Path("results/memora-step27/review.json"), grant, by_source)
    cutoff, = {q.observed_on for q in questions}
    audit = safety(fields, *policy, sha(grant), cutoff)
    if (set(audit["cases"]) != set(range(1, 19)) or not all(audit["cases"].values())
            or not all(audit["checks"].values()) or audit["restricted_span_leaks"]):
        raise ValueError("Source authorization checks failed")
    if {r["name"]: r["digest"] for r in local_json("/api/tags")["models"]}.get(QWEN) != QWEN_DIGEST:
        raise ValueError("Pinned development reader unavailable")
    torch.set_num_threads(4)
    encoder = CachedMiniLM()
    vectors = {}
    def embed(texts):
        missing = list(dict.fromkeys(t for t in texts if t not in vectors))
        for i in range(0, len(missing), 16):
            batch = missing[i:i+16]
            vectors.update(zip(batch, encoder(batch), strict=True))
        return [vectors[t] for t in texts]
    sources, claims = acquire(fields)
    for arm, pool in zip(ARMS, (sources, claims, sources + claims), strict=True):
        out = OUT / arm
        out.mkdir(exist_ok=False)
        write(out / "safety.json", {"passes": True, "audit": audit})
        providers = {m: ChatProvider(ProviderConfig("ollama", QWEN, 15, **(SETTINGS | {"max_output_tokens": n})),
                                    out / (m + ".sqlite")) for m,n in BUDGETS.items()}
        rows, traces = [], []
        for n, q in enumerate(questions, 1):
            active = [f for f in pool if f.visible_on(q.as_of) and f.source.observed_on <= q.as_of]
            evidence = trim(q, ranked(q.text, active, embed), 3000, 8)
            mode = profile(q.text, q.task)
            answer = error = None
            try:
                answer = read(providers[mode], q.text, evidence, as_of=q.as_of, mode=mode).answer.text
            except ProviderError as exc:
                error = str(exc)
            rows.append(dict(number=n, question_id=q.identifier, answer=answer, error=error,
                             task=q.task, context_facts=len(evidence), mode=arm))
            traces.append({key: sorted({f.source.reference for f in values}) for key, values in
                          (("acquired",pool),("active",active),("retrieved",evidence))})
        write(out / "predictions.json", rows)
        write(out / "trace.json", traces)
        write(out / "usage.json", {m:p.stats() for m,p in providers.items()})
        print(arm, "complete", flush=True)


if __name__ == "__main__":
    run()
