# Try Universal V6 on Windows

Extract the entire source ZIP into a new folder. Install Python 3.14 and start local Ollama. Open PowerShell and run `python --version` and `ollama list`. The tested chat model is `qwen2.5:7b-instruct-q4_K_M`. If it is missing and you want to download it, run `ollama pull qwen2.5:7b-instruct-q4_K_M`. The archive contains application source and guides. Model weights require separate disk space and their own license.

Double-click **Start V6 Practice.cmd**. Keep the terminal open while you use the browser. If the browser stays closed, paste the printed loopback address into Edge. If the model selector is empty, start Ollama and reload. Press Ctrl+C in the terminal to close the server.

## Compare simulated histories

Choose 12 messages, one month, seed 23, current residence and your installed model. Select **V6 · concise cited answer**, authorize the fictional simulation and run it. The timeline shows saved events, the evidence section shows the passages selected under the byte limit, and the answer shows what the model produced. A source match alone does not establish a correct answer.

Keep settings fixed to compare methods. Change the seed for an independent simulated history, or choose up to 10,000 messages across ten simulated years. Try a historical date, temporary visit, spending or forgetting task. For **Write my own**, enter a fictional passage, question and optional expected answer. V6 compares normalized whole answers. It can penalize a correct paraphrase. Exported reports contain your fictional inputs and answers. Each simulation uses temporary storage.

## Practice across restarts

1. Select **Persistent practice**. Enter the label `workshop`, the passage “The workshop label is amber.” and yesterday’s effective date. Check the authorization box, propose the passage and click **approve**. Select **Show saved history**.
2. Close and relaunch the server. Open persistent practice and show the same label’s history. Choose Qwen 2.5, use today’s date and ask “What is the workshop label?” Inspect the retrieved passage alongside the answer. Stored passages survive a model change. Answer quality depends on the model.
3. Enter “The workshop label is violet.” with today’s date, propose a correction and approve. History retains the dated change. A query can use a record only once its observation and effective dates permit it. Backdating an entry today does not simulate observing it yesterday.
4. Propose forgetting the label and approve. Show history and ask again. The managed store removes the label’s evidence and stale proposals. Browser exports, backups, screenshots and any external model logs have their own retention.

Use invented passages only. The dedicated current-user folder `.trace-mem-v6-fictional-practice` contains a local SQLite database. This experimental store is plaintext. Anyone with access to that account or its backups may read it. The launcher binds the server to loopback. Keep the app and Ollama local. Each practice question grants access to one label and at most one eligible version. Review proposals before approval.
