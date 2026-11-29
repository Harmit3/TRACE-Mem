# Try the V4 research preview

On Windows, extract the source ZIP to its own folder or use this checkout. Install CPython 3.14 if needed. From PowerShell in the folder:

```powershell
python -m trace_mem.workspace_v4 --open-browser
```

Enter a new fictional message in the inspector and choose **Find possible memories**. Check the highlighted excerpts against your text. The preview uses local rules and discards the request. Choose **Open conversational Workspace** to have a conversation and manage reviewed memories in a dedicated practice profile. Workspace has its own existing extraction and approval flow. The three comparison modes, history view, correction, forgetting, model selector, evidence inspector and token display are available there. Close the terminal with Ctrl+C when finished.

Offline preview and lookup use Python's standard library. For generated replies, start local Ollama, choose an installed conversational model and refresh discovery. The reference machine has an RTX 2060 with 6 GB VRAM and approximately 24 GB RAM. Qwen 2.5 7B Q4 and Llama 3.2 3B ran the component checks. Only Qwen ran the external reader and judge. The benchmark context was 4,096 tokens. The source ZIP includes the application and public dashboard aggregates. It does not bundle Python, Ollama, model weights or benchmark data.

If the browser does not open, visit the printed loopback URL. If the selector is empty, check `ollama list` and that the local service is running. Try offline lookup while the model is unavailable. Preview results are ephemeral. Persistent chat data is under the dedicated user profile directory `.trace-mem-v4-practice`. Deleting a managed memory cannot retract previously displayed replies or external backups.

The acquisition interface accepts a provider independently of storage and the reader. The local capability probe reported tool support for both models and advertised maxima of 32,768 and 131,072 respectively; actual usable context depends on runtime and hardware. Streaming and structured decoding are not inferred from a model name. Optional request builders for OpenAI-compatible chat completions, Claude Messages and Gemini generateContent were checked offline only. They have no active cloud transport in the preview. Review each deployment's supported model, schema and authorization before connecting it. [Ollama](https://docs.ollama.com/capabilities/structured-outputs) · [OpenAI](https://developers.openai.com/api/docs/guides/structured-outputs) · [Claude](https://platform.claude.com/docs/en/build-with-claude/structured-outputs) · [Gemini](https://ai.google.dev/gemini-api/docs/structured-output)

For external agents, use the separately installed local MCP practice service and its explicit client grants. [MCP setup](../../docs/mcp/README.md)
