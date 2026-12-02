# Universal V8 · Reader failure isolation

**Decision. Preserve V5 as the Memora reader. Keep V8 in the research harness.** Deterministic lookup recovered dated facts on a narrow grammar. The same logic with conventional RAG matched its answer accuracy, and a conventional SQL baseline scored higher across the four simulated histories. None of the 37 external development questions qualified for the deterministic route.

## Controlled large-history results

The previous 10,000-, 50,000- and two 100,000-message histories were opened read-only. All 60 direct predictions and all 60 retrieval-hit counts reproduced V7. The following comparisons freeze permissions, as-of dates, candidate limits and evidence. The original synthetic generator supplies trusted simulated validity intervals. That experiment does not test extracting time intervals from arbitrary text.

| Retrieval, 20 questions each | Relevant occurrences delivered / 21 | Frozen direct exact | Typed exact |
|---|---:|---:|---:|
| Recent history | 8 | 7 | 8 |
| Conventional FTS5 RAG | 20 | 5 | 16 |
| Expanded FTS5 retrieval | 21 | 5 | 16 |

On the identical expanded-retrieval packets, V5 evidence IDs scored **4/20 exact**, V7 bounded reasoning **4/20**, and the V8 hybrid **16/20**. V8 returned all four current residences, all four historical residences and all four temporary locations. It correctly abstained on all four forgotten-item questions. It returned four explicitly qualified expense subtotals. A top-k sample cannot establish completeness. Each subtotal received zero on the frozen complete-answer metric. The four unsupported queries had no records for the V5 fallback and consumed zero model calls. All three retrieval arms tested on the same questions, so their scores must not be pooled as independent observations. [Per-case answers](scale.json) · [Replay verification](summary.json)

| Reader on expanded retrieval | Uncached calls | Input / output tokens | Cumulative measured time |
|---|---:|---:|---:|
| Qwen concise direct | 20 | 6,231 / 42 | 4.737 s |
| V5 evidence IDs | 16 | 4,221 / 140 | 16.277 s |
| V7 bounded reasoning | 16 | 7,027 / 83 | 13.134 s |
| Typed decisions including live source checks | 0 | 0 / 0 | 0.021 s |

These times describe the reader on this machine. They exclude initial history ingestion and retrieval. Backend loading, caching and concurrent jobs affect the wall times.

### Why answers failed

- **Missing or incomplete evidence.** Recent history delivered 8/21 nominated occurrences. Expanded retrieval delivered 21/21, yet the direct reader abstained on 19 questions. Four abstentions were appropriate forgotten-item responses. The remaining fifteen missed the frozen answer. Replaying the exact inputs ruled out a transient failure.
- **Historical interpretation.** Direct and V5 IDs both abstained on every historical residence question. On one fixed history, changing only the instructions to bind the selected date to the as-of date and explain the task produced “I live in Willow.” Switching JSON to lines by itself did nothing. The revised prompt changes several instructions, so it does not isolate one causal phrase. Removing distractors after blind lock gave the direct reader 2/4 historical answers and 4/4 temporary visits. [Controlled interventions](interventions.json) · [Post-lock oracle probes](controls.json)
- **Arithmetic.** Even with oracle-only receipts, the direct reader returned UNKNOWN on all four expense questions. The revised instructions and simpler rendering also failed on the tested expense case. V5 returned receipts without computing a total. Decimal aggregation answered the scoped arithmetic, but knowing that enough receipts were retrieved requires a separate completeness guarantee.
- **Reference scope.** The 50,000-message question asks about materials and supplies. Its frozen key is $58 and includes a $20 repair. The two requested categories add to $38. Full authorized-scope V8 and conventional SQL independently returned $38. Both scored **19/20** on the frozen keys. SQL uses the same normalization grammar, then filters and aggregates in a separate relational implementation. This baseline covers the recognized grammar only. Oracle V8 also scored 19/20. Gold-selected oracle access has no operational role.
- **Formatting, unsupported claims and abstentions.** V5 returned a complete sentence for all four current residences and all four visits. Exact scoring missed those eight semantically supported responses. Its expense excerpts supplied no total. Bounded reasoning returned two correct visit names followed by a conflicting UNKNOWN. Direct generation's failures were abstentions. On these fixed packets the typed lookup emitted no wrong city, invented expense or unsupported claim of ledger completeness. This observation is limited to the measured cases.

### Semantic review and short controls

A separate Llama grader received the question, reference and candidate after lock, with arm identity withheld. It made 45 distinct calls consuming 4,362 input and 90 output tokens and 13.261 seconds. It approved 15 nonexact direct answers and rejected 11 exact hybrid answers. Its verdicts are unsuitable as the primary semantic metric. The case-level interpretation above is the implementing agent's review. Independent human adjudication remains outstanding. [Grader outputs](grading.json)

