"""One bounded weekly development replay. All raw predictions stay in ignored results."""
import json
from pathlib import Path

from scripts.compare_local_verifiers import QWEN, local_json
from scripts.extract_memora_full import input_history
from scripts.replay_memora_full import questions as load_questions
from trace_mem.data.memora import replay
from scripts.run_authorized_evidence import DESIGN, fields_from_review, safety
from scripts.run_memora import sha
from scripts.run_memora_failure_isolation import PRIOR
from scripts.updateset_v2_pilot import QWEN_DIGEST
from trace_mem.features_v3 import CachedMiniLM
from trace_mem.memory import Fact, Source

REPO = Path('third_party/Memora')

def authorized_inputs():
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
    return fields, questions, audit, embed, sha(grant)
