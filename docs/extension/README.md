# Carry a reviewed memory between assistants

This Windows practice edition uses one local bridge for the extension and its MCP clients. Start with a fictional budget and try retrieving it from a second client.

## Install and connect

1. Extract the source ZIP into an ordinary user folder. Install Python 3.14 for Windows with **Add Python to PATH**. Double-click **Start Extension Bridge.cmd**. On its first run the launcher creates a user-local Python environment and installs the pinned MCP dependencies from PyPI. Keep the terminal open. If port 38761 is already in use, close the previous bridge or resolve the port conflict first.
2. Open `chrome://extensions` in Chrome or `edge://extensions` in Edge. Enable **Developer mode**, choose **Load unpacked**, and select the extracted **extension** folder containing `manifest.json`. Pin **TRACE-Mem Practice** from the extensions menu, then click its icon. Chrome for Testing and Microsoft Edge were exercised with disposable profiles.
3. Copy the session code printed by the bridge into **Session code** and click **Connect**. A green **Connected** badge confirms a successful authenticated request. After a bridge restart, pair with its new code. Keep client binding files and pairing codes private.
4. Enter a lowercase memory label such as `workshop budget`, an effective date and a short fictional passage. Check the local-storage box, choose **Save for review**, read the pending source, then **approve**. For a correction select a later effective date, enter the replacement, choose **Propose correction** and review it. Enter a date inside an older version’s interval to recall it.
5. To share with a coding client, select **Show versions**, check the specific passages and select the client. **Share checked versions** replaces that client’s selection for this label. It allows reading those exact sources and proposing changes for review. New corrections require fresh version selection. **Revoke label access** withdraws the grant. **Propose forgetting** followed by approval removes all managed versions of the label for everyone.
6. To use a website, select **Recall memory**, type your question and choose **Preview enhanced prompt**. Read the exact evidence, date and question. Choose **Copy reviewed prompt**, then paste it into the composer yourself. Only submit if you want the website to receive the draft. Previously copied or submitted text follows the destination’s retention policies.
7. For manual capture, paste up to 240 printable characters into **Exact fictional passage**. On ChatGPT, DeepSeek Chat, Claude and Gemini the extension also registers a right-click selection command for short highlighted noneditable text. It copies that selection to the review form. Source tags contain the site hostname only. Manual entry works independently of a website’s HTML or sign-in state.

![Edge extension displaying a reviewed budget and the exact prompt](msedge-practice.png)

## Connect a coding client

Use PowerShell from the extracted package folder. These commands show how to register a new stdio configuration in your own client. The startup identity comes from the binding file, outside the model’s tool inputs. Grant access in the extension before testing.

```powershell
$bridgePython = Join-Path $env:LOCALAPPDATA 'TRACE-Mem-Extension\venv\Scripts\python.exe'
$serverScript = (Resolve-Path 'scripts\serve_mcp.py').Path
$practiceRoot = Join-Path ([Environment]::GetFolderPath('UserProfile')) '.trace-mem-extension-fictional'
codex mcp add trace-practice -- $bridgePython -I $serverScript --bridge (Join-Path $practiceRoot 'codex.json')
# For a separately installed Claude Code client, use its own binding.
claude mcp add --transport stdio --scope local trace-practice -- $bridgePython -I $serverScript --bridge (Join-Path $practiceRoot 'claude.json')
```

Open a fresh client session and ask it to call `memory_recall` for the exact label. Try `memory_history` after approving and sharing a correction. A healthy service can return an empty result when a client has no matching grant. A connection error means the bridge is stopped, the binding is invalid, or the SDK environment is unavailable. The underlying independent MCP SDK sessions were tested and the installed Codex app-server successfully called the MCP tool. It retrieved the approved project and returned empty evidence for the forgotten label. Claude Code registration is a configuration example. No hosted assistant subscription is required for the SDK tests.

## Local models

For the optional **Select evidence with V5** button, start Ollama, check `ollama list`, select an installed model and use today’s date for a newly observed source. Install a missing model only if you want it, for example `ollama pull deepseek-r1:1.5b`. V5 selects authorized source IDs and returns their original text. The separate pilot measures fresh conversational answers with or without supplied evidence. The managed store is independent of either reader. A historical effective-date lookup can return a backdated source; V5 also checks when it was observed before sending it to a model.

## Privacy and compatibility

The bridge listens only on 127.0.0.1:38761. It checks the Host, extension Origin and bearer code for browser actions, and separate client credentials for MCP actions. Session storage holds the pairing code and a selection awaiting review in browser memory. The extension has no content script, cookie permission or persistent access to AI hosts. Browser match patterns express the loopback host permission; its content security policy narrows connections to the bridge port. [Chrome extension network requests](https://developer.chrome.com/docs/extensions/develop/concepts/network-requests)

The dedicated plaintext profile resides in `.trace-mem-extension-fictional` under your Windows user folder. Same-user software and backups can read it. Close tabs containing stale previews after forgetting. Clipboard history, exported text, provider logs, external websites and private evaluation observations are separate copies. Stop the bridge with Ctrl+C. Remove the unpacked extension in the extensions manager to uninstall it. No installer migrates previous profiles, publishes a server or registers a browser-store item.

Workspace and the earlier V6 practice launcher retain separate profiles. The shared bridge reuses the MCP review transactions, temporal revisions and V6 source serialization. A future opt-in Workspace client could call the same service with a scoped identity. Pointing legacy writers directly at this new profile would bypass the service boundary and is unsupported.

See [test results](results.md), the [engineering protocol](protocol.md) and the [second browser screenshot](chromium-practice.png).
