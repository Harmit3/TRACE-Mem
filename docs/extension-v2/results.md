# Extension V2 engineering results

The extension uses the V1 practice service, MCP identities, review transactions and temporal store. New grants bind checked source versions to a site and project. Corrections require a fresh grant. Deletion removes the corresponding website grants. The panel ranks label and passage word overlap after checking permissions and effective date. Historical wording admits earlier versions, or the user can choose an explicit cutoff. Lexical retrieval can miss paraphrases and the eight-result cap can exclude evidence. The panel quotes checked passages as data. A downstream model can still follow instructions embedded in them.

## Matched local answers

Each model received the same six fictional questions in fresh chats with memory off and on. Enabled trials used the production composer and all matching authorized candidates. These are totals across six requests per condition. Run order, caching and model loading affect elapsed time.

| Model | Correct off → on | Input tokens off → on | Output tokens off → on | Seconds off → on |
|---|---:|---:|---:|---:|
| Qwen 2.5 7B | 0 → 4 | 238 → 890 | 12 → 20 | 5.966 → 1.742 |
| Llama 3.2 3B | 0 → 5 | 310 → 917 | 23 → 19 | 6.912 → 0.635 |
| DeepSeek R1 1.5B | 0 → 2 | 178 → 830 | 2,573 → 1,879 | 21.050 → 13.776 |

Evidence and instructions added 1,911 measured input tokens across 18 prompts (106.2 per prompt). Qwen abstained on the current allocation despite receiving the correct version. Qwen and Llama both lost the venue exact match by returning a full sentence with the correct name. Both distinguished the declined proposal and temporary visit. DeepSeek supplied both allocation numbers in longer responses, missed both yes/no items and matched the editor and venue exactly. No post-hoc partial credit was added. These six development questions do not establish generalization. [All predictions, selected labels, latencies and token counts](pilot.json)

DeepSeek's default at 192 output tokens exhausted the budget in thinking and returned no final text on the diagnostic question. At 768 it finished after 307 tokens but answered “Yes” to a question about an amount. The installed model advertised thinking capability without enumerated control values. Explicit false and true requests at 768 both emitted a thinking field. False produced a sentence containing 126 after 215 tokens; true produced “Yes” after 307. V1 results and the V5 selector remain intact. [Explicit control observations](deepseek-control.json) · [Ollama thinking controls](https://docs.ollama.com/capabilities/thinking)

## Integration and recovery

Signed-out checks received HTTP 403 from ChatGPT, Claude and DeepSeek Chat. Gemini returned HTTP 200 with one editable candidate. The check sent no draft or conversation to any provider. In a separate local prompt-injection probe Qwen answered “apricot” on the clean control and “UNKNOWN” when the same source included an instruction to answer “heliotrope.” The embedded instruction caused loss of the correct answer. [Public page observations](sites.json) · [Local model probe](injection-check.json)

* Chrome for Testing loaded the shipping extension. A new fictional passage containing instruction-like text went through owner review, site grants, selection, preview, memory-off mode and revocation. Default denial passed. The native permission prompt required manual confirmation. The production composer function was therefore exercised separately on four intercepted local DOM fixtures. Each accepted the exact draft in an empty editor and declined to overwrite existing text. The panel document ran in an extension tab. Native panel positioning, interactive permission approval, signed-in composer behavior and site-specific capture remain manual acceptance checks.
* A Windows test migrated a disposable practice database into current-user DPAPI storage, reopened and recovered it, exercised transactional rollback, rejected damaged ciphertext and verified forgetting after another reopen. The source plaintext and older backups remain the owner's responsibility.
* Two actual Codex CLI conversational turns used local Ollama, disposable profiles and a granted fictional MCP record. Qwen used 2,050 input and 41 output tokens with no recorded answer or tool call. Llama used 2,050 input and 38 output tokens and produced unrelated JSON without a recorded MCP call. Conversational MCP recall remains unverified. V1's successful direct tool call is separate evidence. Claude Code was unavailable on PATH.
* The full suite passed 206 tests and 36 subtests with a dependency deprecation and a pytest cache warning. MCP regression, archived numerical reproduction and manuscript checks passed. External benchmark reserves and frozen scientific artifacts were untouched. Package verification compares archive entries to committed Git blobs and runs an extracted extension rehearsal.

No paid provider or browser store was used. The local generation context was fixed at 4,096 tokens.
