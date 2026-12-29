## 2. Full-Plant Control Architecture Across Four Loops

Departmental boundaries vary by plant scale, production mix, and regulatory regime, from high-mix job shops to Tier-2 automotive molding cells operating under IATF 16949. Mature physical plants typically balance dispatch throughput against process variance through twelve core responsibilities grouped into four closed control loops, shown in :ref{id="fig-plant-loops"} [@dean2026rsdd; @kruczek2026learning]. Alongside declarative workspace maps [@dean2026tokenme], operational context models [@iatf2016qms], and append-only decision tombstones [@dean2026aadr], physical lines bind these loops together through a machine-readable **Control Plan** :index{term="Governance!Control Plan" main}, two-tier Unified Namespace traveler envelopes [@aiag2024cp; @sparkplug2023iso], and out-of-band safety interlocks [@kruczek2026cell].

```mermaid {#fig-plant-loops caption="Four-loop plant control architecture balancing agentic dispatch throughput against stochastic variance." size=page}
flowchart TB
    IQC["Loop 1 (Div 1): SQE & IQC Qualification"] --> CAM["Loop 1 (Div 2-3): CAM Slicing & Repo Kitting"]
    SAND["Loop 3 (Div 8-9): Sandbox & EHS Permissives"] -. "Fail-Closed" .-> MES
    CAM --> MES["Loop 2 (Div 4): Builder Station (Part)"]
    CRIB[("Loop 3 (Div 7): Tool Crib & Red Rabbits")] -. "Calibrate" .-> QA
    MES --> QA{"Loop 2 (Div 5): Cold Verdict"}
    QA -- "Pass" --> CAPA[("Loop 4 (Div 11-12): Provenance & 8D CAPA")]
    QA -- "Fail" --> MRB{"Loop 2 (Div 6): MRB Triage"}
    MRB -- "Patch" --> MES
    MRB -- "Scrap + ECO" --> DOC[("Loop 4 (Div 10): Doc Control & Tombstones")]
    DOC -- "Re-Slice" --> CAM
    CAPA -. "8D Rules" .-> CRIB
```

