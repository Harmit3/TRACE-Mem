# Session coverage under a fixed memory budget

On 45 previously examined weekly Memora questions, limiting hybrid retrieval to one turn per session recovered 10 additional nominated sessions. Those gains occurred on questions that already had some evidence. Session precision fell, and adding a session-level BM25 ranking recovered fewer nominations than diversity alone. We have kept both changes experimental.

| Selection | Nominated sessions found / 233 | Session recall | Session precision | Questions with any hit / 45 | Total packet bytes |
|---|---:|---:|---:|---:|---:|
| Turn BM25 | 57 | 24.5% | 57/305 (18.7%) | 25 | 51,063 |
| Turn BM25 + MiniLM | 95 | 40.8% | 95/288 (33.0%) | 29 | 52,907 |
| Same hybrid, one turn per session | 105 | 45.1% | 105/360 (29.2%) | 29 | 52,907 |
| Add session-level BM25 to diverse hybrid | 96 | 41.2% | 96/360 (26.7%) | 29 | 54,202 |

Every arm selected 360 turns total. The diverse hybrid improved the hit count on 10 questions, tied on 35, and lowered it on zero. Its micro recall gain was 4.29 percentage points (descriptive stratified question-bootstrap 95% interval +2.22 to +6.71). The three persona-level gains were 3/72, 3/84 and 4/77. Histories were reused within personas. Eleven questions had zero nominated sessions. They remain in the reported 45-question denominator. Coverage uses the benchmark's source nominations and cannot establish whether a specific turn supports a correct answer.

## Why 128 nominations were missed

After locking and scoring the experiment, we calculated an upper bound by allowing the scorer to pick the shortest eligible turn in each nominated session. This is an oracle analysis with access to labels, confined to scoring. All 233 nominations had a turn at or before the question cutoff. Of the 128 misses, **66 could never fit together** under the fixed packet limits, and **62 could fit but were missed by the ranking and selection policy**. The best possible total was 167. Even that ceiling credits a session for a turn that may carry none of the needed detail. Five of the 34 questions with attainable evidence got zero hits from the diverse hybrid.

The next useful reader comparison is whether the added sessions help a local model answer questions under matched input and generation budgets. The precision drop and five complete misses leave a reason to test both the added and displaced passages before changing the product.

## Reproduce

Use a clean checkout of geniesinc/Memora at the revision in the protocol and a locally cached all-MiniLM-L6-v2 encoder. These commands run from the TRACE-Mem root. Use a fresh run name on replay.

~~~powershell
python -m scripts.session_recall PATH_TO_MEMORA session-recall-local
python -m scripts.session_recall_ceiling PATH_TO_MEMORA session-recall-local
python -m pytest -q tests/test_session_recall.py
~~~

Protocol commit `5c542b1` preceded the first predictions. Benchmark and encoder revisions, per-persona counts and the SHA-256 prediction lock are in the aggregate. First run on Windows used Python 3.14, NumPy 2.4.2, CPU PyTorch 2.10.0 and Transformers 5.22.2. Local model loading took 17.22 seconds. Shared retrieval took 77.65 seconds across all arms, including encoding, with two Torch threads. No generative or verifier calls were made. Reader accuracy, downstream effects, generation tokens, and managed privacy enforcement were outside this experiment. Raw benchmark records, nominations and per-question predictions stay local. Scientific interpretation and publication decisions require human review.

[Frozen protocol](protocol.md) · [Measured aggregate](aggregate.json) · [Post-lock ceiling](ceiling.json)
