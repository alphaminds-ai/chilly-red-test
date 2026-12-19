# Token monitoring — entire software factory (SPEC-051)
Applies to all lines, not Stage 6 only. Live parked, dry-run ON.
## Budgets (proxy estimate, labelled; per validated outcome slice)
Line A: Stage1 Intake/Research 8000, Stage2 Design 10000, Stage3 Build 25000, Stage4 Data 5000, Stage5 Platform/Staging 5000.
Line B: Stage6 Validation 20000 total (functional/security/defect/frontend 5000 each).
Line C: Stage7 Release/Operate 5000.
Control per cycle: coordinator 3000, tracker 2000, dashboard refresh 1000, status report 2000.
Outcome ceiling: small <=60000, medium <=120000, split forecast >180000 before Build.
## Alerts
75% warn owner; 100% flag in tracker/dashboard; 150% coordinator review same cycle; 200% stop and replan, no new spawn on that slice.
## Measurement proxy
No per-agent metering: proxy tokens = characters/4 across prompt, handoff, report and tool-output excerpts actually read. Label every figure "proxy estimate". Unknown = unknown, never zero.
Deterministic scripts/CI/Playwright CLI first (near zero model tokens), diff-only reviews, excerpt output, cache/memory before research, batch updates.
## Dashboard metrics
Publish once in lean metrics: tokens per validated outcome, Line A/B/C and Stage 1-7 vs budget, Control coordination share, alerts 75/100/150/200 count, baseline vs current, runner minutes alongside.
