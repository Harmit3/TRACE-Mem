# Windows release candidate

Extract the entire verified source ZIP into a new folder. Use Windows with CPython 3.14 x64 (tested), or Python 3.11+ with SQLite serialization and current-user DPAPI available. Run **Start TRACE-Mem.cmd**. It opens the local desk and prints a private session URL. Treat that URL like a short-lived password. Keep its terminal open. Close it or press Ctrl+C to stop. Memory lookup needs no model download.

1. In **Memory**, enter the label `workshop room` and a fictional statement. Choose **Propose**, inspect the displayed wording and **approve**. In **Chat**, ask which workshop room to use. The source, effective date and retrieval reason appear together.
2. Use a separate temporary-event label and an exclusive end date for a visit. Approving an unconfirmed proposal defers it without changing the current fact. Suggest a correction effective on a later date and approve it. Use **Timeline** to inspect both versions. Ask using the date picker or an explicit date such as “as of 2025-02-01”. Dates are effective time under present permissions. An approved backdated entry can appear in a retrospective lookup. Forgetting requires a second review and removes all versions of the label.
3. For local generation, start Ollama and check `ollama list`. Reload the desk, select an installed local model in **Settings** and switch memory lookup off. To include approved numeric fields, store a numeric-only value under an allowed label such as `duration minutes`, explicitly enable numeric/date fields in Chat, and ask about the duration. Other approved text is displayed as evidence. The desk runs one question at a time. The older persistent-conversation Workspace remains available separately from the repository.
4. In **Connect**, pair the existing unpacked extension using **Show session pairing code**. Load the ZIP's `extension` folder in Chrome or Edge developer mode. Review site, project, selections and exact draft. Insertion and capture require deliberate action. Use copy/paste when a composer cannot be verified. Never save a pairing code in Git. [Extension guide](../../docs/extension-v2/README.md)
5. For optional MCP, stop the desk, run the following commands in the extracted folder and relaunch it. The launcher prefers this virtual environment. The SDK must be installed in the service interpreter as well as the client interpreter.

```powershell
python -m venv .rc-env
.\.rc-env\Scripts\python.exe -m pip install -r requirements-mcp.txt
.\Start TRACE-Mem.cmd
```

Choose the agent and grant particular versions in **Connect**. With `$bridgePython` set to the absolute path of the virtual environment's Python, `$serverScript` to the extracted `scripts\serve_mcp.py`, and `$practiceRoot` to the RC profile, use:

```powershell
codex mcp add trace_practice -- $bridgePython -I $serverScript --bridge (Join-Path $practiceRoot 'codex.json')
claude mcp add --transport stdio --scope local trace_practice -- $bridgePython -I $serverScript --bridge (Join-Path $practiceRoot 'claude.json')
```

For the tested Codex configuration, restrict the existing server entry to `enabled_tools=["memory_recall"]` and set `approval_mode="approve"` under `[mcp_servers.trace_practice.tools.memory_recall]`. This grants one read tool access only to versions shared with Codex. Claude Code is a configuration example. [Codex reference](https://developers.openai.com/codex/config-reference)

**Storage and recovery.** The default profile is `%USERPROFILE%\.trace-mem-rc-fictional`. No private Workspace or extension profile is imported. In Settings save a protected snapshot, or enter its filename and recover to a separate folder. Stop the service and use `python -m trace_mem.release --profile "FULL_PATH_TO_RECOVERED_FOLDER"` to open the restored profile. A restored profile has new client credentials and needs fresh external grants. Timeline exports are plaintext and may retain subsequently forgotten facts. Backups likewise preserve the snapshot's historical state. DPAPI requires the same Windows user context. It does not defend against a malicious process running as that user.

**Upgrade and rollback.** Keep a snapshot. Stop the process before changing files. Extract a new source version beside the previous version. Start the new launcher with a separate practice folder first. Use the previous launcher and a separately recovered compatible snapshot for rollback. To uninstall, stop the service, remove the unpacked extension and MCP bindings, then remove the extracted source folder. Independently choose whether to retain or delete the practice folder, exported files and backups.

**Troubleshooting.** A busy port means another desk or legacy bridge may already own 127.0.0.1:38761. Stop that process before restarting. If a stale tab denies access, reopen the current private URL. If models are absent, check Ollama locally and refresh. For missing SDK support, install the pinned requirements in .rc-env. A failure to open the protected profile calls for checking the Windows account and recovering a known snapshot into a new folder.

![Fictional RC memory lookup in Edge](desk.png)
