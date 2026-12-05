# Research log · 2026-12-05

## Decision

Keep the experimental file ranker and local reread policies in the research harness. Combining past file usage with query relevance improved top-three file recall on three projects, but evidence against a strong simple baseline remains inconclusive. Spending model calls on uncertain cases sometimes overrode correct answers. No new product mode, retrieval grants or changes to frozen controllers are justified.

## Recovery and rationale

The original question concerns when an extra inference call improves a downstream memory decision. The frozen T1 score estimates a calibrated probability of helpful verification from paired decisions using eight observable features. Step 18 trained on 112 candidates, calibrated on 63 and evaluated on 37. Step 30 showed a +6.7-point chronological advantage at 250 equal calls and a -11.3-point reversal on a shared conflict stream. The ten synthetic families and dependent states limit causal interpretation. Step 31's learned policy achieved 7/30 reader answers while paced heuristics achieved 12/30. Later V8 full-scope reasoning and conventional SQL both achieved 19/20 on narrow typed tasks. All 37 external development queries fell back to V5. Managed permissions further limited coverage. Neither the manuscripts nor these findings establish end-to-end real-world superiority. [Original study evidence](../final_claim_index.md) · [Controller training](../../docs/controller_training.md) · [Reader evidence](../universal_v8/report.md)

This study isolates an observable version of future utility: given public task text and three available file slots, select modules a subsequent change touches. A file touched is a reproducible proxy for usefulness; it can omit essential read-only context. Git supplies historical identities and pre-change trees. History advances independently of predictions. This isolates the value of rereading while omitting policy-driven changes to the environment. A full RL algorithm would require effects on future states that this replay cannot identify.

## Competition and scope

