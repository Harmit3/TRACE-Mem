# Source-attributed event totals

Run the fictional demonstration from the repository root with Python 3.14.

~~~powershell
python -m scripts.event_quantity_pilot demo
python -m scripts.event_quantity_pilot query research/event_quantities/example.json
~~~

The demo counts two purchases. A correction changes lunch from $8.20 to $9.20, and the $4.30 coffee brings the total to $13.50. A repeat delivery of the lunch turn counts once. Removing the coffee turn while retaining the expected source list produces an insufficient-evidence result. Each output record gives its source session, turn, effective day, amount, and any superseded source references.

To query your own disposable example, copy the example JSON to an ignored location and pass its path to `query`. Set the inclusive date window and choose `food` (dollars) or `steps`. Supply only source turns you are authorized to use. The optional `expected_sources` list is a separate assertion that the listed sources account for the whole requested scope, including superseded turns. Do not construct it from retrieval results. Omitting it requests evidence only. An explicitly empty list attests that the scope is empty. The CLI reads one file, writes its answer to standard output, and performs no inference. It does not inherit the Workspace profile's access grants.

## Weekly Memora development results

On six previously examined questions, all 50 session–quantity pairs selected by the experimental rules matched a nomination. They covered 56.2% of the 89 nominations. Taking all numeric literals from eligible user turns recovered all 89 along with 19 additional distinct pairs. **None of the three methods produced an exact observed subtotal on any question.** The selector withheld every complete answer because these transcripts have no independently attested source list.

| Method | Matched / selected distinct pairs | Recall | Exact subtotals | Source records | Total packet bytes |
|---|---:|---:|---:|---:|---:|
| Literals in prior hybrid passages | 11/17 | 12.4% | 0/6 | 17 | 530 |
| Literals across eligible user history | 89/108 | 100% | 0/6 | 112 | 3,554 |
| Event selector across eligible user history | 50/50 | 56.2% | 0/6 | 50 | 1,586 |

The 3,000-byte cap applies per question. The passage arm reads only the previously locked top turns. The other two scan the whole available history. Precision and recall use distinct (session, value) pairs; summation operates on individual records. A nomination hit can still refer to a different purchase of the same amount. Selection and arithmetic took 0.45 seconds across all six questions and three arms in the first run, using zero model calls and zero generation tokens.

**Where the selector failed.** It recovered 45/68 food pairs and 5/21 step pairs. In a post-lock diagnostic of the 39 misses, 29 lacked a matching first-person phrase in the category-matched source turns. Another nine were excluded by the whole-turn uncertainty or question filter. One remained after those checks. This identifies a weakness in interpreting a statement inside a conversational turn. The arithmetic routine cannot recover a missing event.

**Scope.** The parser handles a limited English vocabulary, explicit ISO dates, yesterday, and corrections tied to a receipt or entry identifier. It cannot reliably resolve arbitrary paraphrases, multi-event passages, relative time, currencies, or multiple speakers in a sentence. Correct completeness declarations and source attribution remain caller responsibilities. These findings support keeping the capability experimental. The next candidate should test clause-level attribution on separately frozen conversations, including purchases described alongside questions, proposals and other people's expenses.

## Reproduce the comparison

Protocol freeze `7d1803c`; selector freeze `4ed5d74`. The three development personas and original packet hash are pinned. After the run, a numeric precision guard for unusually large inputs was added and replayed. Both runs produced byte-identical selections and subtotals. Use a new run name on each execution.

~~~powershell
python -m scripts.event_quantity_pilot pilot PATH_TO_MEMORA results/session-recall-dec08/predictions.json event-local
python -m pytest -q tests/test_event_quantities.py
~~~

[Protocol](protocol.md) · [Aggregate measurements and locks](aggregate.json) · [Earlier passage and reader diagnostic](../attributed_evidence/findings.md)
