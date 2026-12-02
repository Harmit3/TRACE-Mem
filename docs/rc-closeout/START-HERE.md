# START HERE · TRACE-Mem research release candidate

TRACE-Mem keeps fictional facts you approve on your Windows computer. You can ask what was true on a particular date, see the source, correct a fact, and choose exactly which versions an extension or coding agent may read.

## First five minutes

1. Install 64-bit Python 3.14 with Python on PATH. From the tester handoff folder, open PowerShell and run the commands below. They verify and expand the original, tested ZIP into a new directory.
2. In **Memory**, propose a fictional label and value. Inspect the text before approving it. In **Chat**, ask about the label with memory enabled. Open **Timeline** to check the date and source.
3. Stop the terminal with Ctrl+C. Launch the desk again to see that approved memory persists. Keep the private launcher URL and pairing codes on your computer.

```powershell
$zip = '.\TRACE-Mem-Universal-RC-source.zip'
if ((Get-FileHash $zip -Algorithm SHA256).Hash -ne '060634474b0a59a6d119d1d308681726b212241595f717218304e12d710aae12') { throw 'Wrong source ZIP' }
python --version
Expand-Archive -LiteralPath $zip -DestinationPath .\TRACE-Mem-RC
Set-Location .\TRACE-Mem-RC
& '.\Start TRACE-Mem.cmd'
```

## Which component should I use?

| Component | What you can do |
|---|---|
| Overview and Chat | Check the connection. Look up approved facts by label or supported synonym. Switch memory off for a fresh local Ollama answer. Explicitly allow validated numeric/date fields for local synthesis. |
| Memory and Timeline | Review a proposal, record a correction or temporary event, inspect historical versions and request forgetting. Unconfirmed proposals can be deferred. |
| Connect and unpacked browser extension | Pair a local Chrome or Edge extension. Choose the site, project and individual versions. Inspect the exact draft, then copy or insert it yourself. Authenticated provider testing remains deferred. |
| MCP coding-agent connection | Give Codex selected versions through a separate local client binding. The narrowly scoped read tool worked in some real sessions. Claude Code has a configuration example and remains untested. |
| Settings | Choose an installed local model, save a protected snapshot or recover to a new profile. The source ZIP carries no model. Recovery uses the same Windows user and requires new external grants. |
| Laboratory | Try simulated histories and compare readers in an isolated temporary workspace. The V5–V8 research comparisons remain accessible in the repository. |
| Earlier Workspace and research demo | For persistent multi-conversation chat use the separate Workspace in the full repository. For the original verifier experiment use the offline replay demo and reproduction instructions. Their profiles are separate from the RC desk. |

The launcher starts a loopback-only, current-user DPAPI practice service. The stable desk displays ordinary saved text locally. Open-ended generation from arbitrary stored passages remains restricted after a stored instruction changed a model answer. Copies, backups, exports and text already sent to a provider can survive forgetting.

**Optional MCP installation** from the extracted folder, after stopping the desk:

```powershell
python -m venv .rc-env
.\.rc-env\Scripts\python.exe -m pip install -r requirements-mcp.txt
& '.\Start TRACE-Mem.cmd'
```

The unpacked extension folder is `extension`. Use the RC launcher's **Connect** tab for the pairing code. The detailed guide includes exact MCP binding commands, upgrade, rollback and uninstall instructions. [RC installation guide](https://github.com/Harmit3/TRACE-Mem/blob/6b64286809554a1b8ff098819d013c967aaa0e5d/research/universal_rc/guide.md) · [Supported capabilities and limitations](https://github.com/Harmit3/TRACE-Mem/blob/6b64286809554a1b8ff098819d013c967aaa0e5d/research/universal_rc/acceptance.md) · [Full repository and earlier tools](https://github.com/Harmit3/TRACE-Mem/tree/6b64286809554a1b8ff098819d013c967aaa0e5d)
