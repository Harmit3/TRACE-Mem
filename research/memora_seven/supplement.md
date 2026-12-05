# Supplemental analyses

## Descriptive task breakdown

| Task | Questions | V5 mean FAMA | First-passage mean FAMA |
|---|---:|---:|---:|
| reasoning | 35 | 0.1333 | 0.0190 |
| recommending | 35 | 0.1205 | 0.0814 |
| remembering | 35 | 0.2069 | 0.1652 |

## Frozen intervention schedules

| Plan | Total V5 opportunities used | Mean FAMA | Improved questions | Harmed questions |
|---|---:|---:|---:|---:|
| zero | 0 | 0.0886 | 0 | 0 |
| earliest | 35 | 0.1267 | 11 | 1 |
| random | 35 | 0.1068 | 4 | 3 |
| margin | 35 | 0.1076 | 11 | 7 |
| learned | 35 | 0.1230 | 10 | 3 |
| all | 105 | 0.1536 | 32 | 15 |

Each intermediate policy had five opportunities on each of seven personas. Each selected question uses its locked V5 outcome. Gains and harms compare per-question FAMA against its first-passage answer. No calls were repeated for this replay. The random arm is a single seeded draw. Held-out Memora scoring labels and predictions were excluded from scheduling. The policy learned file-localization utility on Click; moving to fractional FAMA on conversation answers changes the prediction target.

[Schedule protocol](selection-protocol.md) · [Frozen schedules](schedules.json) · [Policy results](selection-results.json)
