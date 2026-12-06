# Developing TRACE-Mem

For a Windows desk rehearsal alongside an existing session, launch the development
checkout with a fresh fictional profile and an automatically assigned loopback port:

```powershell
& '.\Start TRACE-Mem.cmd' --standalone --profile (Join-Path $env:TEMP ("trace-mem-practice-" + [guid]::NewGuid()))
```

Approve a fictional fact in Memory and retrieve it in Chat. To rehearse a restart,
reuse the same profile path. For a repeatable demonstration of approval, restart,
local generation, revocation, recovery and forgetting, run
`python -m scripts.rc_browser` with Edge, Playwright and the local
`qwen2.5:7b-instruct-q4_K_M` model installed. Extension and MCP integration
use the default launcher port. A second desk on that port exits with an error.

Use CPython 3.14 in a separate virtual environment. The offline console and numeric reproduction require only the standard library. For the full tests, use the [reference environment and commands](docs/technical_release.md), the [training dependencies](requirements-training.txt), and [semantic dependencies](requirements-semantic.txt). Browser regressions additionally need Playwright and Edge. Cached checkpoints and local Ollama are needed for live model checks.

Run `python -m pytest -q` from the source root. On a system with a restricted temporary directory, pass a new disposable directory such as `--basetemp=results/test-scratch`. Pytest owns the selected directory. Run `python -m scripts.verify_manuscript` after changing a numerical summary. Check staged changes with `python scripts/check_staged.py`.

Use fictional profiles for bug reports. Include the revision, platform, command, expected behavior and observed behavior. Keep personal profiles, model weights, benchmark texts and oracle labels outside Git. Preserve frozen protocols, hashes, controller weights, negative outcomes and original results. Use new versioned artifacts for changed experiments.

For a pull request, describe the change, the tests run, any failures, and whether a scientific or privacy boundary changed. Disclose AI assistance and identify the human review performed. Maintainers must resolve reuse rights before accepting contributions that require new license grants.

## Pull request review and merge checklist

Keep a pull request open until applicable automated checks and requested reviews, including CodeRabbit when enabled, finish on its latest head commit. Inspect the Checks and Conversation tabs before merging. Resolve actionable findings and rerun affected checks after changes.

A cancelled, skipped, or unfinished review is not a passing review. If a review or check cannot run, document the reason, the alternative verification actually performed, and the maintainer's explicit decision before merging. Required branch-protection checks must still be satisfied. A later pull request does not retroactively review changes already merged.

For documentation-only changes, record the documentation checks actually performed; do not claim that historical runtime tests were rerun. Keep release acceptance, licensing, independent human evaluation, and research claims separate from automated review status.
