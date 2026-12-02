# Third-party notices · draft for owner review

The tested ZIP contains project source and research records. External software is installed separately. Preserve the upstream license and notices with any future distribution containing that software.

| Item | Boundaries for this candidate |
|---|---|
| CPython / SQLite / Windows DPAPI | Use the tester's Python installation and Windows account. No interpreter or OS binaries in the RC asset. |
| Optional MCP environment | The dependency file pins the SDK and supporting distributions. All 30 installed distribution versions and reported licenses are recorded in the [SDK inventory](../../research/universal_rc/sdk-notices.json). Review upstream packages and bundled notices before vendoring any wheels. |
| Ollama and model checkpoints | Installed externally. Qwen, Llama and DeepSeek trial measurements confer no redistribution rights in weights. |
| Chrome / Edge / coding agents | Compatible client software has its own terms. The release includes the project extension source. |
| Benchmark corpora and independent annotations | External datasets, reserve fixtures, private keys and annotations are outside this software proposal. Verify permissions separately for any future use or distribution. |
| Research outputs and coursework | Authorship and publication permissions remain separate from the software license. |

[Dataset provenance](../data_audit.md) · [Maintainer licensing decision](../license_decision.md) · [Dependencies](../../requirements-mcp.txt)
