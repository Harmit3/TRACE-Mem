# Run the Memory Laboratory

On Windows, open the extracted experimental source folder and double-click **Start Memory Lab.cmd**. In a checkout, the same launcher lives in the repository root. The launcher expects Python 3.14 on PATH, local Ollama running and an installed conversational model. The reference hardware has 24 GB RAM and an RTX 2060 with 6 GB VRAM. The lab uses lexical retrieval and does not require a MiniLM download. From PowerShell you can also run:

```powershell
python -m trace_mem.memory_lab
```

1. Select a horizon, message count, seed and model. Begin with **12 · short control**, **One month**, seed **23**, and **Current residence**. Read the approval checkbox before running. The lab uses a dedicated temporary fictional database. The simulation changes dates inside the experiment.
2. Select **Run experiment**. After completion, read the answer, expected answer, scoring result, evidence IDs, database size, latency and provider token counts. Open the timeline to see the original text, ingestion order, observed date, effective date, rule classifications and exclusions. The fixture supplies event dates, correction links and deletion decisions. Rules do not independently discover these controls.
3. Hold all settings constant and switch modes. Standard uses recent eligible messages, RAG ranks words with BM25, and the experimental mode combines lexical rankings across question parts with bounded arithmetic or ID selection. Each uses the same selected model, active 4096-token configuration, 2600-byte evidence envelope and eight-passage limit. Deterministic arithmetic uses zero generation tokens.
4. Try **10,000 messages**, **Ten years**, and another seed. For a personal fictional example choose **Write my own**. Enter the message and question. An optional expected phrase stays in your browser until the answer arrives and is used only for a case-insensitive phrase check. Generated-task scores also use a simple phrase or abstention check. A pass can miss errors elsewhere in a response. The source data is discarded at the end of each UI run. Export a local JSON report before closing.
5. **External benchmarks** displays archived research results with separate metrics for each dataset. These are distinct from the experiment you just ran. Simulating ten years does not demonstrate ten-year physical durability.

![Fictional setup in the running laboratory](lab-setup.png)

![Measured result in the laboratory](lab-result.png)

For persistent manually reviewed practice, use `python -m scripts.reader_practice_v5`, type `help`, and use `add`, `list`, `ask`, `correct`, `date`, `model` or `forget`. Data lives under the dedicated `.trace-mem-v5-fictional` user folder. This CLI can use cached MiniLM when the optional local dependencies are available. The laboratory browser and the CLI have separate stores. Existing external MCP clients continue using their dedicated grants and practice profile.

If no model appears, run `ollama list`, start Ollama, and reload the lab. A source-only installation needs Python; it is not a standalone Windows binary. Stop the loopback server by pressing Ctrl+C in its terminal.