Separately, Llama authored two new short diaries without receiving reference answers or the router grammar. On the apartment diary V8 abstained on natural phrasing, while Qwen correctly described the apartment. On the purchase-and-refund diary both abstained. No purchase amount was specified. Unit fixtures add dated amendments, two separate equal-price receipts, duplicate source references, a decimal refund, mixed currencies, uncertain approval, forged references and revocation. These are development checks, not independent human-authored validation. [Short histories](short.json)

Six fresh intent questions tested exactly the same labels on each model. Qwen was exact on 4/6, Llama on 3/6, DeepSeek on 1/6, and the deterministic router on 4/6. The router missed two paraphrases. DeepSeek generated three length stops at its 512-token cap and two noncanonical explanatory outputs. Its six requests used 217 input and 2,563 output tokens versus Qwen's 277/14 and Llama's 345/37 at a 32-token cap. No model classifier controls access. [Intent outcomes, latency and settings](intent.json)

## External development and authorization

| Measure | Strongest relevant frozen comparator | V7 reasoning | V8 hybrid |
|---|---:|---:|---:|
| Memora FAMA, 15 | .4067 V5 | .3122 | .4067 |
| LongMemEval transcript correct, 14 | 7 BM25 | 4 | 4 |
| LoCoMo QA, 8 | .078 BM25 | .0159 | .0147 |

All 37 routes were unsupported. The runner verified frozen input hashes and ordered source references, replayed corresponding locked V5 predictions including abstentions and failures, then reused their scores after checking prediction identity. Consequently the external figures are comparator replays, with zero new external reader calls. They provide direct evidence of the router's coverage gap. [Route decisions and comparator costs](external.json)

Managed LongMemEval remained **0/14** in a separate rescored run. Thirteen cases had no authorized fields. One made a V5 request using 235 input and six output tokens. All abstained. The owner-reviewed per-site/per-project version-grant batch remains a scalable permission mechanism. Grants were preserved independently of labels, references and retrieval rankings. Stale or revoked versions cannot qualify for typed inference when resolved against the current store. No untouched reserve was opened. [Managed replay](managed.json)

## Implementation, safety and integration

V8 uses effective intervals, observation timestamps, source identity and a current authorization resolver. Direct answers expose a bounded typed value and source IDs. The reviewed-record adapter derives an explicit effective date from text and otherwise uses the source observation date. The existing temporal store records explicit approved replacements. The money reader uses decimal amounts, same-currency checks, receipt identity and refunds. Unresolved corrections and unsupported purchases can force abstention. Completeness is a trusted caller assertion about a bounded authorized scope. Multiple descriptions of the same transaction with different source identities still require reconciliation.

An instruction embedded alongside a residence statement failed closed while the clean control returned its value. The fallback wrapper rejects invented citation IDs and rechecks source authorization after inference. This does not prove that an authorized citation entails the answer, that an ambiguous value was interpreted correctly, or that arbitrary text is safe for an LLM. The V7 injection failure remains a deployment blocker. V8 has no new application mode or external action interface.

With a temporary Codex configuration, the practice server exposed only memory_recall and assigned approval specifically to that tool. General sandbox and approval settings were preserved. Llama issued one real read and answered **cayenne** from the returned record. Qwen completed a turn without a tool call or final answer. This resolves the technical approval obstacle for one tested combination. Reliability across agents remains unestablished. Hosted website testing stayed deferred. [Sanitized Codex results](codex.json) · [Codex configuration reference](https://developers.openai.com/codex/config-reference)

## Verification and reproduction

The full suite passed 215 tests and 36 subtests with one dependency deprecation warning. MCP, extension fixtures, Workspace and Memory Laboratory regressions passed. The archived reproduction matched 27,000 history rows, 2,300 family rows, 230 summaries and 184 paired intervals. Manuscript numerical checks passed. All inference used the existing local Ollama models. V7 artifacts were preserved. The initial new correction test omitted the required predicate argument of the existing temporal API. The test was corrected before the final run.

From the repository root with the V6/V7 development assets present:

```powershell
python -m scripts.external_v8
python -m scripts.managed_v8
python -m scripts.scale_v8
python -m scripts.controls_v8
python -m scripts.grade_v8
python -m scripts.diagnose_v8
python -m scripts.verify_v8
python -m pytest -q
.\results\step45\venv\Scripts\python.exe scripts/test_mcp_integration.py
.\results\step45\venv\Scripts\python.exe -m scripts.site_codex llama3.2:3b v8
python -m scripts.verify_manuscript
python reproducibility/reproduce.py --figures --output results/universal-v8/reproduced
```

Scale replay reads existing frozen V7 SQLite histories and checkpoints private working files under results/universal-v8. Scoring categories and nominated reference evidence are used only after blind predictions are locked. The fictional SQL control uses normalizers shared with V8. The raw-text readers receive neither generator event types nor expected answers. See the [pre-inference protocol](protocol.md).

**Scientific recommendation.** Narrow the research claim to source-authorized temporal lookup and audited arithmetic. A conventional database matched the strongest result here. Independent, blinded evaluation is justified for that narrower claim, with separately authored natural histories, explicit ledger boundaries and human semantic adjudication. Extending the grammar against these same cases would offer little evidence of general conversational reasoning.
