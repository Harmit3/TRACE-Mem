# Try the V7 fictional memory lab on Windows

1. Extract the entire practice source ZIP into one folder. Use an existing installation of Python 3.11 or newer and Ollama. Open PowerShell there and run `python --version` and `ollama list`. The tested tag is `qwen2.5:7b-instruct-q4_K_M`. The launcher does not download models.
2. Double-click **Start V7 Practice.cmd**. From PowerShell the equivalent command is `python -m trace_mem.memory_lab --v6`. The existing opt-in practice switch enables the experimental choices. The server binds to loopback and prints its local address. If no window opens, paste that address into a browser.
3. Keep a built-in question, seed and horizon. Select **V7 experimental context**, choose the installed model, check the fictional-source approval and run. Compare the original history bytes, provider input and output tokens, elapsed time, answer and sources in the inspector. Source IDs identify what the reader saw. An ID alone does not establish that the reader used the source correctly.
4. Select **V7 comparison with memory off** and run again with the same settings. This sends the question and instructions with an empty evidence list. The Standard control instead supplies recent eligible messages. Results are exportable locally.
5. Close the terminal or press Ctrl+C to stop. If discovery fails, start Ollama, check the model tag and reload. If V7 rejects a custom history, use a built-in task. The production-reader safety probe found that an embedded instruction could control the answer. Custom text stays disabled in V7 practice.

The package runs the lab and existing fictional practice desk. The full repository contains the research runners. Separate browser extensions, authentication, MCP host installation and private profile migration are outside the practice launcher. Existing Extension V2 remains available with explicit external preview and approval. Authenticated website acceptance is deferred.

![Windows Edge inspector on a generated fictional history](inspection.png)
