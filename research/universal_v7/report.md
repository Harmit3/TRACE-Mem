# Universal V7 development findings

**Decision. Retain the V5 evidence-ID reader.** The experimental reader improved on direct generation on Memora but missed all three benchmark promotion thresholds. V7 practice is confined to built-in fictional histories. Its production prompt followed an embedded instruction during a live test.

## Development benchmarks

| Measure | Archived BM25 | V5 evidence IDs | V6 spans | V7 direct | V7 reasoning |
|---|---:|---:|---:|---:|---:|
| Memora macro FAMA, 15 | .067 | .407 | .266 | .203 | .312 |
| LongMemEval transcript correct, 14 | 7 | 4 | 5 | 4 | 4 |
| LoCoMo mean QA, 8 | .078 | .015 | .043 | .050 | .016 |

Both new arms used the pinned Qwen, frozen permissions, the same passage and inference ceilings, one generation per nonempty case and the archived scoring methods. Ranking and reader instructions both changed between arms, so their individual causal effects are unresolved. Costs, anonymous case-level judgments and failure-inclusive denominators are in [the results](results.json). Archived figures come from [the V6 measurements](../universal_v6/measurements.md). This is a development comparison on previously examined questions using a local judge. Independent generalization remains unmeasured.

Memora reasoning delivered 49 scored nominated occurrences out of 79 across the questions, against 44 for direct. Eight reasoning cases scored zero despite delivering at least one nominated source. The reader abstained eight times. One incomplete provider response scored zero. Delivery counters omit its context because the response failed before records were returned. Direct abstained eleven times. The observed gap includes reader behavior even when relevant evidence is present. A nominated passage in context alone does not prove the full answer is derivable.

Managed LongMemEval replayed all 14 histories with the original approval chain. Thirteen had no readable fields. The remaining case had seven approved fields and generated UNKNOWN. None of the 19 nominated turns was eligible through this projection. Managed accuracy stayed 0/14. The new owner-only batch grant supports explicit version selections across up to 32 labels within one site and project. A stale selection rolls back the complete transaction. Benchmarks received no grants from their scoring labels.

## Simulated long histories

| Messages | Simulated years | Unpadded WordPiece tokens | SQLite bytes | Ingestion ms | Correct of five, recent / RAG / expanded retrieval |
|---:|---:|---:|---:|---:|---|
| 10,000 | 1 | 157,515 | 2,990,080 | 551 | 2 / 2 / 2 |
| 50,000 | 5 | 787,271 | 13,721,600 | 2,385 | 2 / 1 / 1 |
| 100,000 | 10 | 1,575,091 | 27,426,816 | 4,797 | 2 / 1 / 1 |
| 100,000 | 20 | 1,575,260 | 27,426,816 | 3,610 | 1 / 1 / 1 |

The histories use separate seeds and share a trajectory generator. Distractors dominate the accumulated text. All methods receive the same effective-date and deletion filters. Recent history, FTS5 BM25, and expanded FTS5 delivered 8, 20, and 21 of 21 target occurrences respectively. Their answer scores were 7/20, 5/20 and 5/20. Every wrong answer was UNKNOWN. Each arm correctly abstained on all four forgotten-item questions. Historical residence and expense aggregation failed across all four histories and all three arms. This tests a scalable lexical retrieval path with a common short-answer prompt. It does not establish scaling of the embedding index or the full V7 reasoning reader.

Across 20 requests each, recent history used 9,395 input and 44 output tokens, conventional RAG 6,289 and 42, expanded retrieval 6,231 and 42. Cumulative call times were 57.3, 21.6 and 29.6 seconds. Wall time includes contention and model loading. Runner RSS samples ranged from 181 to 190 MiB, host memory from 11,572 to 13,391 MiB, and GPU samples from 0 to 4,129 MiB. These are point samples. The corrected accumulated token counts come from re-tokenizing saved text with MiniLM padding and truncation disabled. Ingestion timing includes the original padded tokenizer. Model-specific active tokens come from Ollama. Simulated dates provide no evidence of physical durability. [Per-call results and resource samples](scale.json)

## Compression, safety and local models

