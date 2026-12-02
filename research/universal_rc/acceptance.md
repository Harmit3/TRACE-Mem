# Release acceptance and implementation inventory

The supported configuration uses one loopback desk and bridge on port 38761, one new Windows current-user DPAPI fictional profile, reviewed versions and explicit external grants. Existing profiles remain separate. The repository retains all historical entry points for reproduction. The source ZIP contains the practice runtime, selected evidence and operating instructions. The full research repository supplies the experiment runners.

| Component / boundary | Status | Implementation, dependency and evidence |
|---|---|---|
| Local desk, navigation, review, corrections, timeline, export | Verified on Windows | release.py → practice_v6 → shared_bridge / mcp_store → sealed_practice. Edge exercised the desk across process restart. |
| Historical and current answers | Verified for label lookup | Effective-date SQL, current grants, source wording and provenance. The lookup uses limited synonyms, not general intent inference. |
| Model selection and memory controls | Verified interfaces | workspace_chat discovers installed non-cloud Ollama tags. No-memory chat sends an empty evidence list. Explicit typed synthesis reuses workspace_types numeric/date validation and rereads grants before sending. Quoted arbitrary passages stay local in this path. |
| Scoped local bridge and MCP | Verified | One service serializes desk, owner and MCP operations. memory_recall requires the client's version grant. Separate stdio client verified correction, restart, history, revocation and forgetting against the protected RC. |
| Browser extension | Verified on local fixtures | Manifest V3, panel.js, practice.js and worker.js. Appropriate origin, per-site/project version grant, explicit preview, recheck before insertion/copy. Four fixture DOM adapters exercised. Actual native permission prompts can require a user gesture. |
| Hosted ChatGPT, Claude, Gemini, DeepSeek | Blocked on deferred authenticated acceptance | No real authenticated conversation or covert access attempted in this cycle. |
| Codex / Claude Code | Verified for one of two fresh Codex conversations; Claude Code untested | Scoped isolated configuration and genuine local model turn. Remaining tested turn gave an incorrect answer without a read. Claude command unavailable. |
| Source-first memory and deferred enrichments | Verified in research pipeline | source_v6.Occurrences → transactional manifest / projections → reviewer grants. Raw permissible source survives classification failure. The protected service retains reviewed verbatim value, source, version and effective/observation metadata. No second V6 bulk database is attached to the desk. |
| Protected storage, backup and recovery | Verified with Windows DPAPI | Serialize in memory, write under lock and atomically replace. Corruption, transaction rollback, restoration to a new profile with new bindings, and removal of old grants covered. |
| Original temporal engine and controller | Verified reproduction on original tasks | memory.py transitions and original controller weights stay frozen. No validated verifier feature stream for desk lookups. |
| V5 evidence-ID reader | Experimental | Strongest measured Memora comparator. Source-selection and copied passages do not guarantee a complete answer. |
| V6/V7 generators, V8 typed reasoning and SQL arithmetic | Experimental; arbitrary stored-passage synthesis blocked | V7 followed an embedded instruction. V8 handles strict dated values, repeated source IDs, decimal refunds and scoped ledger versus subtotal. Unresolved natural-language amendments or competing claims can abstain. |
| Scientific comparators | Verified on designated development evidence | SQL, lexical BM25, MiniLM semantic, hybrid RAG, bounded history, direct generation. External questions sealed from further tuning. No confirmatory human result. |
| Original Workspace and Memory Laboratory | Verified separately | Workspace has its own chat/proposal schema. The laboratory in the RC uses a temporary separate store. Legacy writers cannot open the protected RC as a normal extension profile. Historical launchers remain for their respective formats. No automatic private migration. |
| Arbitrary general intent, production multitenancy, universal cloud compatibility | Unsupported | No general semantic correctness, certified security, public server or unbounded memory claim. Provider abstraction exists; only local models exercised. |
| Long histories | Verified within tested scale | 100,000-message FTS histories and protected 128-record restart are different measurements. |
| Installation, legal and scientific gates | Local source RC verified; independent release acceptance pending | Same-host extraction differs from clean-machine installation. Rights sign-off, human review and authenticated website testing remain open. |

### Repository map and dependency boundaries

[Static imports for every Python module](imports.json) index implementation, test, CLI and reproduction paths. The extension entry points and permissions are in extension/manifest.json. The desk's HTML/JS/CSS is under trace_mem/workspace_web/release.*. Research and archived benchmark versions have incompatible authorization and measurement assumptions. Their presence in the repository does not make them live services. Legacy V4–V8 scripts are retained comparators. Changes to active shared service behavior are guarded by the RC profile and launcher. The generic MCP SDK, optional embeddings and training dependencies are declared independently in requirements-mcp.txt, requirements-semantic.txt and requirements-training.txt. The reproducibility plotting stack has its own requirements.

