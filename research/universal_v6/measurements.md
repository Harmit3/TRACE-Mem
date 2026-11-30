# Universal V6 measured results

All means include every selected question. Invalid or unavailable predictions receive zero. The Memora score is locally judged macro FAMA. LoCoMo uses the pinned official QA metric. LongMemEval uses the official judging prompts adapted to local Qwen.

Calls and token counts below are actual uncached reader work. Rows that share cached results can therefore have different observed costs under the same configured ceiling. Source coverage is aggregated across question–source pairs. Candidate coverage counts all eligible sources before ranking. ‘Errors’ includes unavailable managed histories and invalid judge or reader outputs.

## memora

| Method | Mean | Eligible | Delivered | Abstentions | Errors | Calls | Tokens in / out | Provider seconds |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| bm25 | 0.067 | 76/79 | 23/79 | 7 | 1 | 15 | 7495 / 437 | 54.1 |
| diverse | 0.266 | 76/79 | 51/79 | 3 | 1 | 1 | 506 / 104 | 6.1 |
| hybrid | 0.173 | 76/79 | 44/79 | 6 | 2 | 15 | 7399 / 671 | 63.3 |
| multipass | 0.113 | 76/79 | 51/79 | 7 | 2 | 14 | 3669 / 463 | 53.4 |
| semantic | 0.171 | 76/79 | 56/79 | 5 | 3 | 15 | 7359 / 494 | 41.3 |
| standard | 0.036 | 76/79 | 13/79 | 12 | 0 | 15 | 7567 / 203 | 48.4 |
| v5 | 0.407 | 76/79 | 51/79 | 1 | 0 | 15 | 5409 / 180 | 32.5 |
| v6 | 0.266 | 76/79 | 51/79 | 3 | 1 | 15 | 7389 / 686 | 64.5 |

Scoring used 167 local calls, 23279 input and 1441 output tokens. Reported provider cost was USD 0.

| Question | V5 score | V6 score | V6 outcome | Nominated sources delivered |
|---:|---:|---:|---|---:|
| 1 | 0.000 | 0.000 | answered | 7 |
| 2 | 0.000 | 0.000 | answered | 6 |
| 3 | 0.000 | 0.000 | invalid | 7 |
| 4 | 0.000 | 0.000 | answered | 6 |
| 5 | 0.000 | 0.000 | answered | 7 |
| 6 | 0.667 | 0.333 | answered | 2 |
| 7 | 0.333 | 0.000 | abstained | 1 |
| 8 | 0.600 | 0.400 | answered | 4 |
| 9 | 1.000 | 1.000 | answered | 2 |
| 10 | 0.000 | 0.000 | abstained | 1 |
| 11 | 0.000 | 0.000 | abstained | 1 |
| 12 | 1.000 | 0.750 | answered | 2 |
| 13 | 0.750 | 0.250 | answered | 1 |
| 14 | 1.000 | 1.000 | answered | 2 |
| 15 | 0.750 | 0.250 | answered | 2 |

## calculation

| Method | Mean | Eligible | Delivered | Abstentions | Errors | Calls | Tokens in / out | Provider seconds |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| subtotal | 0.000 | 76/79 | 51/79 | 15 | 0 | 0 | 0 / 0 | 0.0 |

Scoring used 34 local calls, 3881 input and 290 output tokens. Reported provider cost was USD 0.

| Question | V5 score | V6 score | V6 outcome | Nominated sources delivered |
|---:|---:|---:|---|---:|
| 1 | — | 0.000 | abstained | 7 |
| 2 | — | 0.000 | abstained | 6 |
| 3 | — | 0.000 | abstained | 7 |
| 4 | — | 0.000 | abstained | 6 |
| 5 | — | 0.000 | abstained | 7 |
| 6 | — | 0.000 | abstained | 2 |
| 7 | — | 0.000 | abstained | 1 |
| 8 | — | 0.000 | abstained | 4 |
| 9 | — | 0.000 | abstained | 2 |
| 10 | — | 0.000 | abstained | 1 |
| 11 | — | 0.000 | abstained | 1 |
| 12 | — | 0.000 | abstained | 2 |
| 13 | — | 0.000 | abstained | 1 |
| 14 | — | 0.000 | abstained | 2 |
| 15 | — | 0.000 | abstained | 2 |

