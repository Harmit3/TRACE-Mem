# Universal V4 development decision

**Keep the dual-layer candidate experimental.** Under the same reviewed permissions and reader limits, the source-only arm delivered one more nominated source and scored slightly higher. The combined arm surpassed the earlier structured system but missed the predeclared .289 failure-inclusive FAMA threshold. No benchmark result warrants changing the default Workspace memory engine.

## External development results

One previously studied weekly Memora persona, 151 sessions, 1,163 user turns, 15 questions and 79 nominated question–source pairs. The existing grant plan permitted 57 exact fields. Fourteen forgetting decisions restrict 15 case–source links. The Step 29 authorization checks passed before inference. Unreviewed raw turns remained quarantined. New acquisition operated on approved fields only. Nominations were opened by a separate scoring program after all 45 blind predictions were saved. Coverage counts a source ID match; it does not certify semantic completeness.

| Arm | Acquired / active / delivered pairs (of 79) | Scored | Abstained / invalid | Presence / absence checks | FAMA scored / failure-inclusive |
| --- | --- | --- | --- | --- | --- |
| Archived B2 structured | 9 / 7 / 7 | 14/15 | 10 / 1 | 0/37 · 22/22 | .000 / .000 |
| Archived transcript | — / — / 47 | 15/15 | 4 / 0 | 15/41 · 21/24 | .289 / .289 |
| Earlier Step 29 authorized | — / — / 56 | 14/15 | 5 / 1 | 9/37 · 20/20 | .198 / .184 |
| V4 authorized source only | 77 / 76 / 44 | 14/15 | 5 / 1 | 9/37 · 22/22 | .186 / .173 |
| V4 extracted clauses only | 58 / 58 / 33 | 15/15 | 9 / 0 | 1/41 · 24/24 | .067 / .067 |
| V4 combined | 77 / 76 / 43 | 14/15 | 6 / 1 | 8/37 · 22/22 | .180 / .168 |

The three new arms used the same BM25/MiniLM ranking, local Qwen Reader V2, context bounds, questions, seeds and judge. The transcript comparator had broader permissions. Its score cannot isolate the effect of ranking. Source-only is the permission-matched retrieval comparator. The Step 29 result also exceeds all three new arms. Source and combined each failed schema validation on question 15. The judge completed every eligible check. Zero scored omission failures do not prove comprehensive deletion or privacy. No independent annotations support an external fact-level precision estimate.

| Arm | Reader requests | Reader input / output tokens | Reader latency | Judge requests | Judge input / output tokens | Judge latency |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Source | 12 | 6,420 / 1,059 | 70.7 s | 55 | 8,973 / 458 | 42.7 s |
| Structured | 12 | 6,680 / 484 | 32.0 s | 61 | 7,530 / 518 | 50.1 s |
| Combined | 12 | 6,427 / 931 | 62.2 s | 55 | 8,134 / 461 | 42.9 s |

Latency is summed provider time. The deterministic extractor made zero benchmark calls, and no verifier was invoked. Three questions per arm required no reader generation. The scorer used the existing local Qwen adaptation with the pinned official arithmetic. Archived B2 and transcript scores were recalculated from hash-checked scored rows. The older extraction recovery helper rejected the current protocol file hash. The new runner verified the audited dataset revision and all 151 session checkpoint hashes against the Step 29 inventory and read the specified development questions directly. Frozen files were preserved.

## Acquisition and generalization

Eight fictional multi-clause messages supplied 13 labeled facts and three nonfacts. Rules proposed 12, all 12 correctly typed and verbatim grounded (precision 1.00, recall .923, F1 .960). They missed an ordinary object-location assertion. Qwen and Llama both completed eight local generation requests, all eight outputs per model failed the selection schema, and the fallback supplied the same 12 facts. Qwen used 949 input and 260 output tokens; Llama used 1,038 and 850. The tested request used a textual JSON contract plus response validation. It did not pass a native decoding schema to Ollama for this task. The deterministic candidate passed the fictional component gate; neither model candidate did. No post-hoc decoder rerun or threshold adjustment entered the comparison.

Exact selection offsets prevent invented excerpts. They cannot establish that an assigned type is correct, that an assertion is true or that an excerpt contains only one fact. Bounded chunks can cut clauses. Dates on the benchmark come from reviewed validity intervals. Arbitrary date resolution, conjunction splitting, unrestricted document ingestion and multi-source decomposition remain incomplete. Existing Reader V2 computes scoped subtotals for a limited set of questions. An omission or duplicate described by different source records can still distort a calculation.

The separate experimental SQLite store retains approved excerpts and derived offset ranges, supports explicit corrections and per-source current/history grants, and quarantines reads during unresolved restrictions. Its scope is a trusted local caller. The benchmark rebuilt an in-memory view from fixed reviewed grants. The preview does not import chat transcripts into this store. End-to-end autonomous acquisition, durable profile migration, and an event timeline for general users remain open.

The prior LongMemEval diagnostic found BM25 answers correct on 3/14, MiniLM on 2/14 and the diagnostic oracle on 6/14. A 2,000-request extraction ceiling left the managed comparison incomplete. Those reserves were not reopened. One Memora persona and a local judge do not establish generalization.

[Predeclared protocol](protocol.md) · [Independent evaluation plan](independent-plan.md) · [Original authorized comparison](../../docs/memora_step29.md) · [LongMemEval diagnostic](../../docs/longmemeval_step32.md)

## Reproduction

Use a checkout with the original private development inputs, Step 24/26/27/29 artifacts, pinned cached MiniLM and local Qwen. From the repository root, use a fresh output directory at `results/universal-v4`. The runners refuse to replace prior run directories. Preserve earlier outputs before a separate replication.

```powershell
python -m scripts.validate_universal_v4
python -m scripts.evaluate_universal_v4
python -m scripts.score_universal_v4
python -m scripts.browser_universal_v4
```

Public aggregates cover each arm and both model acquisition attempts. The local ledger retains detailed usage and errors. [Benchmark aggregates](aggregate.json) · [Component measurements](acquisition.json) · [Fictional practice screenshot](inspector.png)
