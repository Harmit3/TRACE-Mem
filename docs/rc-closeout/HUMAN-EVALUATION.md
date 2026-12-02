# Independent human evaluation · steward runbook

## Assignments and separation

Assign a human history author, independent key checker, inference operator, two independent semantic reviewers and a separate adjudicator. Record roles and conflicts privately. Clear institutional, privacy and research permissions before formal collection. A group member who only installs the app supplies installation evidence. That activity does not constitute independent scientific validation.

Use the sealed [protocol](../../research/universal_rc/protocol.md). Plan 40 independent families and cluster by author if one person contributes multiple histories. Below 40 independent clusters the protocol permits descriptive reporting only. Keep the original external benchmark reserves sealed. Use newly authored fictional histories for this study.

| Directory / recipient | Contents |
|---|---|
| Author → steward | Fictional chronological source ledger, separately supplied per-source grants, questions, separately sealed answer key |
| Inference operator | Frozen approved source projection, history/cluster ID, question ID, question, effective cutoff, agreed method configuration |
| Reviewer A or B | Only their own blinded form and reviewer instructions |
| Adjudicator | Only disputed questions, authorized context, anonymized candidate, both rationales and a blank decision |
| Steward | Role log, key, hashes, blinded arm mapping, completed forms, adjudications and final results |

Give recipients disjoint folders or accounts. Never mount the steward directory in inference, use a benchmark annotation to choose grants, or send the master packet to reviewers. Do not share prior results or method-specific explanations with independent authors. Use the author-only instructions in the separate packet.

## Freeze, run, judge

1. Before inference, the steward records the protocol and RC commit, independence/eligibility decisions, cluster assignment, model digests, matched budgets and predeclared exclusions. Freeze and separately hash the authored source ledger, permission manifest, approved inference input and checked answer key. A SHA-256 hash of the key may appear in the private run manifest. Its contents remain with the steward.
2. The inference input is JSONL with exactly `history`, `question_id`, `question`, `authorized_context`. For scoring, use history as the independent cluster identifier and make question IDs unique within that cluster. The steward applies grants and temporal rules before exposing an evidence payload. Methods must share the declared evidence scope. Record each method's output as JSONL with `history`, `question_id`, `arm`, `answer`; retain failures and abstentions. Freeze predictions before adjudication.
3. From the full repository, generate two role-specific packets using the following commands. Uppercase filenames stand for private paths chosen by the steward. Use a new output directory.
4. Each reviewer works alone and returns their own completed form. After both reviews are locked, prepare the disagreement packet, have the adjudicator complete it, and run the paired scoring command. Human signatures, eligibility and reference disputes stay in the private steward record.

```powershell
python -m scripts.rc_review blind INPUTS.jsonl PREDICTIONS.jsonl REVIEW_FOLDER
python -m scripts.rc_adjudicate REVIEW_FOLDER INPUTS.jsonl PREDICTIONS.jsonl DISPUTES.jsonl
python -m scripts.rc_review score REVIEW_FOLDER COMPLETED-DISPUTES.jsonl typed sql
```

The scorer reads the final `blind_id`, binary `semantic` and nonempty `reason` from the adjudication file. Use a zero-line file if there are no disagreements. Report all omissions, unsafe disclosures, unsupported operations and defective references. Never edit a frozen source or answer to improve the score.

**V8 retrospective.** The two existing packets each contain the same 80 previously locked fictional development predictions in blinded form. The four arms are paired on evidence. The steward retains the original inputs, predictions, answer keys and mapping locally under `results/universal-rc/v8-review`. The group member's tester ZIP omits those files. A review of V8 disagreements remains development evidence even when completed by independent people.
