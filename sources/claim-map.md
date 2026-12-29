# Sanitized Claim & Validity Ledger (`software-metrology`, 27 Canonical Sources)

Every quantitative figure, historical claim, and normative standard cited during `v0.9` drafting and `/etch` passes must stay within the scope boundaries documented below.

---

## Shard `01-conveyor-trap.md` (Historical Baseline, Variance Shift & Scope Boundary)

* **Why Pre-LLM Software Factories Stalled Outside Narrow Product Lines (`@cusumano1991japan`):**
  * *Verified Claim:* Historical software factory programs at Hitachi, Toshiba Fuchu (reused code rising `13% -> 48%`, 1976-1985), NEC, and Fujitsu reduced defect rates and schedule slip only when restricted to semi-repetitive product variants; deterministic compilers injected zero replication variance, concentrating traditional software variance in novel design rather than assembly replication.
  * *Scope Limit:* Productivity and fault-per-KLOC metrics in Cusumano were company-reported without cross-firm LOC normalization.
* **Mechanization Speed vs. Interchangeability Gauges (`@whitworth1841uniform; @hounshell1984american`):**
  * *Verified Claim:* Early mechanized screw-cutting and profiling lathes increased cutting speed while leaving workshops isolated behind incompatible, bespoke thread forms (`@whitworth1841uniform`); physical interchangeability at Springfield and Harpers Ferry armories depended on filing jigs and go/no-go inspection gauges periodically recalibrated against master standards (`@hounshell1984american`, Ch. 1).
* **Multi-Agent Failure Rates & Big-Batch End-of-Line Sorting (`@cemri2025mast; @goldratt1984goal; @shingo1986zqc`):**
  * *Verified Claim:* Across `N = 1,642` multi-agent traces spanning 7 frameworks (`MAST`), end-to-end failure rates ranged from `41.4%` to `86.7%`, with `21.3%` stemming from verification failures that checked compilation/syntax while missing broken domain logic (`@cemri2025mast`). Batching unverified WIP ahead of end-of-line CI mirrors judgment-sorting inspection (`@shingo1986zqc`) and starves downstream bottleneck review queues (`@goldratt1984goal`).
* **Threat-Model Fence -- Operational Fencing vs. Adversarial Containment (`@iso2023safety; @kruczek2026learning`):**
  * *Boundary Definition:* Separate InfoSec *adversarial containment* (hostile breakout/exfiltration via VMs/kernel namespaces) from metrology *operational fencing* (write-side poka-yoke + read-side context isolation preventing cooperative but stochastic workers from taking shortcuts or anchoring on warm traces).

---

## Shard `02-plant-taxonomy.md` (Four Control Loops, Control Plans & UNS Envelopes)

* **AIAG Standalone Control Plan (`@aiag2024cp; @iatf2016qms`):**
  * *Verified Claim:* Split into a standalone 1st Edition manual in March 2024 (`CP-1`, mandated by IATF 16949 Cl. 8.5.1.1), a plant Control Plan binds station-level characteristics, tolerances, units, evaluation gauges, error-proofing ("Red Rabbit") confirmation frequencies, Safe Launch rules, Pass-Through Characteristics (PTCs), and deterministic reaction plans in one record.
* **Two-Tier Unified Namespace (UNS) Envelopes & Staleness Revocation (`@sparkplug2023iso`):**
  * *Verified Claim:* Under `ISO/IEC 20237:2023` (Eclipse Sparkplug 3.0), edge stations register immutable governance metadata, units, and schemas once at session birth (`NBIRTH`/`DBIRTH`), stream lean report-by-exception runtime metrics during execution (`NDATA`/`DDATA`), and revoke stale `PASS` assumptions automatically via `NDEATH` disconnect certificates.
* **CAM Backplotting vs. Post-Cut Metrology (`@kruczek2026learning; @modarressi2025nolima; @fagan1976design`):**
  * *Verified Claim:* Compilers, type checkers, and AST linters parallel pre-cut CAM collision simulation (`@kruczek2026learning`). Human and transformer reviewers both suffer strict cognitive/context rate ceilings: Fagan capped human formal inspections at `<= 125 NCSS/hr` across `<= 2-hr` sessions with an unrelated-project Moderator (`@fagan1976design`), while `NoLiMa` (`N = 7,540` tests/length across 13 models claiming `>= 128k` windows) showed 11 of 13 models drop below `50%` of short-context non-literal recall by `32k` tokens (`@modarressi2025nolima`), motivating `<= 16k` orthogonal CAM work slicing (`@dean2026rsdd`).