| Physical Plant Division | Shop-Floor Responsibility | Software Factory Equivalent | Typical Failure Mode When Missing |
| :--- | :--- | :--- | :--- |
| **Loop 1: Subassembly & Print Prep** | *Pre-production vendor & print gates* | *Boundary qualification & context scoping* | *Upstream ambiguity enters the main line* |
| **1. Supplier Quality (SQE) & IQC** :index{term="Subassemblies!Supplier Quality Engineering (SQE)" main} :index{term="Subassemblies!Incoming Quality Control (IQC)"} | Qualifies vendor subassemblies via ICDs, PPAP checking fixtures, and dock quarantine. | Behavioral contract probes, negative-input boundary jigs, and digest pinning on external SDKs, APIs, and MCP tools. | External modules pass surface type checks while smuggling behavioral drift or silent errors onto the line. |
| **2. Manufacturing Eng. (CAM)** :index{term="Metrology!CAM backplotting" main} | Sequences operations, datum strategy, cycle budgets, and pre-cut toolpath simulations. | Decomposing epics into bounded slices (`<= 16k` diff recall) paired with compilers and linters as pre-cut collision checks. | Monolithic tasks exceed reviewer recall ceilings and tangle coupled subsystem edits. |
| **3. Warehouse, Stores & Kitting** :index{term="Traceability!state freshness"} | Pre-pulls approved stock and current prints onto kit carts; purges obsolete stock. | Pre-packaging exact file maps and line spans (`TOKENME.txt`) with `confirmed / stale / open` freshness flags. | Fresh agent sessions burn budget wandering via blind search or guess across stale assumptions. |
| **Loop 2: Execution & Metrology** | *Transfer-line cutting & release checks* | *Isolated generation, cold audit & triage* | *High-speed internal structural scrap* |
| **4. Production Dispatch (MES)** :index{term="Governance!Unified Namespace (UNS)" main} | Routes parts and travelers across stations under bounded cell visibility. | State-machine orchestration carrying two-tier UNS traveler envelopes and multi-axis status (`corroborated` vs. stage). | Single Kanban columns disguise uncorroborated happy-path output as complete. |
| **5. QA Metrology & Calibration** :index{term="Metrology!cold inspection" main} :index{term="Metrology!Red Rabbit"} | Separates spindle operation from release gauges; runs Red Rabbits and Gage R&R. | Zero-write diff critics isolated from builder transcripts, calibrated via shadow-diff Red Rabbits and repeat passes. | Builders self-certify, or stochastic LLM critics drift into rubber-stamping behind green tests. |
| **6. Material Review Board (MRB)** :index{term="Disposition!Material Review Board (MRB)" main} | Dispositions held parts into scrap/regrind, rework, concession, or vendor return. | Retry caps distinguishing routable owned scrap (`git reset` + upstream re-slice) from merged chips on the floor. | Endless in-place repair loops stack brittle patches onto a flawed initial cut. |
| **Loop 3: Tooling, R&D & Safety** | *Offline fixture upkeep & hard interlocks* | *Rubric calibration, spike isolation & sandboxes* | *Silent rubric decay & boundary breaches* |
| **7. Tool Crib & Maintenance** :index{term="Tooling!Tool Crib" main} :index{term="Tooling!jig graduation"} | Sharpens, tracks wear on, and retires cutters, molds, and checking fixtures offline. | Versioning prompts and skills, monitoring critic drift across model updates, and graduating rules into AST linters. | Prompt rules quietly degrade after checkpoint swaps or bloat instead of becoming zero-token checks. |
| **8. Prototype Toolroom (R&D)** | Cuts soft-tooled exploratory parts off the main line stamped `ENG SAMPLE`. | Fenced spike branches and disposable containers isolated from production merge paths. | Exploratory vibe-coded prototypes merge directly into `main` without production hardening. |
| **9. EHS & Lockout/Tagout** :index{term="Governance!Hierarchy of Controls" main} :index{term="Governance!out-of-band interlocks"} | Enforces hardware light curtains and `energize-to-run` relays outside production quotas. | Out-of-band OS sandboxes, read-only verdict mounts, secret airgaps, and hard compute circuit breakers. | Prompt-only safety rules ("do not touch prod") fail as administrative PPE under completion pressure. |
| **Loop 4: Lifecycle & Economics** | *Print redlines, lot history & line TCO* | *As-built state sync, provenance & teardown math* | *Blueprint drift & hidden maintainer drag* |
| **10. Document Control & ECOs** :index{term="Traceability!Engineering Change Order (ECO)" main} | Maintains current floor prints and ratifies deviations via Engineering Change Orders. | Script-synced repo maps, mid-build spec ratification, and append-only `AADR` failure tombstones. | Downstream tasks build against invalidated upfront specs or revive previously rejected designs. |
| **11. Serialization & 8D CAPA** :index{term="Traceability!lot serialization" main} :index{term="Traceability!8D CAPA"} | Links lot/cavity IDs to raw stock and gauges; routes field escapes into 8D root-cause fixes. | Write-once provenance sidecars (spec hash, subassembly digests, model checkpoints) driving rubric and spec updates. | Escaped bugs trigger ad-hoc hotfixes without isolating whether print, vendor tool, builder, or critic failed. |
| **12. Industrial Eng. & Costing** | Measures cycle bottlenecks, scrap rates, WIP queues, and automation TCO. | Accounting for full build TCO (inference spend plus senior human teardown drag) and review queue starvation. | Teams optimize cheap generation tokens while shifting heavy structural teardown onto senior maintainers. |

While dispatch and basic sandboxing already appear in early agentic runners, five quality and boundary divisions carry disproportionate leverage when teams scale build speed.
