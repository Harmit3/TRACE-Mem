# Calibrated cost-aware verification on two new projects

The priced policy purchased one reread across 93 tasks. It preserved the base policy's 47 correct first choices and spent 138 tokens. The no-call rule therefore achieved higher measured utility. All-call rereading repaired eight answers and damaged sixteen. Rare profitable interventions exist, but this pilot provides no reason to activate the learned policy in the product.

## Design and results

The [protocol](protocol.md) was committed at 58a03ff before collecting evaluation outcomes. Click supplied 48 fit and 24 calibration observations. Rich and Sphinx supplied no training or threshold-selection labels. Each arm reused the same realized local Qwen response for a given question. Neither repository was used to select a price. The charge of 0.0002 correct-answer units per token is hypothetical; both input and output tokens count equally. Net utility in the table is change in the number correct relative to zero calls minus that charge. Real serving would have to establish a user-relevant price.

| Policy | Rich calls | Rich correct / 48 | Rich net | Sphinx calls | Sphinx correct / 45 | Sphinx net |
|---|---:|---:|---:|---:|---:|---:|
| Zero | 0 | 20 | 0 | 0 | 27 | 0 |
| All | 48 | 19 | -2.307 | 45 | 20 | -8.295 |
| Earliest quota | 16 | 19 | -1.449 | 15 | 25 | -2.426 |
| Seeded random quota | 16 | 21 | +0.563 | 15 | 22 | -5.424 |
| Low margin, exact batch | 16 | 23 | +2.565 | 15 | 26 | -1.415 |
| Low margin, optional chronological | 16 | 23 | +2.565 | 14 | 26 | -1.388 |
| Priced, forced online quota | 16 | 18 | -2.440 | 15 | 25 | -2.435 |
| Optional, calibrated without price | 3 | 20 | -0.082 | 1 | 26 | -1.029 |
| Optional, priced without calibration | 16 | 18 | -2.437 | 15 | 25 | -2.424 |
| Optional, calibrated with price | 1 | 20 | -0.028 | 0 | 27 | 0 |

Rich contained 48 eligible transitions in the bounded window; Sphinx had only 45, and all were included. Low margin selected profitable calls on Rich but lost on Sphinx. The exact expected net of a uniform random selection matched to the priced policy was -0.0481 for one Rich call and zero for zero Sphinx calls. See the per-cohort JSON for the mean at every realized count. No independence between policies on the same tasks is assumed.

The paired per-task priced-minus-zero utility differences were -0.000575 (Rich) and zero (Sphinx). Equal-weight project resampling produces four ordered bootstrap means: -0.000575, -0.0002875, -0.0002875, and zero. Two projects offer little information about transfer variability. Seven gains and eight harms on Rich versus one gain and eight harms on Sphinx are different intervention profiles. For gain prediction, raw to calibrated Brier changed from .118 to .138 on Rich and .051 to .022 on Sphinx. Harm Brier worsened on both (.200 to .207 and .165 to .168). Token prediction mean absolute error was 18.3 and 15.6 tokens respectively. The results do not establish consistently calibrated probabilities.

## Provenance and reproduction

Use an unmodified public clone of Rich v13.9.4 (MIT, commit 43d3b04725ab9731727fb1126e35980c62f32377) and Sphinx v8.2.3 (BSD-2-Clause with upstream exceptions, commit 847ad0c991e21db9daa02fec09acbd456f353300). The initial Rich clone omitted the v tag prefix and was corrected without changing releases. Only read-only Git metadata and pre-change source were used as inputs. No upstream source or contributor prose is redistributed. Supply paths to fresh output files.

~~~text
python -m scripts.priced_verification rich RICH_PATH rich-replay.json
python -m scripts.priced_verification sphinx SPHINX_PATH sphinx-replay.json
~~~

The local Qwen2.5 7B Q4 reader used 6,439 input and 96 output tokens for Rich, and 6,383 input and 90 output tokens for Sphinx. Cumulative collection call times were 18.85 and 9.71 seconds. All 93 calls returned valid choices. Counterfactual policy replays add no model calls. The full suite passed 231 tests and 36 subtests with one existing dependency warning. A separate test checks schedule invariance when evaluation labels and realized token costs are replaced.

The task is file localization using a retrospective commit subject. Subjects may reveal resolution details, and upstream code may have appeared in model pretraining. This evidence cannot establish patch completion, application memory quality, or causal effects on future tasks. AI-assisted study; independent human replication pending.
