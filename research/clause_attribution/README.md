# Attributing amounts inside mixed conversational turns

The previous selector treated a whole message as one event. A question about dinner could suppress an earlier sentence recording a purchase. A first-person phrase could also make someone else's amount look like the user's. This experiment compared that selector with two candidates using smaller pieces of the same messages. The first candidate split at sentence boundaries and selected conjunctions, suppressed quoted and reported speech, and reused the existing first-person rules. The second added vocabulary for activity reports and trackers. Both retained character offsets, source IDs, cutoff dates, correction history and the 3,000-byte packet cap.

| Candidate | Exact selections on 16 constructed cases | False inclusions / omissions | Weekly nominated pairs found / selected | Weekly recall | Exact weekly subtotals |
|---|---:|---:|---:|---:|---:|
| Entire message | 2 | 5 / 11 | 50 / 50 | 56.2% | 0/6 |
| Clause rules with original vocabulary | 14 | 0 / 2 | 52 / 52 | 58.4% | 0/6 |
| Clause rules with expanded vocabulary | 16 | 0 / 0 | 53 / 53 | 59.6% | 0/6 |

The 16 constructed cases were authored by the implementer. They exercise the intended behavior and do not estimate accuracy on an unseen population. The weekly experiment reuses six previously examined questions across three development personas. A session–quantity match can refer to another event of the same value. Source spans increase the bytes used across the six weekly packets from 1,586 to 1,967 in the expanded arm. The shared prediction run took 6.38 seconds with zero model calls.

Across the expanded arm's 36 missed nominations, a post-lock inspection found 28 with a literal quantity and category in an eligible clause but no recognized attribution phrase. Seven survived that phrase check and one had no remaining matching literal after segmentation and masking. Whole-sentence reporting guards can discard a true event. Quotes spanning turns, actor resolution across sentences, and compound events remain open. The experiment supplies evidence about selection, with no new certification of complete totals.

The next bounded comparison should take the high-recall literal candidates from PR #77 and classify each event's owner and status using local conversational context. Compare that classifier against the frozen rules under the same source access, keep answer keys outside inference, and measure incorrect inclusions as well as recovered events. On the earlier full-history baseline all 89 nominations occurred among 108 selected session–quantity pairs, leaving a small enough candidate set to try this approach locally.

## Reproduce

Protocol and fixtures were frozen at `9f3eae6`, and both candidate implementations at `6b02463`. Use the clean Apache-2.0 Memora checkout pinned in the aggregate. A run writes predictions under ignored results and checks their hash before opening scoring annotations. No source transcripts or model caches are distributed here.

~~~powershell
python -m scripts.clause_attribution_pilot PATH_TO_MEMORA clause-local
python -m pytest -q tests/test_clause_attribution.py tests/test_event_quantities.py
~~~

[Protocol](protocol.md) · [Aggregate measurements](aggregate.json) · [Previous study](../event_quantities/README.md)
