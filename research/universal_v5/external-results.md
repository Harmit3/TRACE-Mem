# External transfer and accelerated-time pilot

The evidence-ID reader improved Memora development FAMA under reviewed permissions. Its advantage did not consistently transfer. On LongMemEval it tied hybrid RAG; on LoCoMo all five methods earned very little partial credit. These are independently developed benchmarks. The pilots, local model choices and analysis were conducted by TRACE-Mem on development samples.

| Condition | LongMemEval correct / 14 | Annotated turn hits / 19 | Abstentions | LoCoMo mean official QA score / 1 | Annotated turn hits / 6 | Abstentions / 4 |
|---|---:|---:|---:|---:|---:|---:|
| Standard bounded recent history | 2 | 0 | 14 | .000 | 0 | 3 |
| BM25 | 2 | 11 | 8 | .013 | 3 | 1 |
| Semantic | 3 | 10 | 8 | .005 | 2 | 1 |
| Hybrid | 4 | 11 | 7 | .011 | 3 | 1 |
| TRACE transcript diagnostic | 4 | 12 | 6 | .014 | 3 | 0 |
| TRACE managed | 0 | 0 | 1 completed abstention, 13 incomplete | — | — | — |

All 70 LongMemEval transcript predictions and 20 LoCoMo predictions completed; there were zero invalid reader responses. LongMemEval includes two questions designed for abstention. The managed result counts every selected history. The one fully ingested history used a source-verified projected memory; the preceding extraction budget left the other 13 incomplete. Raw transcript arms were research diagnostics with a broader access policy than managed memory. Earlier Step 32 Reader V2 scored 3/14 with BM25 and 2/14 with MiniLM. The V5 pilot used native integer evidence selection on the 14 previously examined histories; only their locked IDs were opened for scoring. Official LongMemEval prompts were adapted to the local Qwen judge. No new reserve history was evaluated.

LoCoMo used conversation conv-26 and four metadata-selected question positions. The other nine complete conversations remain outside development. Only timestamped turns, speaker names, source IDs and question strings entered inference. No captions, image downloads, category labels or annotated evidence entered retrieval. The pinned official QA function applies category-dependent normalized stemmed token F1, multi-answer partial credit or adversarial abstention checks. The reported number is a mean QA score. Exact source passages can be relevant yet much longer than a reference answer, which reduces token precision. This is a plausible mechanism; these four questions cannot isolate its contribution or establish a ranking.

The LoCoMo diagnostic initially reused a V4 parent-deduplication heuristic that interpreted colons in dialog IDs as child markers. Before opening scores we preserved those predictions, replaced that ranking with ordinary reciprocal rank fusion on full IDs, and repeated the four hybrid questions only. Published hybrid results use the corrected calls. The initial pass used 20 provider requests and 9,147 input / 170 output tokens. Repair added four requests and 1,869 / 28 tokens. LongMemEval used 69 actual requests plus two cache hits (47,326 / 542 tokens); its judge used 18 requests plus nine hits (8,725 / 36 tokens). Stage durations include CPU retrieval, provider work and competing local processes; they are not isolated hardware benchmarks. Per-mode totals include candidate-text bytes processed; prediction file size measures serialized private output. [LongMemEval details](longmemeval-summary.json) · [LoCoMo details](locomo-summary.json)

LoCoMo is by Adyasha Maharana and colleagues, released in snap-research/locomo under CC BY-NC 4.0. The pinned corpus, license and official scoring file remain local. Only aggregate measurements are distributed. [Upstream data format](https://github.com/snap-research/locomo/tree/3eb6f2c585f5e1699204e3c3bdf7adc5c28cb376) · [License](https://github.com/snap-research/locomo/blob/3eb6f2c585f5e1699204e3c3bdf7adc5c28cb376/LICENSE.txt) · [Official scorer](https://github.com/snap-research/locomo/blob/3eb6f2c585f5e1699204e3c3bdf7adc5c28cb376/task_eval/evaluation.py)

## Accelerated-time laboratory

| Fictional history | Task | Qwen standard / RAG / TRACE |
|---|---|---|
| 12 messages, one month, seed 23 | Current residence | Pass / pass / pass |
| 100 messages, one year, seed 24 | Expenses | Fail / fail / pass |
| 1,000 messages, five years, seed 31 | Historical residence | Pass / pass / fail |
| 10,000 messages, ten years, seed 38 | Current residence | Fail / pass / pass |

Thirteen comparisons reopened four SQLite histories in fresh Python processes. The profile checksum remained identical across reopen and model switching. The ten-year history held 830,962 bytes of retained message text and a 1,220,608-byte SQLite file. Qwen TRACE used 288 input and seven output tokens; Llama TRACE used 284 and six and failed the same check. Prompt counts cover the context actually sent. The full history was not tokenized with each model. The short control and historical cutoff can leave enough information in recent context for Standard to succeed. Simulated elapsed time does not establish multi-year storage durability. The browser runs a lightweight lexical comparison, distinct from external MiniLM experiments. The archive includes measurements for all 13 runs. [Laboratory measurements](lab-pilot.json) · [Screenshot walkthrough](guide.md)

## Reproduction sequence

Use the pinned licensed data and private reviewed grants from the original studies. New runs require fresh ignored result directories. From the research checkout run the modules below in order. Keep diagnostic private logs outside public artifacts.

```powershell
python -m scripts.components_universal_v5
python -m scripts.evaluate_universal_v5
python -m scripts.score_universal_v5
python -m scripts.diagnose_universal_v5
python -m scripts.external_v5
python -m scripts.score_external_v5 locomo
python -m scripts.score_external_v5 longmemeval
python -m scripts.lab_pilot_v5
python -m scripts.publish_universal_v5
python -m scripts.browser_lab_v5
```

External evaluation needs the offline MiniLM checkpoint, torch, transformers, psutil, and the installed local Qwen model. The official LoCoMo scorer additionally needs regex, numpy and NLTK PorterStemmer (tested with NLTK 3.10.4). Place the pinned upstream data and metric under the ignored results/universal-v5/locomo directory as data.json and evaluation.py. Keep LICENSE.txt alongside them. Historical LoCoMo repair calls are overhead from this development run; current source uses the corrected hybrid ranking on its first pass.