* **Freshness Flags & Reasoning Non-Abstention (`@dean2026tokenme; @kirichenko2025abstentionbench`):**
  * *Verified Claim:* Across 20 frontier LLMs and `> 35,000` unanswerable prompts (`AbstentionBench`), parameter scale (`8B -> 405B`) yielded negligible abstention gain and reasoning post-training reduced abstention recall by `24%` on average (`@kirichenko2025abstentionbench`), motivating explicit workspace topology and freshness tracking (`@dean2026tokenme`).
* **Hierarchy of Controls & Out-of-Band Safety Permissives (`@iso2023safety; @kruczek2026cell`):**
  * *Verified Claim:* Under `ISO 13849-1:2023` (and IEC 60204-1 Stop Cat 0/1), `energize-to-run` safety circuits remain architecturally separated from process PLCs; prompt rules act only as administrative PPE, whereas out-of-band read-only mounts and deterministic wrappers enforce engineering controls ("agents request; interlocks decide").

---

## Shard `03-counterbalances.md` (5 High-Leverage Deep Dives)

* **3.1 Cold Inspection, Internal Structural Voids, Red Rabbits & Gage R&R (`@dean2026rsdd; @aleithan2024swebenchplus; @dechiffre2014ct; @mills1987cleanroom; @aiag2010msa; @petrovic2021practical`):**
  * *Green Tests Hiding Internal Voids:* Just as molded polymers solidify an outer shell that clears exterior CMM limits while concealing internal cooling-phase macro-voids detectable via X-ray CT (`@dechiffre2014ct`), Cleanroom SQC warned against developer local test overfitting (`@mills1987cleanroom`). In `SWE-Bench+`, manual audit of `N = 251` passing `SWE-Agent + GPT-4` patches found `31.08%` (`78/251`) passed solely due to weak unit tests (`63.75%` total suspicious passes including issue leakage) (`@aleithan2024swebenchplus`). In `RSDD` (`N = 19` test-passing multi-file builds, `35` iso-model cold passes), isolated zero-write diff inspection (`<= 16k` tokens) intercepted blocking internal structural/runtime defects in `68.4%` (`13/19`) on Iteration 1, including `5 of 6` tightly specified greenfield builds (`@dean2026rsdd`).
  * *Mutation Testing vs. Red Rabbits & Gage R&R:* Industrial diff-scoped mutation testing at Google (`16.9M` mutants across `776,740` changelists; `12.5%` survival; arid-node AST suppression cutting unproductive mutants from `85%` to `11%`) calibrates *deterministic test suites* (`@petrovic2021practical`). Calibrating *stochastic LLM critics* parallels IATF 16949 Cl. 3.1/10.2.4 "challenge parts" (`Red Rabbits`, tested at shift start near tolerance boundaries per `@aiag2024cp`) via squashed shadow-twin diffs, paired with `AIAG MSA-4` variance partitioning ($\sigma_{TV}^2 = \sigma_{PV}^2 + \sigma_{EV}^2 + \sigma_{AV}^2$, `%GRR < 10%` pass / `10%-30%` conditional, $ndc \ge 5$) across repeated cold passes (`@aiag2010msa`). *(Caveat: note explicitly that no controlled academic human Red Rabbit blind-vs-announced dataset exists; authority is normative IATF/AIAG.)*
* **3.2 SQE, Directed-Buy Cutovers & Dependency Quarantine (`@iatf2016qms; @he2025pinning`):**
  * *Verified Claim:* `IATF 16949:2016` Cl. 8.4.2.2/8.6.5 mandates pre-release receiving lot quarantine, and Cl. 8.4.1.3 ("Directed-Buy") holds Tier-1 plants accountable for PPAP, checking-fixture correlation, and Safe Launch controls during customer-directed Supplier A-to-B transitions (`@iatf2016qms`). In software registries, 12-month counterfactual npm simulations (`@he2025pinning`) showed direct local version pinning in `package.json` fails to stop transitive compromise and increases exposure past `>= 498` dependencies, motivating full transitive lockfiles plus executable boundary checking fixtures.
