# Stochastic Inputs, Machine Speed: Metrology May Be the Missing Half of Agentic Software Factories

**Status:** Working Position Paper (`v0.4` Smoke-Test Scaffold -- Peer Review Open in [Issue #1](https://github.com/endean-eng/software-metrology/issues/1))

**Author:** Elijah N. Dean, BSME (Dean Innovative Design LLC)

**TL;DR:** Wiring large language models into software build pipelines turns both inputs and outputs stochastic while accelerating execution to machine speed. Most emerging "software factory" frameworks model **Production Dispatch (MES)** (stations, workers, routing, and ticket travelers) while omitting the counterbalancing incoming subassembly qualification, inline metrology, gauge calibration, tooling maintenance, and scrap-disposition loops that keep physical manufacturing lines from producing high-speed scrap.

## Repository Layout

* `paper/sections/` -- Atomic Markdown content shards (`00` through `99`) scoped for bounded `/etch` passes.
* `paper/preset.json` -- Single-column report layout, diagram theme, and IEEE citation configuration for [Postext](https://github.com/drnachio/postext).
* `paper/etch-contract.md` & `paper/spine-map.md` -- AST directive preservation rules, canonical index taxonomy, and cross-shard term ownership.
* `sources/references.bib` & `sources/claim-map.md` -- Pruned 26-source BibTeX library and shard-mapped claim/validity ledger.
* `scripts/build.ps1` -- UTF-8 No-BOM shard assembler, `/etch` context-sandwich stager, and fail-closed `postext` CLI build runner.

## Building Locally

Requires `postext >= 1.149.1` on `PATH`:

```powershell
# Assemble shards + pre-flight Mermaid SVG + run postext check + compile PDF
.\scripts\build.ps1

# Stage a sliding-window context bundle for /etch --mode polish on a single shard
.\scripts\build.ps1 -StageEtch 02

# Extract cross-section transition joints for a Pass-2 seam audit
.\scripts\build.ps1 -SeamAudit
```
