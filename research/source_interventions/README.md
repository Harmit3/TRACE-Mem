# Source retrieval and intervention transfer

## Research log

This cycle built on 71d9f9b. The [protocol](protocol.md) froze a comparison of parent-source and change-history retrieval before the new model outcomes. Click supplied 48 training and 24 calibration tasks. The source index used only files present before the change. The local Qwen checkpoint scored a six-file shortlist. No upstream code was executed. The old research artifacts and application remained separate.

- On 48 previously unseen Requests transitions, history alone placed a changed file in the top six 41 times, versus 44 with whole-file BM25 and 46 with reciprocal-rank fusion of history, whole files and 40-line chunks. Mean recall at three was .594, .557 and .661 respectively. Against whole-file BM25 the paired block-bootstrap difference interval was [.030,.191]. Against history it was [-.010,.160]. History plus whole-file BM25 achieved .734, so adding another view did not consistently help.
- A standardized logistic model each for gain and harm estimated the value of a second opinion as P(gain) minus P(harm). Separate calibration on 24 tasks improved gain Brier from .069 to .059 but worsened harm Brier from .138 to .147, trailing the prevalence control (.114). On Requests, zero calls yielded 20/48 correct and accepting every call yielded 17/48. At exactly 16 calls, random and earliest each scored 18, low margin 22, learned batch and sequential policies 21, and the downstream-aware policy 20. The last policy added a ridge estimate of a quarter-weighted next-task cache benefit, increasing next-task hits from seven at zero calls to nine. This simulates cache reuse and does not measure patch completion.
- The [prior-miss diagnostic](followup.md) verified all 31 original pytest query hashes and all original shortlist hits. Of 13 missing candidates, both whole-file and full fusion recovered ten. Whole-file retained 17 of 18 previously reachable cases, fusion 16. Final hit counts were 27 and 26 versus 18 originally. Full fusion improved recall at three from .461 to .649. These issue titles are examined development data.
- On unseen Werkzeug, the learned sequential 16-call schedule produced 26/48 correct versus 23 at zero calls. The [post-call guard](override-protocol.md) matched accepting every recommendation in that schedule. It retained four gains and one harmful override. Requiring both text rankers to favor the recommendation prevented the harm but lost three gains, yielding 24/48. Only the selection policy reduced call expenditure.
- On ten natural review replies in seven pandas pull requests, no calls yielded five correct antecedents. Three calls under the learned sequential policy yielded six, as did three random calls. Recency alone placed the actual antecedent in the first six on all ten. This cohort does not establish a general conversation-memory benefit. The original public API query returned two 502 errors. The alternate window was locked before prediction. An arm-name mismatch interrupted the first scoring pass; the recovered version checkpoints numeric observations before computing metrics. Reported latency/tokens describe the retained pass only.

## Reproduction

Run from the research checkout with local Ollama Qwen2.5 7B Q4, seed 73, context 2048. Click and Werkzeug are BSD-3-Clause, Requests Apache-2.0, pytest MIT. See each protocol and script for pinned revisions. Inputs use read-only public repository metadata and source as of the parent commit. Public contributor text is excluded from the tracked output. Provide fresh output filenames for reruns.

~~~text
python -m scripts.source_interventions click CLICK click.json
python -m scripts.source_interventions requests REQUESTS requests.json
python -m scripts.source_utility click.json requests.json transfer.json
python -m scripts.source_pytest_probe PYTEST pytest.json
python -m scripts.source_override CLICK WERKZEUG click.json werkzeug.json
python -m scripts.source_conversations click.json conversations.json
~~~

Click used 10,530 input / 144 output tokens across 72 valid calls, with 20.42 seconds cumulative call time. Requests used 6,397 / 116 across 48 calls in 10.79 seconds; two unparsable answers fell back to the initial choice. Detailed expenditures and failure-inclusive results are in the JSON records. The strong baseline and cohort dependence argue for keeping this research isolated from the product. Independent review is pending.
