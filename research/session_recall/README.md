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

## Did better coverage help the local model answer?

We froze a follow-up at `3ff4658` after the retrieval experiment. It used the first two questions per task and persona, 18 pairs total. Question selection used fixed indices. Every arm read the previously locked packet under identical Qwen settings. Two separate retrieval executions produced the same SHA-256 over all selections.

| Local Qwen reader | Mean FAMA / 100 | Presence checks | Absence checks | Exact UNKNOWN | Reader failures | Actual input / output tokens | Cumulative provider seconds |
|---|---:|---:|---:|---:|---:|---:|---:|
| Plain hybrid | 6.93 | 7/64 | 29/36 | 3/18 | 2/18 | 7,773 / 1,186 | 93.30 |
| Diverse hybrid | 8.06 | 8/64 | 31/36 | 3/18 | 1/18 | 7,815 / 1,167 | 80.51 |

Diversity improved 2 question scores, tied 15, and worsened 1. The 1.13-point mean difference includes failed answers at zero. All three invalid reader attempts consumed their full 256 output tokens. Identical token budgets yielded different realized usage. The same local model judged both arms after the answer lock, with 141 physical calls, 23 cache hits, 23,437 input tokens, 1,222 output tokens, 108.33 seconds of provider time, and zero judge failures. The primary retrieval diagnostic used zero generation calls; the follow-up used 36 reader calls. Each provider ledger recorded zero USD.

The precision drop, five retrieval misses on questions with attainable evidence, and low answer scores leave the release reader unchanged. A follow-up should isolate whether the nominated turns contain the answer and whether the reader can use that evidence when supplied. The same-model judge and reused development histories limit interpretation.

## Reproduce

Use a clean checkout of geniesinc/Memora at the revision in the protocol and a locally cached all-MiniLM-L6-v2 encoder. These commands run from the TRACE-Mem root. Use a fresh run name on replay.

~~~powershell
python -m scripts.session_recall PATH_TO_MEMORA session-recall-local
python -m scripts.session_recall_ceiling PATH_TO_MEMORA session-recall-local
python -m scripts.session_recall_reader PATH_TO_MEMORA session-recall-local session-reader-local
python -m pytest -q tests/test_session_recall.py
~~~

Protocol commit `5c542b1` preceded the first predictions. Benchmark and encoder revisions, per-persona counts and the SHA-256 prediction lock are in the aggregate. First run on Windows used Python 3.14, NumPy 2.4.2, CPU PyTorch 2.10.0 and Transformers 5.22.2. Local model loading took 17.22 seconds. Shared retrieval took 77.65 seconds across all arms, including encoding, with two Torch threads. No generative or verifier calls were made. Reader accuracy, downstream effects, generation tokens, and managed privacy enforcement were outside this experiment. Raw benchmark records, nominations and per-question predictions stay local. Scientific interpretation and publication decisions require human review.

[Frozen retrieval protocol](protocol.md) · [Retrieval measurements](aggregate.json) · [Post-lock ceiling](ceiling.json) · [Frozen reader protocol](reader_protocol.md) · [Reader measurements](reader.json)