Zep uses temporal graphs and Mem0 studies selective extraction, consolidation and retrieval. Neither establishes a reference value for intervention benefit on identical read packets. LongMemEval-V2 addresses long-horizon agent history. SWE-bench measures resolved issues by applying patches to tests. This experiment measures a smaller upstream decision. BugLocator and AmaLgam established the relevance of earlier reports and version histories for file localization. Combining lexical and history signals is established work. The research opportunity is predicting **net** downstream benefit under an inference budget with privacy eligibility held fixed. No commercial platform, full-code semantic index or SWE-bench solver was run here. [Zep](https://arxiv.org/abs/2501.13956) · [Mem0](https://arxiv.org/abs/2504.19413) · [LongMemEval-V2](https://github.com/xiaowu0162/LongMemEval-V2) · [SWE-bench](https://www.swebench.com/original) · [AmaLgam](https://ink.library.smu.edu.sg/sis_research/2419/)

## Progress and results

1. Locked the [Click protocol](protocol.md) before collecting results. Trained a class-balanced logistic ranker on 119 eligible changes among the first 400 transitions (2,023 file candidates). It combines reciprocal BM25 rank, reciprocal age, log touch frequency and filename overlap. Fitted lexical-only and history-only ablations achieved 51.4% and 55.9% macro recall at three on 89 eligible later changes, versus 68.3% combined. Frequency alone had higher top-one accuracy than the learned model (52/89 versus 47/89). Click paired moving-block bootstrap gain over two-way fusion was +12.2 points, descriptive 95% interval +5.1 to +18.6.
2. Locked [transfer](transfer-protocol.md) after the Click readout. Adding frequency to the conventional baseline reduced the Click recall gain to +4.7 points (interval -1.6 to +10.3). On 71 eligible Flask tasks the frozen Click model gained +6.3 points (-4.2 to +15.3). No Flask refit. These percentile intervals resample five consecutive eligible tasks per block and cannot estimate variation across projects.
3. Qwen chose the correct file in 7/12 path-only trials, identical to lexical-plus-recency top-one accuracy. One of the twelve lacked a correct file in the offered six. The twelve calls used 1,451 input and 24 output tokens, 11.98 s including the initial load.
4. Locked [rereading](budget-protocol.md). On a separate 36 Click tasks, an enriched six-file prompt included two earlier subject excerpts per file. It had an eligible target on every task. Calling Qwen every time changed 28 choices, repaired five mistakes and broke ten correct answers. At 12 calls, low margin reached 17/36, versus 15 without calls, 15 earliest, 15 disagreement and 12 seeded random. Comparing different pilot cohorts cannot isolate the effect of the added excerpts.
5. Locked [utility transport](utility-protocol.md). Fit standardized ridge regression to signed paired benefit on Click. On 36 Flask tasks the learned causal policy spent 12 calls and achieved 12/36, versus 14 with zero calls. It repaired one answer and broke three. Batch ridge and random each scored 12, low margin scored 13. Always asking Qwen repaired four answers and broke seven. The fitted selection threshold was -0.126 in predicted utility units: an exact spending quota can require calls even when the fitted benefit is negative. The causal schedule spent its last call on task 27, so a forced final burst does not explain this result.
6. Locked [issue-title evaluation](issues-protocol.md). A new organization and genuine linked public issue titles provide a harder check than retrospective commit subjects. Of 200 later pytest transitions, 64 had an eligible changed module, 32 supplied an explicit linked candidate and one repeated an issue, leaving 31. The ranker achieved 9/31 top-one, BM25 8/31, three-way fusion 6/31. Accepting a second opinion only for strictly positive predicted utility spent four calls and stayed at 9/31. Always asking scored 10/31. Thirteen cases lacked a target in the top six. The one gain came on issue 12204: the base selected terminal.py and the model selected fixtures.py, a changed module. The selective policy skipped that call. This failure points to candidate coverage and weak prediction of incremental benefit. [Real issue](https://github.com/pytest-dev/pytest/issues/12204) · [Associated change](https://github.com/pytest-dev/pytest/commit/feaae2fb35b17ea5da0ba587090a70a74ac947dd)

| Macro recall at three | BM25 on prior subjects | Recency | Frequency | Three-way fusion | Click-trained model |
|---|---:|---:|---:|---:|---:|
| Click, 89/200 eligible | .514 | .524 | .505 | .635 | .683 |
| Flask, 71/200 eligible | .445 | .409 | .457 | .470 | .533 |
| pytest issue titles, 31 scored | .392 | .129 | .267 | .408 | .461 |

| Paired inference cohort | Zero calls | All calls | Evaluator input/output tokens | Total call seconds |
|---|---:|---:|---:|---:|
| Click enriched | 15/36 | 10/36 | 8,997 / 72 | 10.71 |
| Flask enriched | 14/36 | 11/36 | 9,487 / 72 | 11.33 |
| pytest issues | 9/31 | 10/31 | 11,562 / 62 | 13.65 |

Physical collection used 115 calls including the first pilot. Alternative policies replay the same responses. Simulated policy costs count only selected calls. The four-call pytest policy used 1,741 input and 8 output tokens and 1.86 s. No original write verifier was invoked. Click and Flask serialized posting counters occupied 19,125 and 18,871 bytes; this excludes Git, interpreter, model and process memory. Median CPU time to compute the transfer rankings was 0.80 and 0.88 ms per eligible query respectively, excluding ingestion, Git and inference. Ollama reported 84% GPU placement for Qwen on the RTX 2060; this is placement, not utilization. Model slug qwen2.5:7b-instruct-q4_K_M, ID prefix 845dbda0ea48, 2,048 context, seed 73, 12 maximum output tokens. Python 3.14.0, NumPy 2.4.2 and scikit-learn 1.8.0.

## Reproduction and provenance

In an empty scratch folder clone the public tags below. Run the Python modules from the research checkout. Substitute local clone paths and new output filenames. Scripts refuse to replace existing results. The issue diagnostic requires a gh client permitted to read public issue titles. Retain the recorded title hashes when comparing reruns because titles may change.

~~~text
git clone --no-checkout --depth=700 --single-branch --branch 8.3.0 https://github.com/pallets/click.git click
git clone --no-checkout --depth=800 --single-branch --branch 3.1.2 https://github.com/pallets/flask.git flask
git clone --no-checkout --depth=850 --single-branch --branch 8.3.5 https://github.com/pytest-dev/pytest.git pytest-src
python -m scripts.change_localization CLICK fit.json --live
python -m scripts.change_transfer click CLICK fit.json click-transfer.json
python -m scripts.change_transfer flask FLASK fit.json flask-transfer.json
python -m scripts.change_budget CLICK fit.json pairs.json
python -m scripts.change_utility FLASK fit.json pairs.json utility.json
python -m scripts.change_issue_titles PYTEST_SRC fit.json utility.json issues.json
~~~

Click and Flask carry BSD-3-Clause licenses at the pinned revisions and pytest carries MIT. Public issue access is distinct from a license to redistribute contributor prose. The tracked outputs contain derived metrics, Git/issue IDs, hashes and selected module names. Executable source, issue bodies, issue titles, identities, credentials and local model assets were excluded from the research outputs. [Click license](https://github.com/pallets/click/blob/00fadb8904387158ce6e9aa1573be770446895c1/LICENSE.txt) · [Flask license](https://github.com/pallets/flask/blob/2c1b30d0503cfb064f1cb252e6614a06915a362a/LICENSE.txt) · [pytest license](https://github.com/pytest-dev/pytest/blob/b55ab2aabb68c0ce94c3903139b062d0c2790152/LICENSE)

## Verification and remaining uncertainty

Independently compared incrementally reconstructed candidate sets and target changes against git ls-tree and git diff on 24 seeded transitions in each of Click and Flask. All matched. Archived manuscript checks passed and numerical reproduction recovered 27,000 history rows, 2,300 family rows, 230 summaries and 184 paired intervals. An initial pytest run used a missing parent temporary directory. A second run hit an intermittent Windows loopback connection abort. The clean rerun passed 222 tests and 36 subtests with one dependency deprecation warning.

Current issue titles can include retrospective edits. Commit subjects can reveal the resolution. Only direct existing modules and qualifying linked changes were scored. Different studies share cases or projects. Public training contamination of Qwen is unknown. A three-file budget has variable token cost in a real code-reading agent. This experiment measured localization, not patch completion, downstream conversational accuracy, deletion guarantees or effect on future agent state. Generalization to private or natural conversation histories remains unresolved. A prospective issue-opening cohort with timestamped titles, permission-filtered file contents, competitive code-aware retrieval and executable task outcomes would test the next claim. The present observations do not support activating the policy in Workspace. Research and implementation were AI-assisted; independent review remains pending.
