# Steward, author and reviewer instructions

Use separate access-controlled directories outside Git. Assign each independent author an opaque cluster ID. Give authors only the supported operations, grant rules and fictional-data constraint. Ask for naturally phrased histories with dates of observation, effective dates, independent transactions, ambiguous revisions and explicit source-level allow/deny decisions. Do not show prior questions, predictions, policy identities or annotated evidence nominations. Do not copy private histories. A second person checks chronology, arithmetic, ambiguous cases and overlap before data freeze.

The steward keeps four sets separately: authorized history and questions for inference, source-level grants and provenance, expected answers with acceptable variants/required abstentions, and blinded predictions with a sealed arm mapping. Record the file hashes, frozen commit, model digests, study roles, terms and funding before execution. Capture scorer decisions and amendments in an append-only log. Exclude a defective question only by predeclared rule and disclose its original score.

**Input form, one JSON object per line.** Use history (independent cluster), question_id, question and authorized_context. Store expected answers separately keyed by history and question_id, including effective date, monetary scope, required sources, accepted variants, abstention reason and approval identity. Predictions use history, question_id, arm and answer. Never feed keys into retrieval, prompts or grants.

**Review form.** Each of two reviewers independently reads the question, authorized evidence and blinded answer. Mark semantic as 1 only for a fully supported response, 0 otherwise, and give a reason. Distinguish supported paraphrase, missing detail, unjustified abstention, unsupported factual claim, incorrect time, partial sum and privacy violation. Flag a defective reference or inadequate review context for the steward. Blinded V8 packets cover four fixed-evidence arms; full database answers require different evidence and are outside that packet.

**Adjudication form.** For each disputed blind_id only, record semantic (0 or 1) and a nonempty rationale. Adjudicator receives the question and both anonymous rationales before learning system identity. A separate steward controls the unblinding key. Use an empty adjudication file if all reviewers agree. Verify reviewer independence and retain signed decisions separately from the repository. The script validates record structure; it cannot verify that a human made a judgment.

```powershell
python -m scripts.rc_review blind INPUTS.jsonl PREDICTIONS.jsonl NEW_REVIEW_FOLDER
python -m scripts.rc_review score REVIEW_FOLDER ADJUDICATION.jsonl typed sql
```

For V8 development disagreements the prepared local folders are under `results/universal-rc/v8-review/blind`. Deliver only one reviewer's form to that reviewer. The steward alone retains mapping, predictions and keys. To regenerate into an empty output directory from the V7 SQLite snapshots run `python -m scripts.rc_v8_forms`. No unblinded file is sent automatically.
