# What limited the weekly Memora answers?

Changing the reader alone yielded **zero FAMA on all six development questions**, for both V5 and generative RAG. Combining lexical and semantic retrieval with same-session neighbors gave partial credit on both recommendation questions. All seven configurations scored zero on both remembering and both reasoning questions. In this pilot, access to useful evidence mattered; the measurements do not identify a single explanation for the earlier seven-persona result.

## Paired observations

One previously examined weekly software_engineer history, two disjoint groups of three questions, one question of each type per group. FAMA is on a 0–100 scale below. Presence and absence columns count individual judge checks passed across both groups. Abstentions are empty V5 selections or exact UNKNOWN responses under the frozen parser. The prompt can also produce a qualified natural-language non-answer that this parser counts as a response.

| Reader and packet | Pilot FAMA | Replication FAMA | Presence / 13 | Absence / 16 | Abstentions / 6 | Input / output tokens |
|---|---:|---:|---:|---:|---:|---:|
| V5, user-only BM25 | 0 | 0 | 0 | 15 | 3 | 2,024 / 46 |
| Generate, same turns | 0 | 0 | 0 | 16 | 6 | 2,490 / 12 |
| Generate, lexical plus session neighbors | 0 | 0 | 0 | 16 | 6 | 2,607 / 12 |
| Hybrid, 1,400 bytes | 11.11 | 11.90 | 4 | 14 | 4 | 2,610 / 73 |
| Hybrid, 3,000 bytes | 11.11 | 11.90 | 4 | 14 | 4 | 2,632 / 78 |
| Hybrid with update-aware reader prompt | 11.11 | 20.24 | 5 | 14 | 0 | 2,776 / 370 |
| Bounded recent transcript | 0 | 0 | 0 | 16 | 6 | 2,687 / 12 |

The two identical-packet conditions shared source IDs and text; their instructions and serialization differed. The update-aware reader and standard hybrid shared a second pair of identical packets. The frozen short V5 reader selects passages and returns their original text. Generative arms produce their own answer. All consumed the same pinned Qwen2.5 7B Q4 checkpoint with the same settings. Retrieval combined turn-level cosine similarity from cached MiniLM and BM25 by reciprocal rank, then tried same-session neighbors. The budget covers whole-turn records, so two nominal budgets can return identical evidence. The temporal arm changes the synthesis instructions. It does not implement an update store or temporal deletion filter.

**Source coverage.** For each question we counted distinct memory-evidence session IDs after prediction lock. User-only BM25 covered 4 of 42 question–session nominations. Wide hybrid covered 7 of 42. One reasoning question alone nominated 24 sessions; both readers' packets represented one of them. An eight-record packet can cover at most eight distinct sessions. A session hit is a coarse indicator and does not guarantee the selected turn contains the answer. This directly measured coverage failure explains why a stronger reader alone may accomplish little. Absence-check success measures output behavior and supplies no evidence of storage deletion.

**Cost and uncertainty.** Across 42 reader attempts there were zero reader or judge failures. Physical judge calls numbered 60 and 28 with 73 and 42 cache hits; the local judge used 12,496 input tokens and 731 output tokens in total. Joint retrieval across arms took 23.84 and 21.30 seconds, including lazy passage encoding. Cumulative provider time for wide hybrid generation was 4.36 seconds across six queries, versus 21.03 seconds for the update-aware prompt. Warm-up and arm order affect timings. The reader and judge used the same model. Six previously examined questions from one persona do not support a population interval or independent validation. The narrower hybrid is a candidate for further development; no arm meets a general-purpose reliability or deployment gate.

## Peer comparison after the prediction lock

The owner subsequently supplied the public memo-new repository. At revision `21b6b24a663b24945a4ce34268e7c6de55aa1d5c`, its six published weekly persona scores average exactly 83.0 on the 0–100 FAMA scale (90 questions). TRACE-Mem V5 averaged 15.36 across seven weekly personas (105 questions). Restricting the summaries to financial analyst, software engineer and startup founder gives 83.97 for memo-new from its rounded table and 14.19 for TRACE-Mem from archived scores. Persona selection alone therefore cannot explain the observed gap. The peer runner writes question-level reports under ignored results; the arithmetic check verifies its table, and independent rescoring remains pending. [Peer results](https://github.com/harshil3134/memo-new/blob/21b6b24a663b24945a4ce34268e7c6de55aa1d5c/README.md) · [TRACE-Mem observations](../memora_seven/results.json)

| Condition | memo-new | TRACE-Mem seven-persona V5 |
|---|---|---|
| Answer and judge | Reported gpt-oss-120b for generation and judging | Local Qwen2.5 7B Q4 for evidence selection and judging |
| Available information | Ingests user turns with preceding assistant context, structures facts and events, consolidates by day. The adapter requests k=100; some document requests also retrieve original messages. | BM25 ranks eligible user turns up to the question cutoff. At most eight passages fit a 3,000-byte envelope. |
| Arithmetic and synthesis | Code computes spending and step totals from stored events; a generator can use the totals and compose an answer. | Short mode returns selected text excerpts. It never invokes the optional numeric subtotal path. |

For example, the peer's development log describes an expense question where the purchases were stored but the model added them incorrectly. The authors introduced code to do the addition. In our own paired pilot, one reasoning question cited 24 sessions and the reader received evidence from just one. These are two distinct failure mechanisms. The relative contributions of model size, evidence access, computation and judge choice remain unmeasured. The peer implementation ingests the history before evaluation and passes the question date into recall; equivalence to our source-level cutoff would require a separate audit. No peer code or predictions were imported, no peer inference was run, and the reserved TRACE-Mem personas stayed sealed. [Peer development log](https://github.com/harshil3134/memo-new/blob/21b6b24a663b24945a4ce34268e7c6de55aa1d5c/PLAN.md) · [Adapter](https://github.com/harshil3134/memo-new/blob/21b6b24a663b24945a4ce34268e7c6de55aa1d5c/memo/bench/memora.py) · [Recall implementation](https://github.com/harshil3134/memo-new/blob/21b6b24a663b24945a4ce34268e7c6de55aa1d5c/memo/recall.py) · [Settings](https://github.com/harshil3134/memo-new/blob/21b6b24a663b24945a4ce34268e7c6de55aa1d5c/memo/config.py)

## Reproduce locally

Protocol freeze `ed00a6f`, reader implementation `5e9eff3`. Use an unmodified pinned upstream checkout, cached MiniLM and the existing local Qwen model. Each run name and public output path must be fresh. Run from the checkout root.

~~~text
python -m scripts.memora_paired MEMORA_REPO 0 memora-paired-pilot
python -m scripts.publish_memora_paired MEMORA_REPO results/memora-paired-pilot new-pilot.json
python -m scripts.memora_paired MEMORA_REPO 1 memora-paired-replication
python -m scripts.publish_memora_paired MEMORA_REPO results/memora-paired-replication new-replication.json
~~~

[Pilot results](pilot.json) and [replication results](replication.json) include per-task scores, latency, actual token counts, both model pins and SHA-256 locks. Prediction locks include local timing, so repeating the run need not yield the same file hash. Scoring opened the detailed rubric after prediction lock; inference projected only public question text, dates and eligible transcript fields. Public outputs omit raw answers, questions and annotations. The two sealed personas remained outside this cycle. AI-assisted work, pending independent human adjudication.
