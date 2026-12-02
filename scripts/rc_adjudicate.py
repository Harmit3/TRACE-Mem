"""Create a blinded disagreement-only packet after validating both returned forms."""
import argparse
import hashlib
import json
from pathlib import Path
from scripts.rc_review import decisions, load, write


def prepare(folder, inputs, predictions, destination):
    steward = folder / "steward"
    lock = json.loads((steward / "lock.json").read_bytes())
    if inputs.name == predictions.name or lock != {
        p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in (inputs, predictions)
    }:
        raise ValueError("Inputs or predictions differ from the blinded run")
    questions = {(r["history"], r["question_id"]): r for r in load(inputs)}
    answers = {(r["history"], r["question_id"], r["arm"]): r["answer"] for r in load(predictions)}
    originals = {}
    mapping = load(steward / "mapping.jsonl")
    for r in mapping:
        key = (r["history"], r["question_id"])
        question = questions[key]
        originals[r["blind_id"]] = dict(blind_id=r["blind_id"], question=question["question"],
            authorized_context=question["authorized_context"], answer=answers[(*key, r["arm"])] )
    if len(originals) != len(mapping) or len(mapping) != len(answers):
        raise ValueError("Invalid blinding map")
    reviews = []
    for reviewer in ("review-a", "review-b"):
        path = folder / reviewer / "form.jsonl"
        decisions(path, set(originals))
        results = {}
        for row in load(path):
            bid = row["blind_id"]
            fixed = {k:v for k,v in row.items() if k not in ("reason", "semantic")}
            if fixed != originals[bid]:
                raise ValueError("Reviewer modified a locked field")
            results[bid] = dict(semantic=row["semantic"], reason=row["reason"])
        reviews.append(results)
    packet = [original | dict(review_a=reviews[0][bid], review_b=reviews[1][bid], semantic=None, reason=None)
              for bid, original in originals.items() if reviews[0][bid]["semantic"] != reviews[1][bid]["semantic"]]
    import secrets
    secrets.SystemRandom().shuffle(packet)
    write(destination, packet)
    return len(packet)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for arg in ("folder", "inputs", "predictions", "destination"):
        parser.add_argument(arg, type=Path)
    print(prepare(**vars(parser.parse_args())), "blinded disputes prepared")
