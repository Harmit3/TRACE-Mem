# Authorized conversational memory under bounded inference

**Independent-project technical report · release candidate.** This report covers development after the course research freeze. The experimental unit changes across studies: independent synthetic families for the controller comparison, previously examined questions for external development, simulated trajectories for scale, and individual software operations for release engineering. They answer different questions.

## Research questions and methods

The original learned component decides where to spend a limited verification budget during sequential updates. The temporal engine stores effective intervals and provenance. SQLite transactions, source grants, BM25, vector similarity, arithmetic and evidence-ID selection contribute different operations. Improvement after substituting one of these components cannot be attributed to the trained controller. The RC preserves the original weights and replays their archived comparisons. The practice desk has no validated prospective verifier-action features and therefore makes no learned allocation decision.

In Step 30, 100 synthetic histories organized into ten families compared T2 against a paced heuristic at a 50% budget. T2 improved chronological closed-loop accuracy by 6.7 percentage points (paired family 95% interval +0.7 to +12.3). On the fixed stream its difference reversed to −11.3 points (−16.3 to −6.3). The paired intervals reproduced from the frozen observations. Scoring and NLI availability also differ between these policies, limiting attribution to learning alone. Step 31 showed sensitivity to horizon and budget. These findings support a conditional effect on this task. They do not estimate an RC chat benefit. [Controller experiment](../../docs/step30_controller_reevaluation.md) · [Offline reproduction](../../reproducibility/README.md)

## What improved across Universal readers

| Previously examined development sample | Conventional BM25 | V5 evidence IDs | V6 cited spans | V7 reasoning | V8 routed |
|---|---:|---:|---:|---:|---:|
| Memora FAMA, 15 questions | .067 | .407 | .266 | .312 | .407 |
| LongMemEval transcript correct, 14 questions | 7 | 4 | 5 | 4 | 4 |
| LoCoMo QA, 8 questions | .078 | .015 | .043 | .016 | .015 |

V4's combined reader reached .168 failure-inclusive Memora FAMA. In V5 an eight-passage comparison improved from .138 to .377 when the response mechanism changed to evidence IDs. Under the later frozen comparison, V5 reached .407. V6 improved checkpointed ingestion and source preservation, while its reader missed V5's Memora score. These changes justify keeping the ingestion and reader decisions separate. [V4 report](../universal_v4/report.md) · [V5 findings](../universal_v5/findings.md) · [V6 matched measurements](../universal_v6/measurements.md)

V7 compared conventional and expanded retrieval with bounded local generation. Four fictional histories contained 10,000, 50,000, 100,000 and 100,000 messages over simulated horizons of one, five, ten and twenty years. The two largest accumulated approximately 1.58 million unpadded MiniLM WordPiece tokens apiece. Active local generation used a 4,096-token configuration. The trajectories do not demonstrate multi-year physical durability. Expanded retrieval delivered 21/21 nominated occurrences, yet its direct reader scored only 5/20. Returning UNKNOWN despite sufficient evidence was frequent. One production-reader probe followed an instruction embedded in an approved source. Arbitrary-text generation from stored passages remains blocked in the stable desk. [V7 measurements and safety probes](../universal_v7/report.md)

V8 replayed all 60 direct predictions. On fixed expanded-retrieval evidence, typed operations scored 16/20, conventional RAG plus the same typed operations also scored 16/20, and complete-scope SQL scored 19/20. The full-scope baseline receives a stronger completeness guarantee than a retrieved packet. One frozen key included a repair outside the question's materials-and-supplies scope. Four qualified subtotals received zero on the complete-answer metric. Every external question fell back to V5. Its 37 inherited predictions provide evidence of a coverage limitation, not a new reader improvement. Managed LongMemEval remained 0/14: thirteen histories supplied no authorized fields, and no nominated source was eligible across the full projection. Granting access based on reference annotations would invalidate this experiment. [V8 report and per-case evidence](../universal_v8/report.md)

![Controller differences and fictional reader accuracy](comparison.png)

## Release engineering pilot

After reopen, label lookup recovered all 128 individually approved fictional records. The protected snapshot occupied 110,822 bytes. Creating and approving the records took 12.50 seconds and the reopen plus 128 lookups took 1.69 seconds. These point measurements include Windows DPAPI operations. They cannot be extrapolated to the V7 million-token lexical index. The archived scale test and protected-store pilot concern different backends.

Three fresh fictional questions used identical dated evidence. Qwen scored 2/3 exact (252 input, 7 output tokens), Llama 1/3 (264/18), and DeepSeek 0/3 (222/926). All calls stopped normally. DeepSeek's three explanatory responses contained the correct substantive answers on internal review. Qwen returned “yes” to a question asking for a material. Llama emitted extra text twice. Nine requests provide a functionality check, not a model ranking. Latency, model digests, generation caps and sampled RAM/VRAM are preserved. [Pilot records](pilot.json)

Two fresh Codex sessions restricted to memory_recall produced one successful read and semantically correct workshop-room answer. The binder-label session returned the label itself without retrieving its value. The earlier V8 success therefore generalizes to one additional tested task while repeatability remains inadequate. Successful MCP transport, model selection of a tool and answer correctness are separate outcomes. [V8 recorded turns](../universal_v8/codex.json) · [RC observations](codex.json)

## Interpretation, limitations and publication status

The clearest practical benefit is source-authorized current and historical lookup. SQL provides a competitive baseline when an authorized ledger is known complete. Learning helped a particular sequential verification regime. There is no demonstrated general advantage over conventional SQL or RAG for natural conversations. Template coverage, synthetic construction, a small number of families, repeated development access, fallible model graders and missing permissions limit the inference. The course manuscripts, negative findings and untouched reserves retain their original status.

The proposed confirmatory study pairs each method on independently authored families, keeps keys outside inference, and uses family-level uncertainty. Eighty V8 fictional development outputs per reviewer are ready for blinded inspection. No human judgments have been collected. A release claim of independent accuracy, authorship sign-off or conference readiness would be premature. Codex assisted implementation, computer testing, aggregation and drafting. Project owners and independent contributors must review the factual statements, author roles, data rights, institutional requirements, venue disclosures and citation choices before any submission. No assessed report was edited. [Protocol](protocol.md) · [Author and reviewer forms](review.md) · [Machine-readable results](aggregate.json)
