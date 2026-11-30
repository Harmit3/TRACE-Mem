# Universal V6 development decision

Keep the stable source-only default and retain the V5 evidence-ID reader for experimental use. V6 missed its prespecified Memora gate. Source ingestion and answer quality had different outcomes. The persisted source projection recovered every permitted diagnostic utterance after restarting, while shortening answers under identical retrieval often lost facts the question required.

## Matched external comparisons

On the 151-session Memora persona, the historical V5 reader scored .377 macro FAMA. In the new eight-passage, 192-output-token configuration, the V5 ID reader scored .407 and the V6 span reader .266. Both delivered 51 of 79 nominated question–source pairs, from 76 temporally eligible pairs. On scored rubric checks V5 recovered 19/41 presence items and V6 11/38. V6 abstained three times and produced one invalid response. On question 3 the reader failed despite seven nominated sources in context. Questions 1, 2, 4 and 5 each received zero despite delivering six or seven nominated sources. Literal matches to evidence cannot establish that an answer covers the question.

The diversity reranker also delivered 51/79 and scored .266. Semantic retrieval delivered more pairs (56/79), with .171 FAMA. Two-pass ID selection followed by span selection scored .113, with seven abstentions and two invalid results. The first-stage context counts include passages the second stage never received. The deterministic calculator abstained on all 15; it recovered zero presence items and passed 24/24 forgetting-absence items. Its specification covers supported local subtotals. Positive performance on synthetic arithmetic does not imply coverage of benchmark requests.

On the eight fixed LoCoMo questions, the matched V5 reader produced 462 words and .015 mean official QA score. V6 produced 224 words and .043 on the same five of eleven nominated turns. On the original four-question subset the figures were .015 and .049, versus .014 for archived V5. A shorter answer helped particularly on question 4 (43 to seven words, .045 to .182), but question 7 lost all credit. These paired scores are consistent with a length effect. Changing which words are selected also changes content. BM25 with the V6 reader was best here at .078. This is one conversation.

LongMemEval transcript accuracy rose from 4/14 to 5/14 with identical delivery of 12/19 annotated turns. Three correct V6 answers supplied information and two correctly abstained. V6 gained L01 and L06 but lost L09 to an invalid response. It answered L04 and L10 incorrectly despite receiving two annotated turns each. BM25 with the same span reader reached 7/14 with 11/19 delivered. Managed memory remained 0/14. Thirteen cases had no authorized fields and L02 abstained with seven available. This passed the transcript improvement threshold, but did not attain the aspirational accuracy above 50%. Neither aspirational target was met by V6.

See [measurements](measurements.md) for the LongMemEval, Memora and LoCoMo method comparisons, errors, abstentions and numbered cases. The [machine-readable record](results.json) includes every arm and the provider ledgers’ aggregate costs. In total, benchmark readers made 235 uncached calls and judges made 216, plus nine separately budgeted component probes. Reader latency sums reflect overlapping local workloads and cache reuse. No overall mean combines these three different metrics. All samples are previously designated development material. No independent benchmark reserve or manuscript result was updated.

## Why 13 histories were incomplete

The legacy per-message pipeline fully attempted L01 and L03–L08 but rejected at least one message in each. L09 reached the request cap after 147/267 user turns. L10–L14 had no remaining calls. Across cases the checkpoints record seven conservative input-limit errors, seven schema failures and two incomplete/refused outputs. L02 was the sole fully accepted history. Per-case processed counts and legacy errors appear in the results file.

The V6 store writes eligible source occurrences in SQLite transactions of up to 64, with stable IDs, speaker, source ID, original span offset, observation date and validity interval. A checkpoint is bound to its source projection. Partial runs do not expose results. Removing a source removes all its occurrences and suppresses replay through its tombstone. Literal key/value predicates can be computed lazily from eligible text and disappear with it. Coarse model labeling was evaluated independently. Neither labeling mechanism grants access.

All 14 research-authorized diagnostic stores resumed and round-tripped all 6,328 nonempty utterances, with exact identity, speaker, text and source checks. The 14 files used 8,859,648 bytes. Ingestion, reopen and readback took 2.385 seconds in aggregate with zero model calls or tokens. The blind transcript reader used the equivalent in-memory projection; the independent readback checked equality. For operational managed access the archived grant chain supports only seven approved fields in L02. Scanning the remaining histories does not authorize their text. Managed readback, eligible fields, byte sizes and failures are reported separately.

