# Start here for the academic demo

**The experiment you can show is about deciding when an assistant should double-check a change.** Imagine you tell it your office moved, then mention another place you might move next year. Accepting both statements would make the current office wrong. Checking everything costs time. TRACE-Mem tests different ways of spending a fixed number of checks.

Use the December 6 submission revision `c7995b4733262be2ceb5b1143cc754ee496c6abf` on main. With Python installed, the extracted demo and numerical reproduction run offline. On a second PC, extract the source ZIP, open the folder containing `README.md`, and start PowerShell in that folder. [Download the pinned source ZIP](https://github.com/Harmit3/TRACE-Mem/archive/c7995b4733262be2ceb5b1143cc754ee496c6abf.zip)

## Practice the demo in five minutes

From a PowerShell window in the candidate checkout, run:

~~~powershell
python -m trace_mem.demo --port 8766
~~~

Open [the local demo](http://127.0.0.1:8766). If the demo is already running, open that address directly. In **Replay lab**, choose **B3** and allow **one** check. B3 spends its check on the first eligible conflict. “Replay through” means how much of the story the assistant has seen. “Query day” means the date you are asking about.

| What to try | What you should see | Why it matters |
|---|---|---|
| Replay through day 3, query day 3 | Maple Studio, one check spent | The verified move updates the present office. |
| Replay through day 5, query day 1 | Cedar Hall | An earlier answer can still be correct for its own date. |
| Replay through day 4, query day 4 | Maple Studio, the latest proposed change deferred | A tentative move does not displace the confirmed one. |
| Replay through day 2, query day 2, then replay through day 5 while keeping query day 2 | The Blue envelope note disappears from the historical view | A deletion applies even when looking back. |
| Set the cap to zero, replay through day 5, query day 5 | Cedar Hall | In this example, missing the verification leaves stale memory. |

The claims and verifier responses in this demonstration are scripted. The experiment plotted in **Archived results** used separately recorded local-model verification. The live demo HTTP interface returned the expected values for all five comparisons on the candidate machine.

## The one figure to understand

Open **Archived results** and compare the two 50% budget conditions. Each policy below used exactly 250 verification calls. The score is the fraction of **600 current-memory checks** passed across 100 synthetic histories in ten design families. It measures the stored state. An assistant can store the right fact and still answer a question incorrectly.

| How the policies see the history | Learned policy (T2) | Paced heuristic (H-paced) | Check earliest (B3) |
|---|---:|---:|---:|
| Each decision changes what the policy sees next | 72.3% | 65.7% | 68.7% |
| Each policy receives the same precomputed conflicts | 56.8% | 68.2% | 59.3% |

The learned-minus-paced difference changed from +6.7 percentage points (95% paired family-bootstrap interval +0.7 to +12.3) to −11.3 (−16.3 to −6.3). On the fixed stream, a conflict can refer to a memory that an earlier decision already changed. T2 recorded 94 stale targets and H-paced recorded 70. Several things change together between the replay modes, so the study cannot assign the whole reversal to stale targets. Checking earliest was competitive, especially at smaller budgets. At 50% the interval for T2 versus B3 in chronological replay included zero.

Use the [original table and definitions](step30_controller_reevaluation.md), [paired figure](step30_artifacts/paired-intervals.png), [uncertainty about future opportunities](step31_verification_robustness.md) and [claim-to-evidence index](../research/final_claim_index.md). The existing [independent research manuscript](../research/publication/conference.pdf) and [supplement](../research/publication/supplement.pdf) document this methodological finding. External conversational performance and publication acceptance remain unestablished. The ten-history chronological short-answer sample gave T2 2/10 and H-paced 4/10.

## Verify the numbers

~~~powershell
python -m scripts.verify_manuscript
$out = Join-Path $env:TEMP ("trace-mem-reproduction-" + [guid]::NewGuid())
python reproducibility/reproduce.py --output $out
~~~

On a detached Windows checkout of the December 6 revision, the manuscript numerical checks passed. Independent aggregation code reproduced 27,000 history rows, 2,300 family rows, 230 summaries and 184 paired intervals from archived observations. Under Python 3.14.0 the full suite passed 230 tests and 36 subtests with one dependency deprecation warning. Eight scripted replay checks passed. A live launch from the same revision served the current and historical offices and the archived cohort over loopback. This is an arithmetic reproduction. Independent replication with new histories is pending.

## What the students still own

- Write the assessed report and prepare the presentation in the group's own words. Explain the question, the two replay designs, the equal spending, the reversal and the counterevidence. Attribute software and research assistance. Use the numerical references above to check the finished draft.
- For graduate CS9548 the published outline specifies a report due **December 22, 2026** and a roughly **10-minute group presentation in the last week of classes**. Check the team's current Brightspace brief for its slot, exact submission time and any revised deadline. A nearer instructor or team deadline takes priority. [Course outline, §5](https://www.csd.uwo.ca/undergraduate/current/courses/CS-4451-9548-Fall-2026-Redacted.pdf#page=3)
- A group member should run the demo on their separate Windows computer and record the revision, Python version and observed outputs. The available demonstration was verified on the existing development PC. Group approval, checking the students' final report and submission are pending.
