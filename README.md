# TRACE-Mem

## Universal release candidate

On Windows, extract the source package and run **Start TRACE-Mem.cmd**. The desk, browser extension and scoped MCP clients share one protected fictional profile. The release keeps the learned controller and research readers available under their measured conditions. Independent human validation remains pending.

[START HERE](docs/rc-closeout/START-HERE.md) · [Windows launcher](Start%20TRACE-Mem.cmd) · [Unpacked extension](extension/) · [RC MCP setup](research/universal_rc/guide.md) · [Beginner installation and recovery guide](research/universal_rc/guide.md) · [Capability and acceptance matrix](research/universal_rc/acceptance.md) · [Consolidated scientific report](research/universal_rc/report.md) · [Independent study protocol](research/universal_rc/protocol.md)


When should an assistant spend an extra model call to check a memory update? TRACE-Mem combines a temporal fact store, frozen verification controllers and a local conversational Workspace. The research compares policies that can change the very conflicts they will encounter later.

**Research source 1.2.0 · Private Windows research beta 0.42.2**
[Conference paper](research/publication/conference.pdf) · [Full manuscript](research/publication/master.pdf) · [Experimental supplement](research/publication/supplement.pdf) · [Documentation](docs/index.md)

## Try it offline

From an extracted source archive or checkout, run the following with CPython 3.14:

```sh
python -m trace_mem.demo
```

Open the printed loopback address. In **Replay lab**, use B3 with one call, replay through day five, then query day one. The office changes from Maple Studio back to Cedar Hall in the historical view. **Archived results** switches between fixed-stream and chronological replay. The demonstration uses fictional claims and scripted verdicts and requires only the standard library. Stop with Ctrl+C. [Presentation walkthrough](docs/demonstration_guide.md)

![Offline research console with fictional temporal state and its sources](docs/images/replay.png)

## Use Workspace

For a fictional source-mode rehearsal, run the command below. It creates a separate local data file under the ignored results directory. Choose **Memory lookup (offline)** to get started. For conversation generation, run local Ollama with an installed model and refresh the model selector. In the private Windows build, extract the ZIP and choose **Open practice profile** in the launcher. [Installation and troubleshooting](desktop/START%20HERE.txt) · [Profile and privacy boundaries](docs/windows_beta_042.md)

```sh
python -m trace_mem.workspace --data results/practice/memory.json --open-browser
```

![Workspace showing a lookup and its evidence from a disposable fictional profile](docs/images/workspace.png)

## Research result

At **250 verifier calls per arm**, the learned allocator passed **434/600** exact checks against **394/600** for paced heuristic allocation when each controlled its own state. Their ranking reversed on a common conflict stream, **341/600** versus **409/600**. The paired family-bootstrap differences were +6.7 percentage points (95% interval +0.7 to +12.3) and −11.3 points (−16.3 to −6.3). The same 100 internally authored histories in ten families underlie both comparisons. An early-call baseline remained competitive, and state gains did not establish a reader advantage. [Claim-to-evidence matrix](research/final_claim_index.md)

![Exact-state accuracy and realized expenditure under the two replay designs](research/publication/budget-reversal.png)

## How it works

![Trace of a proposed update through conflict selection, verification, state changes and evidence projection](research/publication/architecture.png)

The scorer operates on eligible writes. Separate read-time authorization determines which retained facts can support a current or historical answer. Workspace also offers reviewed proposals, corrections, forgetting, local generation and optional semantic retrieval. Its long-history engineering pilot used reviewed facts and direct lookups. The experimentally fitted controls and the application pilot have separate evidence. [Architecture and implementation inventory](docs/architecture.md) · [Application results](research/workspace42/report.md)

## Reproduce, develop and cite

```sh
python reproducibility/reproduce.py --output results/reproduced
python -m scripts.verify_manuscript
```

The numeric release reproduces 230 condition summaries and 184 intervals from 27,000 saved history rows. Independent scientific replication remains future work. For tests, dependencies, figure generation and the local inference prerequisites, see [development instructions](CONTRIBUTING.md) and the [reviewer guide](reproducibility/reviewer-guide.md).

Cite **TRACE-Mem project**, the software version and exact release commit using [CITATION.cff](CITATION.cff). Individual authorship and reuse terms await maintainer confirmation. [Release history](CHANGELOG.md) · [Security and privacy](SECURITY.md) · [Research permissions](docs/ethics_and_permissions.md)

## Memory Laboratory and external benchmarks

Universal V8 compared readers on fixed, authorized evidence from four large fictional histories. Typed lookup improved exact answers from 5/20 to 16/20, while conventional SQL reached 19/20. All 37 external development questions fell back to V5. [V8 reader failure analysis and results](research/universal_v8/report.md)

The optional Universal V6 laboratory adds restartable fictional practice and a cited span reader. Its development comparison retained the V5 baseline after V6 lost Memora accuracy on identical retrieved passages. [Practice guide](research/universal_v6/guide.md) · [V6 findings and measurements](research/universal_v6/findings.md)

The separate [V5 Memory Laboratory](research/universal_v5/guide.md) runs fictional histories of up to 10,000 messages over ten simulated years. Launch it with `python -m trace_mem.memory_lab`. [Memora findings](research/universal_v5/findings.md) · [LongMemEval, LoCoMo and simulated-time results](research/universal_v5/external-results.md)

## Universal V4 research preview

An opt-in Universal V4 practice inspector accepts new fictional messages. Its combined retrieval candidate scored .168 failure-inclusive FAMA on one external development persona and missed its promotion gate. [Try the inspector](research/universal_v4/quickstart.md) · [Comparison and limitations](research/universal_v4/report.md)

## Optional local MCP integration

For the V2 side panel, site and project sharing, and optional encrypted storage, see the [V2 Windows guide](docs/extension-v2/README.md).

For a shared browser and coding-agent practice profile, start the [Universal Extension V1 walkthrough](docs/extension/README.md). It includes the Windows bridge launcher, unpacked extension, reviewed version sharing and a manual prompt preview.

Compatible agents can share a dedicated fictional practice profile through a local stdio service. Each client receives explicit label grants, and a trusted administrator reviews proposals, corrections and forgetting. See the [installation, client configurations and two-agent rehearsal](docs/mcp/README.md).