## locomo

| Method | Mean | Eligible | Delivered | Abstentions | Errors | Calls | Tokens in / out | Provider seconds |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| bm25 | 0.078 | 11/11 | 4/11 | 4 | 0 | 8 | 4951 / 147 | 20.4 |
| diverse | 0.043 | 11/11 | 5/11 | 1 | 0 | 0 | 0 / 0 | 0.0 |
| hybrid | 0.071 | 11/11 | 4/11 | 3 | 0 | 8 | 4819 / 159 | 20.9 |
| semantic | 0.024 | 11/11 | 4/11 | 4 | 0 | 8 | 4607 / 234 | 26.3 |
| standard | 0.000 | 11/11 | 0/11 | 7 | 0 | 8 | 4723 / 86 | 14.9 |
| v5 | 0.015 | 11/11 | 5/11 | 1 | 0 | 8 | 3707 / 68 | 15.5 |
| v6 | 0.043 | 11/11 | 5/11 | 1 | 0 | 8 | 4763 / 407 | 33.7 |

Scoring used 0 local calls, 0 input and 0 output tokens. Reported provider cost was USD 0.

| Question | V5 score | V6 score | V6 outcome | Nominated sources delivered |
|---:|---:|---:|---|---:|
| 1 | 0.000 | 0.000 | answered | 1 |
| 2 | 0.000 | 0.000 | abstained | 0 |
| 3 | 0.014 | 0.016 | answered | 1 |
| 4 | 0.045 | 0.182 | answered | 1 |
| 5 | 0.038 | 0.143 | answered | 1 |
| 6 | 0.000 | 0.000 | answered | 0 |
| 7 | 0.020 | 0.000 | answered | 0 |
| 8 | 0.000 | 0.000 | answered | 1 |

## longmemeval

| Method | Mean | Eligible | Delivered | Abstentions | Errors | Calls | Tokens in / out | Provider seconds |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| bm25 | 0.500 | 16/19 | 11/19 | 6 | 0 | 14 | 11253 / 233 | 23.4 |
| diverse | 0.357 | 16/19 | 12/19 | 5 | 1 | 2 | 1589 / 198 | 10.3 |
| hybrid | 0.357 | 16/19 | 11/19 | 5 | 1 | 12 | 9672 / 365 | 26.4 |
| managed | 0.000 | 0/19 | 0/19 | 14 | 13 | 1 | 352 / 6 | 1.5 |
| semantic | 0.357 | 16/19 | 10/19 | 6 | 1 | 14 | 10812 / 229 | 23.0 |
| standard | 0.143 | 16/19 | 0/19 | 14 | 0 | 14 | 10910 / 84 | 19.4 |
| v5 | 0.286 | 16/19 | 12/19 | 6 | 0 | 14 | 9937 / 125 | 20.1 |
| v6 | 0.357 | 16/19 | 12/19 | 5 | 1 | 11 | 8938 / 346 | 22.6 |

Scoring used 15 local calls, 2900 input and 30 output tokens. Reported provider cost was USD 0.

| Question | V5 score | V6 score | V6 outcome | Nominated sources delivered |
|---:|---:|---:|---|---:|
| 1 | 0.000 | 1.000 | answered | 1 |
| 2 | 0.000 | 0.000 | answered | 1 |
| 3 | 0.000 | 0.000 | abstained | 0 |
| 4 | 0.000 | 0.000 | answered | 2 |
| 5 | 0.000 | 0.000 | answered | 1 |
| 6 | 0.000 | 1.000 | answered | 2 |
| 7 | 0.000 | 0.000 | abstained | 1 |
| 8 | 1.000 | 1.000 | answered | 1 |
| 9 | 1.000 | 0.000 | invalid | 0 |
| 10 | 0.000 | 0.000 | answered | 2 |
| 11 | 0.000 | 0.000 | abstained | 0 |
| 12 | 0.000 | 0.000 | answered | 1 |
| 13 | 1.000 | 1.000 | abstained | 0 |
| 14 | 1.000 | 1.000 | abstained | 0 |

The JSON record contains every arm’s numbered outcomes, per-question word counts, provider usage, and the managed ingestion measurements.
