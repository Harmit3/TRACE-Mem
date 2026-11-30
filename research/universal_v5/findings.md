# Universal V5 development decision

**Keep the source-only default. Retain the evidence-ID reader as an experimental improvement.** Under identical eight-field selection and reviewed Memora permissions, changing the reader raised failure-inclusive FAMA from .138 to .377. The primary condition failed the separate requirement to exceed 56/79 delivered sources. The larger-budget arm reached 69/79 but scored .371. None of these runs establishes generalization.

| Memora development condition | Delivered / 79 | Scored / 15 | Abstentions | Presence | Forgetting absence | Scored / failure-inclusive / common FAMA |
|---|---:|---:|---:|---:|---:|---|
| Step 29 authorized | 56 | 14 | 5 | 9/37 | 20/20 | .198 / .184 / .174 |
| V4 source only | 44 | 14 | 5 | 9/37 | 22/22 | .186 / .173 / .162 |
| V4 combined | 43 | 14 | 6 | 8/37 | 22/22 | .180 / .168 / .174 |
| V5 parent-first, Reader V2 | 51 | 13 | 5 | 6/33 | 18/18 | .159 / .138 / .159 |
| Same passages, evidence IDs | 51 | 15 | 4 | 17/41 | 24/24 | .377 / .377 / .338 |
| Sixteen passages, evidence IDs | 69 | 15 | 5 | 17/41 | 24/24 | .371 / .371 / .332 |

All arms used the same previously studied persona, 151 sessions, 15 questions and reviewed authorization plan. The common set contains 13 questions. The original structured system delivered 7/79 and scored .000; the broader-permission transcript comparison scored .289. The adapted local Qwen judge uses the pinned official FAMA arithmetic. Its scores do not measure independent human agreement.

## Where evidence was lost

77/79 nominated pairs had an approved source; 76/79 were temporally eligible, and 58/79 had rule-extracted metadata. Exact Step 29 retrieval reproduced the archived delivered count **for every question**. With V5's equal budget, 25 eligible pairs fell outside the top eight; no additional pairs were lost at deduplication or byte trimming. At the wider budget the corresponding loss was seven. On V4 combined, duplicate representations occupied the raw top eight (33/79); deduplication with refill recovered 43/79, and 23 delivered records across questions were extracted children. V5 returns the whole authorized parent. Different authorized fields from the same turn remain distinct. No literal denied span appeared in any of the 45 new answers. This check does not establish comprehensive privacy.

On the recurring question 15, replay returned a completed supported response with six recognized citations. Five quotes were verbatim; one was not. That rejected the entire Reader V2 answer. Both ID arms answered and scored .5. The reader validates integer IDs, then renders their source text. It can still select irrelevant text or provide an overlong response. Question splitting is rule-based, and the larger arm performs selection in two disjoint batches without a learned synthesis step. Explicit ISO ranges and simple clause-level amounts are supported. Ambiguous relative windows abstain; unrelated, duplicated or corrected transactions expressed in complex prose remain a limitation. No ID arm emitted a numeric subtotal on these benchmark questions.

| New arm | Reader logical / actual calls | Reader input / output tokens | Summed reader latency | Judge logical / actual calls | Sampled runner RSS / GPU MiB |
|---|---:|---:|---:|---:|---:|
| Parent + V2 | 12 / 12 | 6388 / 798 | 54.5 s | 51 / 47 | 548 / 4131 |
| Parent + ID | 12 / 12 | 4324 / 159 | 14.1 s | 65 / 65 | 552 / 4133 |
| Wide + ID | 24 / 24 | 8800 / 287 | 25.1 s | 65 / 61 | 553 / 4133 |

RAM/VRAM readings were taken at question boundaries. Device usage includes other processes. Peak transient allocations were not instrumented. All generation was local. [Full usage, resource samples and summary](report.json) · [Numbered outcomes](questions.csv) · [Stage losses by question](stages.csv)

## Acquisition

The original V4 ledgers contained no unsuccessful response bodies. A settings-matched diagnostic replay on the eight original fixtures found six malformed JSON responses and two incorrect envelopes for Qwen; Llama returned eight malformed JSON responses. These identify reproduced mechanisms. They cannot recover the exact historical bytes.

Native schemas now reach the Ollama request body and cache key. Model-only original exact category-and-offset hits were **2/12 proposals against 13 gold facts** for Qwen and **1/11 against 13** for Llama. On six fresh cases, Qwen achieved **0/8 against 9** and Llama **2/8 against 9**. All 28 native calls completed with valid schemas and exact source spans, zero unsupported spans, zero retries and zero fallback activations. Llama produced one valid empty selection on the original set. Qwen assigned “document” to ten of its twelve original selections. The wire constraint solved format validity; the models did not reliably assign meaning to the categories. Neither qualified for external extraction. The budgeted benchmark used deterministic metadata and human-reviewed source fields. Raw development responses and private probes remain in ignored local storage. [Component measurements](acquisition.json) · [Frozen protocol](protocol.md)

## Practice and research boundaries

The stable Workspace remains the default. The separate reader rehearsal accepts owner-approved fictional excerpts, corrections, forgetting, day-level history and model switching. Qwen retrieved plum ribbons in both grounded modes in the live practice test. Llama abstained in both despite seeing the same evidence. Both produced a generated standard-mode response. The native acquisition candidate is excluded from practice approvals. MCP rehearsal and numerical reproduction passed. No cloud adapter or independent reserve was exercised.
