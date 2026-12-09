# Which quantities reached the reader?

On six previously examined weekly Memora reasoning questions, the eligible user transcripts contained a literal match for all 89 annotated question–session–quantity pairs. The plain hybrid packets contained 11 and the diverse packets contained 10. Neither method delivered all the annotated pairs for a single question. Counting only a matching session gave the diverse method credit for 29 pairs, versus 24 for plain hybrid. The session metric therefore ranked the methods in the opposite order from literal coverage on these six questions. Repeated amounts can refer to different events, so literal matches may overstate usable evidence.

A separate engineering control used two or three eligible source turns per question to ask local Qwen for a sum. All 6 raw-text responses were numeric and all 6 sums were incorrect. With the same quantities explicitly extracted into fields, 3/6 sums were correct. With one required record withheld, Qwen answered UNKNOWN on 3/6 and supplied a number on the other three. These controls measure arithmetic and abstention on constructed tasks. They do not establish how Qwen would score with perfect evidence on the original six questions.

Across the broader 18-question locked answer study, 15 questions had at least one nominated session. Each hybrid retrieved at least one nominated session on 12/15 and all nominated sessions on 0/15. A nomination can cover several turns. Whether a reader had sufficient evidence for each of the other twelve questions still requires passage-level assessment.

The next experiment should compare source-attributed event retrieval and exact decimal summation against the frozen reader with matched access and input budgets. Test duplicate mentions, corrections, unrelated amounts, category boundaries, and withheld evidence before using the method in Workspace.

## Reproduction

The protocol was committed at `346c531` before the run. Use the pinned development checkout and the locked session-recall packet file. Supply a fresh run name. The script writes private answers and provider ledgers under ignored results. The aggregate contains measured latency, tokens, model digest and locks. The 18 local calls recorded zero inference failures and zero USD.

~~~powershell
python -m scripts.attributed_evidence PATH_TO_MEMORA results/session-recall-dec08/predictions.json evidence-replay
python -m pytest -q tests/test_attributed_evidence.py
~~~

[Frozen protocol](protocol.md) · [Recorded aggregate](verified-aggregate.json)
