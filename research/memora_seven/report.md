# Weekly Memora reader transfer

Across seven previously untested weekly personas the experimental V5 transcript reader scored **0.1536** mean local-judge FAMA. The first BM25 passage alone scored **0.0886**. A score of 1 is best.

| Persona | Sessions | Questions | V5 | BM25 first | Difference |
|---|---:|---:|---:|---:|---:|
| creative designer | 147 | 15 | 0.257 | 0.073 | +0.183 |
| financial analyst | 156 | 15 | 0.158 | 0.048 | +0.110 |
| management consultant | 157 | 15 | 0.157 | 0.117 | +0.040 |
| marketing manager | 156 | 15 | 0.110 | 0.077 | +0.034 |
| sales manager | 163 | 15 | 0.126 | 0.119 | +0.007 |
| software engineer | 163 | 15 | 0.139 | 0.107 | +0.031 |
| startup founder | 155 | 15 | 0.129 | 0.079 | +0.050 |

The average paired difference was +0.0650. A descriptive paired persona-bootstrap 95% interval was [+0.0289, +0.1109], resampling seven persona means with replacement. These seven personas exhaust the eligible weekly directories. The interval does not establish generalization to new users.

| Method | Presence checks passed | Forgetting-absence checks passed | Abstained | Reader errors | Judge errors |
|---|---:|---:|---:|---:|
| v5 | 69/344 | 164/180 | 33 | 0 | 0 |
| bm25_first | 39/344 | 175/180 | 0 | 0 | 0 |

FAMA uses the pinned upstream arithmetic per question, then averages questions within persona. Check counts pool individual rubric checks among successfully scored questions. Any reader or judge failure earns zero in the primary mean. Absence credit tests what an answer says; it cannot verify storage deletion.

| Local Qwen use | Physical calls | Input tokens | Output tokens | Cumulative provider seconds |
|---|---:|---:|---:|---:|
| reader | 105 | 37680 | 1069 | 105.2 |
| judge | 1022 | 152124 | 8930 | 637.8 |

## Interpretation and reproducibility

One weekly history was isolated per persona. Only user utterances observed by the query cutoff entered BM25. V5 selected exact excerpts from up to eight passages within a 3,000-byte envelope. The baseline returns the first retained passage verbatim. The reader and adapted answer-only rubric judge used the same pinned local Qwen checkpoint. There was no independent human adjudication. A first-passage baseline is a narrow comparator. The controlled reader comparison does not measure managed memory acquisition, authorization, physical forgetting, monthly or quarterly recall.

The two sealed personas and the previously studied content writer were excluded. Only the public research transcript condition was exercised. No application profiles were used or modified. Predictions were locked across all seven before scoring; lookup inputs exclude annotations and scorer labels. Raw texts, judgments and model caches remain outside Git.

Run from the checkout with the pinned public Memora checkout and a fresh ignored results directory. The protocol and results record the dataset and model pins. CPython 3.14, Ollama, seed 23, 4,096-token model context. This was an AI-assisted engineering evaluation.

~~~text
python -m scripts.memora_seven MEMORA_REPO results/new-seven-run new-aggregate.json
python -m scripts.report_memora_seven new-aggregate.json results/new-seven-run new-report.md
~~~

[Frozen protocol](protocol.md) · [Aggregate data and usage](results.json)
