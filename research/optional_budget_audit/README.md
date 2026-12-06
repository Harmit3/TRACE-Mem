# Optional verification budgets — retrospective diagnostic

## Question and decision

Should a learned intervention policy spend an allowance only when predicted utility is positive? The original temporal-write experiments and the merged source-intervention experiments motivate this question. This audit is **post-hoc development analysis**, not a new held-out test or a new trained model. Both cohorts have been examined before. Do not promote a policy based on this result.

## Method

Use existing paired predictions for 48 Requests and 48 Werkzeug transitions from the pinned base a86c34494691e43a15bef4cdf60da96226adf029. No upstream code, private profiles, raw transcripts, model weights, untouched reserves or new predictions are accessed. Input blob identities are in results.json. The existing Click-trained gain/harm model's frozen expected-value scores are reused without refitting. Evaluate the chronological rule "call iff score > 0 and fewer than floor(N/3) calls spent", and separately remove nonpositive-score calls from the original quota schedule. Zero is the natural break-even threshold for the original signed correctness utility, not a fitted threshold. Compare zero, all, existing fixed-call schedules and the exact uniform size-k random subset distribution. The latter counts subsets by signed net correctness, with no Monte Carlo seed or single-draw variability. The oracle is an outcome-informed upper bound for an at-most-k budget, never a deployable method.

## Results

| Cohort / policy | Calls | Correct / 48 | Repairs | Damage | Total recorded tokens |
|---|---:|---:|---:|---:|---:|
| Requests zero | 0 | 20 | 0 | 0 | 0 |
| Requests positive-only | 2 | 20 | 0 | 0 | 304 |
| Requests sequential quota | 16 | 21 | 2 | 1 | 2216 |
| Requests low-margin | 16 | 22 | 2 | 0 | 2173 |
| Requests all | 48 | 17 | 3 | 6 | 6513 |
| Werkzeug zero | 0 | 23 | 0 | 0 | 0 |
| Werkzeug positive-only | 2 | 24 | 1 | 0 | 318 |
| Werkzeug sequential quota | 16 | 26 | 4 | 1 | 2413 |
| Werkzeug low-margin | 16 | 24 | 2 | 1 | 2301 |
| Werkzeug all | 48 | 27 | 7 | 3 | 7163 |

Across both cohorts, optional spending uses 4 rather than 32 calls and 622 rather than 4629 recorded tokens (86.6% fewer), but yields 44 rather than 47 correct. It does not dominate the fixed-quota controller. Removing nonpositive-score calls discards five observed repairs and prevents two observed harms. Five nonpositive-score interventions helped on these realized outcomes. This identifies missed gains; a single beneficial outcome at a negative predicted expectation cannot establish miscalibration. Requests positive-only ties zero calls; Werkzeug gains one. The at-most-16 oracle gives 23 and 30 correct, showing limited but nonzero headroom.

Conditional on these fixed paired outcomes, random 16-call selection yields a mean net change of -1 on Requests and +1.333 on Werkzeug; the exact chance of matching or exceeding the sequential quota's observed net improvement is 0.1435 and 0.2147 respectively. At the realized two-call budget, random selection has probability 0.7793 of matching/exceeding the Requests optional result and 0.2544 for Werkzeug. These are finite-cohort randomization probabilities, not cross-project confidence intervals, independent significance tests, or proof of generalization. The exact distribution has 2,254,848,913,647 equiprobable size-16 subsets in each cohort.

## Execution and reproduction

Executed the JavaScript audit function in an isolated tool runtime against the three pinned GitHub JSON records. All 16 archived schedules matched their call counts, correctness, repairs, damage and total tokens; a three-row toy case also verified exact random-subset enumeration. A direct clone attempt in the separate Linux container failed DNS resolution; no full repository tests, local Codex/GPU training or fresh inference ran. The checked-in Node entrypoint wraps the same executed function; its filesystem CLI was not exercised in that runtime.

```sh
node scripts/research_optional_budget.cjs .
```

Run from this research branch. Prints results to stdout; does not write or replace any files. Use the recorded blob IDs to verify immutable inputs. All new files are additive; no changes to existing implementations or research records.

## PR validation on Windows

Node 22.13.0 reproduced both complete result objects at the submitted revision and after review fixes. An independent Python implementation rebuilt every schedule outcome and probability from the input rows. For a subset with g repairs, h harms and k-g-h ties its multiplicity is C(G,g) C(H,h) C(T,k-g-h). The independent counts summed to C(48,k) and matched both archived distributions and all reported tail probabilities at k=2 and k=16.

The JavaScript dynamic program visits subset sizes in descending order, so each transition uses only states from before the current item. At size j at most 2j+1 integer net outcomes exist. Its worst-case cost is O(n k²) time and O(k²) space, assuming constant-time map access. It counts outcome classes without materializing trillions of subsets. With k at most n/3 all intermediate nonnegative counts are bounded by C(n,k), so a safe final integer total suffices on these inputs. The implementation rejects larger unsafe totals and now checks token-sum overflow, archived schedule cardinalities and pinned input blob hashes. Reported probabilities are floating-point ratios of exact counts; tails include ties. The oracle optimizes correctness only. Token use varies between equal-call schedules, and a positive expected correctness change is a break-even test only when verification itself has zero utility cost.

The final full suite passed 230 tests and 36 subtests with one existing dependency warning. The initial PowerShell invocation supplied an invalid temporary path; it ran no tests and was corrected. Manuscript arithmetic passed. The archived reproduction recovered 27,000 history rows, 2,300 family rows, 230 summaries and 184 paired intervals.

## Literature and provenance

The decision to pay for an alternative predictor is related to cost-sensitive deferral (Mozannar & Sontag, ICML 2020, https://proceedings.mlr.press/v119/mozannar20b.html) and the coverage/risk tradeoff in selective classification (Geifman & El-Yaniv, NeurIPS 2017, https://arxiv.org/abs/1705.08500). Neither implies novelty of the current rule. Requests Apache-2.0 and Werkzeug BSD-3-Clause licenses verified at the respective upstream pins: https://github.com/psf/requests/blob/b25c87d7cb8d6a18a37fa12442b5f883f9e41741/LICENSE and https://github.com/pallets/werkzeug/blob/6389612fd1ee1bd93579eed5026e8fd471d04abd/LICENSE.txt. This audit reuses derived outcomes only and does not redistribute upstream source or contributor prose.

## Next experiment

Before opening a new repository cohort, freeze a calibrated cost-aware policy with an explicit abstain-from-intervention option. Fit signed gain/harm on development projects only; compare zero, exact and at-most-budget low-margin and learned policies, exact random distributions and token-normalized utility, with paired project-level uncertainty. Use prospective issue-opening queries where feasible. Preserve untouched data; do not optimize thresholds on Requests/Werkzeug. Separate task completion from file localization and keep authorization constraints hard. This is an exploratory code-localization diagnostic, not an evaluation of trajectory-dependent writes, Memora superiority or end-to-end coding tasks.

AI-assisted analysis; independent review pending.
