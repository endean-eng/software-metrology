## 3. High-Leverage Missing Counterbalances

*(Smoke-test stub: expand subsections 3.1 through 3.5 after Issue #1 peer review closes.)*

### 3.1 Inline QA Metrology: Cold Inspection, Shadow-Twin Red Rabbits & Gage R&R

Passing end-of-line functional tests frequently conceals internal structural scrap (redundant I/O, quadratic scans, and duplicated helpers), much like an injection-molded housing clearing outer envelope gauges while carrying internal voids [@dean2026rsdd]. When an LLM critic issues station verdicts, the inspection gauge itself becomes stochastic and requires blind **Red Rabbit** :index{term="Metrology!Red Rabbit" main} calibration via squashed pre-verdict shadow diffs or pinned historical commit replays alongside **Gage R&R** :index{term="Metrology!Gage R&R" main} repeatability checks.

### 3.2 Supplier Quality (SQE) & Receiving Quarantine

Physical plants rarely cut every component from raw billet; integrating outside subassemblies relies on **PPAP checking fixtures** :index{term="Subassemblies!PPAP checking fixtures" main} and receiving quarantine during directed-source supplier transitions [@kruczek2026twins]. Software factories consuming fast-moving SDKs, sibling services, and MCP servers require analogous executable boundary probes before builder stations wire external dependencies into core paths.

### 3.3 Material Review Board (MRB), Tool Crib Graduation & 8D CAPA

Capping in-place repair retries preserves the boundary between routable **owned scrap** and unrecoverable **chips on the floor** :index{term="Disposition!owned scrap vs. chips" main} [@kruczek2026learning], while **Tool Crib** :index{term="Tooling!prompt wear"} wear tracking and write-once **8D CAPA** :index{term="Traceability!8D CAPA" main} sidecars convert escaped defects into deterministic linters [@kruczek2026cell]. Even with all five divisions active, however, digital source code diverges from physical shop-floor matter along five structural boundaries.