* **3.3 MRB Owned Scrap vs. Chronic Rework (`@iatf2016qms; @kruczek2026learning; @fagan1976design`):**
  * *Verified Claim:* `IATF 16949` Cl. 8.7 separates full-conformance Rework (`8.7.1.4`), bounded Use-As-Is Concessions (`8.7.1.1`, strictly quantity/date-capped), and rendered-unusable Scrap (`8.7.1.7`); Fagan required full team reinspection whenever rework exceeded `5%` of module lines (`@fagan1976design`). Hard retry caps preserve routable *owned scrap* (`git reset` + upstream re-slice) before flawed abstractions merge into *chips on the floor* (`@kruczek2026learning`).
* **3.4 Tool Crib Maintenance & Jig Graduation (`@thomas2020nist`):**
  * *Verified Claim:* Across U.S. discrete manufacturing (`NAICS 321-339`, `@thomas2020nist`), establishments in the highest quartile of reactive ("run-to-failure") maintenance suffered `16.0x` more defective output and `4.89x` higher unplanned buffer-inventory growth than lowest-quartile peers (while top-half predictive maintenance adopters recorded `87%` lower defect rates). Analogously, perishable natural-language prompt checks require drift monitoring across model checkpoint updates and systematic graduation into zero-token AST/stdlib linters.
* **3.5 Write-Once Lot Provenance, 8D CAPA & Line TCO (`@iatf2016qms; @kruczek2026cell; @becker2025measuring; @dean2026rsdd`):**
  * *Verified Claim:* `IATF 16949` Cl. 10.2.3 (`8D CAPA`) separates *Occurrence* root causes from *Detection/Escape* root causes, feeding approved ECOs (`Cl. 8.5.6.1`) via write-once provenance sidecars outside operator write scope (`@kruczek2026cell`). On full-line TCO, METR's RCT of `N = 16` experienced OSS maintainers across `N = 246` real issues (`@becker2025measuring`) recorded a `19%` completion slowdown on early-2025 AI tools alongside a post-hoc perceived `20%` speedup (`~40-pt` perception gap; *caveat: note METR's 2026 advisory that the 19% figure reflects early-2025 model vintages while the ~40-pt perception gap remains robust*), aligning with `RSDD` teardown economics (`@dean2026rsdd`).

---

## Shard `04-analogy-breaks.md` (5 Substrate Divergences)

1. **Zero Raw-Material Cost Hides Structural Scrap (`@dean2026rsdd`):** Physical scrap consumes resin/billet and floor bins immediately; compiling code bloat hides carrying cost until cross-commit clone calcification sets in.
2. **Sycophantic & Trace-Anchored Gauges (`@huang2024selfcorrect; @fagan1976design; @dean2026rsdd`):** Steel gauges do not rationalize operator intent; LLMs cannot reliably self-correct intrinsic reasoning errors in-thread (`@huang2024selfcorrect`), requiring Fagan-style context stripping and zero-write cold sessions.
3. **Code Is Both Blueprint and Production Tooling Under Mid-Run Mutation (`@dean2026aadr; @cusumano1991japan`):** Unlike slow physical hard-tooling changes, source code mutates mid-run, placing daily load on recursive ECO redlines and negative-space `AADR` tombstones.
4. **Zero-Floor-Space Branching Multiplies WIP (`@goldratt1984goal; @cemri2025mast`):** Parallel Git worktrees fork WIP in seconds without press-count limits, starving downstream MRB/human review constraints.
5. **Post-Receipt Subassembly Drift (`@he2025pinning; @iatf2016qms`):** Physical parts in warehouse bins after IQC release do not alter dimensions overnight; transitive registries, live APIs, and remote MCP tool servers drift post-receipt, turning SQE from a one-time dock stamp into continuous regression verification.

---

## Shard `05-open-seams.md` (Corroborated Floor Hygiene vs. Open Metrology Seams)

* **Corroborated Single-Line Controls:** Epistemic maker-inspector separation (`@fagan1976design; @dean2026rsdd`), deterministic floor maps (`@dean2026tokenme`), negative-space failure tombstones (`@dean2026aadr`), and out-of-band safety permissives (`@iso2023safety; @kruczek2026cell`).
* **Open Seam 1 -- Automated Tool Crib Wear Benches:** Detecting silent critic rubric drift across silent provider checkpoint updates (`@thomas2020nist`).
* **Open Seam 2 -- Continuous SQE Fixtures Under Agent-Speed Upstream Drift:** Keeping behavioral checking fixtures light enough to run continuously without recreating fragile shared E2E environments (`@he2025pinning`).
* **Open Seam 3 -- Specification & Print Obsolescence:** Detecting when an external business or environmental constraint expires even though underlying code and tests remain untouched and green (healthy gauges faithfully enforcing an obsolete print).