### Threat and operational boundaries

- A web page cannot access the desk using a cookie. Requests require the expected Host, exact Origin and per-launch bearer secret supplied in a fragment. Rendering uses text nodes, with a restrictive content policy. Browser storage retains only the session credential; copied or exported information leaves the managed boundary.
- The extension has an independent session key. Agents receive distinct credentials, cannot approve proposals, and only receive granted versions. APIs reject unrecognized source types or out-of-scope IDs. Selection is revalidated during preview and insertion. Local display is a point-in-time disclosure.
- Reviewed source text cannot authorize an agent, execute a tool or set a system message. Only a narrowly typed projection can enter the RC's optional local synthesis path. Limits still include model errors, misleading user questions and incorrect approved facts. Older experimental research paths retain their documented limitations.
- The local OS account is trusted. DPAPI cannot protect against same-user malware, an already running compromised client, filesystem rollback to an old backup, terminal inspection or copied external prompts. Restoration is explicit and creates new external identities. Forgetting applies to live managed storage. Old backups, plaintext history exports, copied drafts and provider-side logs can survive.
- The release archive excludes profiles, logs, SQLite databases, raw benchmark material, model weights, virtual environments and binaries. Source and package scans use recognizable secret patterns and reviewed allowlists. No comprehensive security certification follows from these checks.

### Release review ledger

PR #58 merged V8 into main at 9af6bc7 during the RC cycle. The RC fast-forwarded to that merge. Historical packages, branch commits, research freezes and the manuscripts remain intact. GitHub listed zero published releases during the audit. Local artifacts included source releases through 1.2.0, separate private Workspace Windows packages and Extension V1/V2 and V4–V7 practice ZIPs. No store release, public server or manuscript submission was initiated.

Commands below were exercised on the project Windows machine. Use an SDK-equipped CPython for MCP. The final suite passed 219 tests and 36 subtests. Unit tests reported one existing anyio PytestRemovedIn10Warning. The first restart browser test identified a same-document URL-fragment rotation failure, fixed and retested. A cross-client test first failed because the base service interpreter lacked the MCP SDK. Both the service and independently launched MCP client were then exercised with the pinned environment. Missing SDK now returns an actionable error. A fresh temporal test uncovered a missing visit/travel synonym; the fix passed the full suite. Numeric-only local synthesis and memory-off generation were also exercised in the actual desk.

```powershell
python -m pytest -q --basetemp=results/universal-rc/pytest -o cache_dir=results/universal-rc/cache
python -m scripts.rc_browser --screenshot research/universal_rc/desk.png
python -m scripts.rc_cross --python results/step45/venv/Scripts/python.exe --out results/universal-rc/cross
python -m scripts.site_browser --python results/step45/venv/Scripts/python.exe --out results/universal-rc/browser
python -m scripts.workspace_browser_smoke
python -m scripts.browser_v6
.\results\step45\venv\Scripts\python.exe scripts/test_mcp_integration.py
.\results\step45\venv\Scripts\python.exe -m scripts.site_codex llama3.2:3b rc workshop
.\results\step45\venv\Scripts\python.exe -m scripts.site_codex llama3.2:3b rc binder
python -m scripts.rc_pilot
python -m scripts.rc_v8_forms
python reproducibility/reproduce.py --figures --output results/universal-rc/reproduced
python -m scripts.verify_manuscript
python -m scripts.rc_figures
python -m scripts.rc_inventory
python scripts/check_staged.py
python -m scripts.package_rc --python results/step45/venv/Scripts/python.exe
```

The archived check reproduced 27,000 history rows, 2,300 family rows, 230 summaries and 184 paired intervals. The separate manuscript numerical check passed. No clean independent Windows host, Hyper-V command or Windows Sandbox launcher was available to this run. No paid hosted CI was provisioned. Repeat the extracted-source smoke tests on a fresh machine before claiming distribution readiness there.

### Rights and publication checklist

Confirmed: existing research artifacts preserved, negative results included, machine-readable results linked, source package separated from private binaries, AI contributions disclosed. Pending: author and contributor attestations, owner-selected license scope, upstream redistribution and notice sign-off, independent study authoring/adjudication, institutional and venue checks when applicable. MIT is the existing recommendation for eligible project-owned software. No license is activated. Model checkpoints, provider runtimes, the optional MCP dependencies and benchmark corpora are not redistributed in this source ZIP. Their respective upstream licenses remain applicable. [Existing rights review](../../docs/license_decision.md) · [Corpus provenance](../../docs/data_audit.md)

The [external SDK notice inventory](sdk-notices.json) records all 30 pinned Windows distributions, installed versions and upstream metadata from the tested environment. It accompanies the dependency list. Actual third-party distributions are installed separately and retain their own notices.