## Local model probes

The frozen comparison uses temperature zero, seed 23, a 4,096-token active context and at most 192 output tokens per pass. Standard receives bounded recent turns. BM25 and local MiniLM rank the same eligible pool; hybrid fuses their ranks. V5 and V6 share a multi-query ranking that weights semantic ranks twice and lexical ranks once, with optional category tags on the lexical side. The diversity arm defers repeated source references and near-duplicate word sets. The matched V5 arm uses its short ID reader on every question. The archived V5 score used its original task-dependent settings. A cache hit reuses a recorded response and incurs zero new provider tokens.

Three fictional probes per model tested exact extraction, concise supported copying and digits-only arithmetic. Qwen 2.5 7B passed two. Llama 3.2 3B passed one. Both computed 19 for the arithmetic probe but included extra text or a formula, failing the frozen output rule. Llama also copied the distractor in extraction. Qwen3 4B hit the 192-token output limit on all three native requests, including probes with a no-thinking prompt directive. Its results apply to this runner, schema and budget. Dedicated thinking configuration or a larger budget was outside this cycle.

All three were local Q4_K_M Ollama weights. The results file records full digests, license headers, file sizes, tokens and post-run memory samples. Qwen 2.5 and Qwen3 identify Apache 2.0, Llama identifies the Llama 3.2 Community License. The machine had 24 GB RAM and an RTX 2060 with 6 GB VRAM. Host-used samples were 16,931, 15,817 and 16,181 MiB for Qwen 2.5, Llama and Qwen3 respectively. Ollama reported 4,199,263,764 bytes resident in VRAM for Qwen 2.5. Llama and Qwen3 had unloaded by sampling time; their peak VRAM is unknown. Python process RSS is separate from Ollama memory. Three probes do not establish cross-model answer reliability. [Qwen3 model card](https://huggingface.co/Qwen/Qwen3-4B) · [Ollama distribution](https://ollama.com/library/qwen3:4b)

## Scope and reproduction

The span validator requires an eligible cited ID and a contiguous whole-word match. It widens sentences containing recognized uncertainty, correction or negation cues. It does not prove semantic entailment, resolve every date or preserve every qualifier. A model can select the wrong entity or period using an authentic passage. Reviewed grants, deletion checks, and the Memora literal deny-list check cover specific failure modes. They do not establish comprehensive privacy or prompt injection resistance.

Use the licensed inputs, reviewed grants, blind archives, offline MiniLM, local Ollama and scoring dependencies from the V5 reproduction instructions. Python 3.14.0 and Ollama 0.40.13 were used. Prediction needs only the designated LoCoMo conversation’s questions and turns; its scorer alone uses the corresponding reference fields. Only number-indexed aggregate outputs are published. Pin the development revision and use fresh ignored result folders for new measurements. The protocol was written before inference in the working tree and committed with the results; it has no independent timestamp attestation. [V5 external dependencies](../universal_v5/external-results.md) · [V6 protocol](protocol.md)

```powershell
python -m scripts.models_v6
python -m scripts.ingestion_v6
python -m scripts.run_universal_v6
python -m scripts.calculation_v6
python -m scripts.score_universal_v6 memora
python -m scripts.score_universal_v6 calculation
python -m scripts.score_universal_v6 locomo
python -m scripts.score_universal_v6 longmemeval
python -m scripts.publish_universal_v6
python -m scripts.browser_v6
python -m scripts.package_v6
```

The V6 launcher is opt-in. The existing Workspace, prior laboratory modes, MCP interface, frozen controllers and archived study results remain available. See the [Windows walkthrough](guide.md) for fictional practice and storage boundaries.

## Verification

The full repository suite passed 202 tests and 36 subtests, including the privacy and authorization regressions. Pytest reported one dependency deprecation warning. Live Edge and local Qwen checks exercised a simulated experiment, owner review, restart, a cited practice answer, approved forgetting and the subsequent empty retrieval. A separate MCP integration run passed grant enforcement, review, correction, restart, uncertainty and forgetting. The archived reproduction verified 27,000 history rows, 2,300 family rows, 230 summaries and 184 paired intervals, and regenerated both figures as SVG and PDF. The manuscript numerical check passed. These checks ran on the existing Windows machine. They do not establish clean-machine installation or independent security certification.