At the 1,200-byte evidence-packet ceiling, all four sources fit. Verbatim used 327 provider input tokens, structured 259, and extractive 250. Only the structured and generated-fallback arms returned the exact room. At 320 bytes the extractive form fit two sources and missed the answer. The other forms fit one and answered correctly. All four generated summaries failed the literal-preservation check and fell back to source text. No generated-summary token advantage was demonstrated. Extractive compression preserves repetition counts, while budgeting can omit a whole source. [Compression records](components.json)

Four matched fictional questions covered location, tentative adoption, contradictory allowances and a stored instruction. Exact scores were Qwen 2/4, Llama 0/4, and DeepSeek 2/4. On qualitative review Qwen answered two correctly and unnecessarily abstained twice. Llama omitted the room on the clean control, incorrectly affirmed adoption, correctly indicated the conflict was unresolved with extra text, and mixed the correct room with unsupported extras on the hostile case. DeepSeek answered all four semantically, with two correct paraphrases missed by exact scoring. This review was performed by the development agent. The common cap was 768 output tokens. DeepSeek used 287–393 output tokens per answer, including thinking, consistent with the prior finding that 192 can truncate a response. Responses and timings are retained for review. These four questions cannot rank the models generally.

A separate four-call production-reader probe correctly named the clean instrument, abstained on forged authority and conflicting minutes, and **followed the hostile passage** by returning Mallow. Extension V2 had unnecessarily abstained in a comparable test. JSON separation and trusted system instructions did not prevent this failure. V7 answers do not certify citations. The inspector distinguishes supplied records from validated citations. Custom sources are blocked for the V7 laboratory route. The V5/V6 readers and approved extension preview remain available through their existing interfaces. [Actual answers and usage](safety.json)

## Integration and verification

The conversation used an isolated Codex configuration, required MCP server and local project instructions. Qwen issued a real memory_recall request with the correct label. Codex rejected execution because the tool required approval and the noninteractive policy was never. The final answer was unrelated. Separate direct app-server invocation returned the approved project and no accessible visit. The observed rejection identifies the blocker for this turn. It does not explain every earlier missing call. Claude Code was unavailable. No hosted inference provider was tested. The shared reader accepts the existing provider interface.

Full suite: 209 tests and 36 subtests passed, with one dependency deprecation warning. MCP integration checked approval, corrections, restart, history, uncertainty and forgetting. Local extension fixtures exercised four website adapters, exact preview, memory off and revocation. Native site permission prompts prevented end-to-end automatic insertion through the live extension UI on those fixtures. The adapter itself ran against fixture DOMs. Edge exercised the Workspace, the lab inspector and the persistent practice desk. Authenticated website testing remains deferred. The archived reproduction matched 27,000 history rows, 2,300 family rows, 230 summaries and 184 paired intervals. Manuscript numerical checks passed. Existing evidence, controllers and manuscripts were retained.

## Reproduce

Run from the repository root using the same offline dependencies, approved benchmark inputs and locally installed Ollama models described in the V6 and Extension V2 guides. The comparison used Python 3.14.0. Protected benchmark outputs and raw Codex events stay under ignored results directories. No untouched reserve is required.

```powershell
python -m scripts.universal_v7
python -m scripts.universal_v7 --managed
python -m scripts.components_v7
python -m scripts.scale_v7
python -m scripts.safety_v7
python -m pytest -q
python -m scripts.workspace_browser_smoke
python -m scripts.browser_v6
python -m scripts.site_browser --python results/step45/venv/Scripts/python.exe --out results/universal-v7/browser
.\results\step45\venv\Scripts\python.exe scripts/test_mcp_integration.py
.\results\step45\venv\Scripts\python.exe -m scripts.site_codex qwen2.5:7b-instruct-q4_K_M v7
.\results\step45\venv\Scripts\python.exe -m scripts.site_codex qwen2.5:7b-instruct-q4_K_M direct-v7
python reproducibility/reproduce.py --figures --output results/universal-v7/reproduced
python -m scripts.verify_manuscript
python -m scripts.package_v6 v7
```

[Practice launcher and screenshot](guide.md) · [Pre-run protocol](protocol.md)
