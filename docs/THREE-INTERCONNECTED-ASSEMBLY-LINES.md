> **SPEC-059 (2026-12-18): stage numbering superseded.** Operative mapping is Line A stages 01–04 build queue, Line B stage 05 validation, Line C stages 06–07 release/operate (`docs/SEVEN-STAGE-ASSEMBLY-LINE.md`). Queue caps/backpressure below (6/3/2) are preserved; old Stage 6 = validation / Stage 7 = operate numbering is historical.

# Three interconnected assembly lines
GitHub alphaminds-ai/chilly-red-test is central queue and artifact store. Private documentation only.
## Line A Stages 1-5 Build
Continuous pull, CONWIP 9, station caps unchanged, versioned artifact per slice: issue/commit/PR/version/checksum/evidence.
## Line B Stage 6 Validation
Independent parallel slices functional/security/defect/frontend, separation item/page/control/evidence, duplicate fingerprint, queue cap 6, active cap 3, backpressure at cap, oldest-first with expedite defect.
## Line C Stage 7 Release/Operate
Only validated artifacts enter release queue cap 2. Staging smoke, observability, support, growth, payments, legal. Live requires Sohail approval; dry-run ON.
## Accountability
Sohail Founder/Approver, Muse Factory Director, agent owners per slice. Dashboard shows three lines, queues, age, cap, blocker, owner. Schedules tracker/coordinator/status enforce caps and ageing.
## Metrics
Throughput per line, queue age, validation lead time, first-pass rate, defect escape, release failure, token per artifact (proxy labelled).
