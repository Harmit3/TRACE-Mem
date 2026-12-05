"""Frozen-study invariants independent of cached repositories or live inference."""
from scripts.change_budget import allocations, summarize
from scripts.change_localization import metrics


def test_partial_file_coverage_counts_all_targets():
    m = metrics(["a", "b", "c", "d"], {"b","d"})
    assert m == {"top1":0, "hit3":1, "recall3":0.5, "mrr":0.5}


def test_matched_nonoracle_selection_is_label_invariant():
    rows = [dict(base=i%2, second=int(i%3 == 0), disagreement=i%5, margin=i/100,
                 input=4, output=1, seconds=.1, selected="file") for i in range(36)]
    flipped = [dict(r, base=1-r["base"], second=1-r["second"]) for r in rows]
    before, after = allocations(rows), allocations(flipped)
    for name in ("earliest","random","disagreement","low_margin"):
        ids = before[name]
        assert len(set(ids)) == 12 and ids == after[name]
        summary = summarize(rows, ids)
        assert summary["correct"] == sum(r["base"] for r in rows) + summary["gains"] - summary["harms"]
        assert summary["input"] == 48 and summary["output"] == 12
