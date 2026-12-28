# `/etch --mode polish` Manuscript Contract (`software-metrology`)

## 1. Postext AST Token Preservation (Keep Verbatim)
Preserve every Postext directive intact during prose tightening:

* Citations in prose: `[@key]`, `[@a; @b]`, `@key` (every key must match `sources/references.bib`; keep `[@key]` out of GFM pipe-table cells so promoted tables do not print literal brackets).
* Symbolic cross-references: `:ref{id="fig-plant-loops"}` (avoid hardcoded figure numbers).
* Silent analytical index anchors: `:index{term="Category!Subentry"}` and `:index{term="Category!Subentry" main}`.
* Diagram fence headers: ```` ```mermaid {#fig-plant-loops caption="..." size=page} ````.

## 2. Canonical Analytical Index Vocabulary
Reuse these exact top-level stems so index entries consolidate cleanly at the back of the PDF:

* `Metrology!inline`, `Metrology!cold inspection`, `Metrology!Red Rabbit`, `Metrology!Gage R&R`, `Metrology!CAM backplotting`
* `Subassemblies!Supplier Quality Engineering (SQE)`, `Subassemblies!PPAP checking fixtures`, `Subassemblies!Incoming Quality Control (IQC)`, `Subassemblies!post-receipt drift`
* `Disposition!Material Review Board (MRB)`, `Disposition!owned scrap vs. chips`
* `Tooling!Tool Crib`, `Tooling!prompt wear`, `Tooling!jig graduation`
* `Governance!Production Dispatch (MES)`, `Governance!Hierarchy of Controls`, `Governance!out-of-band interlocks`, `Governance!Unified Namespace (UNS)`, `Governance!Control Plan`
* `Traceability!lot serialization`, `Traceability!8D CAPA`, `Traceability!Engineering Change Order (ECO)`, `Traceability!state freshness`

## 3. Surface Hygiene & Sanitization Rules
* Follow `voice-kill-list-and-epistemics.md`: avoid `"not X, but Y"` contrasts, theatrical foil drumrolls, em-dashes, curly quotes, raw `--` double-hyphens (use colons, commas, parentheses, or semicolons so typeset PDF text stays clean), and uncalibrated absolutes.
* Follow `GH-1` through `GH-6` on inline equations and GFM pipe tables (cap portrait tables at 4 columns; group loops via bold divider rows rather than a 5th category column; place citations in surrounding prose rather than table cells).
* Follow `mermaid-dagre-physics.md` structural laws (`flowchart TB`, 1-to-2 track vertical flow avoiding cyclic 4-subgraph horizontal stair-stepping, ISO 5807 shapes, quoted node labels), omitting Dark Blueprint `%%{init}%%` hex colors so `paper/preset.json` governs print ink.
* Follow `sanitization-and-aadr.md`: exclude personal hourly floors, private `.agents/` paths, and unsanitized source nicknames (`Bobo`, `Wiz3rd`, `0Z`, `TRAC`, DAO/crypto terms, or unpublished agricultural implement details).
