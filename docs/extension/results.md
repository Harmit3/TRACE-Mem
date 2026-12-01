# Shared-memory practice release results

**The extension and an independently launched stdio MCP client shared the same reviewed record.** In Edge and Chrome for Testing an owner approved a fictional passage, checked an individual version and granted access. A fresh SDK client then returned that exact value. A corrected source remained invisible to the client until separately shared. A new bridge process and new MCP processes returned the current and earlier versions for their respective effective dates. Revocation removed access and approved forgetting removed all versions. Edge also loaded an owner-supplied fictional passage through the review form and used it in a separate enhanced prompt.

The extension uses one SQLite transaction boundary for proposals, approvals, version updates and removal, and for changing source grants. It saves exact reviewed passages without semantic classification. External clients cannot approve changes or grant themselves access. A recipient, label and snapshot of checked occurrence IDs provide a scalable authorization unit without relevance nominations or benchmark keys. The interface shows at most twelve versions at a time; bulk consent across many labels and an owner-facing grant inventory remain future work.

## Measured conversational answers

| Model | Owner case enabled / disabled | Generated cases enabled / disabled |
|---|---:|---:|
| Qwen 2.5 7B | 2/7 · 0/7 | 6/7 · 0/7 |
| Llama 3.2 3B | 5/7 · 0/7 | 7/7 · 0/7 |
| DeepSeek R1 1.5B | 0/7 · 0/7 | 0/6 · 0/6 |

All 82 requests ran locally. Across the 41 enabled trials the provider used 19,266 input and 2,595 output tokens, with 30.608 seconds summed wall time. Across the 41 disabled trials it used 3,078 and 2,543 tokens, with 45.397 seconds. Run order and model loading affect these times. In the 20 generated scenarios, Qwen's one miss was case G07, an abstention. DeepSeek exhausted the 192-output-token ceiling on all 13 enabled trials. Generated scenarios use 20 separate profiles and five wording families; each model saw a different assigned subset. Do not infer a cross-model ranking from those subsets.

For the seven owner questions each enabled model received the same seven authorized source versions from one of the two MCP identities. Qwen answered questions 1 and 4 correctly and abstained on the other five. Llama answered 1–5 correctly, abstained on 6 and returned a country on 7, where a yes/no answer was requested. DeepSeek produced no complete answer for any of the seven. Historical and current budget evidence was present in every enabled owner trial. Disabled Qwen and Llama returned UNKNOWN. A zero for abstention on these answerable questions does not imply hallucination. Local raw records include the actual question-specific evidence, model output, latency and token counts. The published [numbered metrics](pilot.json) omit the owner's fictional passages.

After the Japan source was forgotten, both bindings returned empty current, historical and search results. A separate V5 reader switch on the remaining project source selected one passage with Qwen, none with Llama, and failed on incomplete/refused DeepSeek output. After each switch a fresh MCP read returned the identical surviving record and the forgotten term remained absent. These V5 selector probes and the free-form generation trials measure different behaviors.

| Local Ollama tag | Installed digest |
|---|---|
| qwen2.5:7b-instruct-q4_K_M | 845dbda0ea48ed749caafd9e6037047aa19acfcfd82e704d7ca97d631a0b697e |
| llama3.2:3b | a80c4f17acd55265feec403c7aef86be0c25983ab279d83f3bcd3abbcb5b8b72 |
| deepseek-r1:1.5b | e0979632db5a88d1a53884cb2a941772d10ff5d055aabaa6801c4e36f3a6c2d7 |

The DeepSeek download was approximately 1.1 GB. All models and optional developer dependencies remain external to the archive. [DeepSeek Ollama distribution](https://ollama.com/library/deepseek-r1:1.5b)

## Integration boundaries and verification

* **Browsers.** Microsoft Edge and Chrome for Testing loaded the unpacked extension. Branded Chrome 158 blocked command-line sideload in the disposable profile. Its manual Load Unpacked path is documented but was not exercised in that build. Edge verified the exact preview through a real clipboard paste in a separate local textarea.
* **Websites.** The four-host route uses a user-invoked selection menu and manual paste. In signed-out probes, ChatGPT, DeepSeek Chat and Claude timed out before an eligible composer was confirmed. Gemini returned HTTP 200 but its tested editor did not reproduce the exact preview on paste. No hosted response or authenticated website integration was verified. No prompt was submitted. [Signed-out probes](sites.json)
* **Coding agents.** Two independent SDK processes used the production stdio tools and separate codex/claude bindings. Codex CLI 0.171.0-alpha.13.2 parsed the supplied transport configuration. Its app-server then used the real MCP tool in an isolated ephemeral session to retrieve the approved project and confirm the forgotten label was empty. No model turn was needed. No agent-driven Codex or Claude Code chat was scored, and Claude Code was unavailable on PATH.
* **Privacy and reliability.** Tests covered malformed input, missing credentials, an invalid host or origin, client/owner separation, hostile stored text, concurrent competing proposals, precise grant scope, restart, revocation and forgetting. A hostile string remained data in storage; this is not a guarantee of model-level prompt-injection resistance. No extension asks for credentials, reads cookies or monitors page content. Backups, clipboard history and already displayed results require separate handling.
* **Research continuity.** All 204 repository tests and 36 subtests passed with one pytest dependency warning. The previous independent MCP regression passed. Archived reproduction verified 27,000 history rows, 2,300 family rows, 230 summaries and 184 paired intervals and regenerated the figures. Manuscript numerical checks passed. This development pilot did not rerun or revise Memora, LongMemEval or LoCoMo. It supplies neither independent scientific validation nor evidence of a larger native model context window.

For reproduction, use the checked-in fixture generator, private owner input and separate keys, then the pilot, scoring and switch-check scripts. Use fresh ignored profiles for a new study. The launch and packaging commands are in the [walkthrough](README.md).
