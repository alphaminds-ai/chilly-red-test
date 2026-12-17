# SPEC-027 Quality/Security parallel gate — bottleneck fix (2026-12-17)

Problem: Quality+Security station was serial bottleneck. Security workflow ran
push/schedule only (not PR), CI QA job waited `needs: quality` and silently
skipped when QA_BASE_URL var unset, qa_gate checked plan-card existence not
click/select/checkout (ALP-50 escaped), SPEC-026 named a single tester.

Binding rules:
1. Parallel slices per In Review story, spawned same cycle, never serial:
   - qa-playwright (Quality Engineer): functional, responsive 320–1440,
     manual dark/light, destination-detail plan-card/checkout journey,
     logged-in throwaway slice where relevant (explicit SKIP-LOGGED-IN else).
   - pentest-security (Security Engineer): OWASP/API/secrets/SCA —
     security_gate, Semgrep, Gitleaks, Trivy, zizmor on every PR.
   - defect-hunter: retest known defects (ALP-50/57) + hunt slice.
   Each slice: owner + validator named in Linear, same-cycle Linear +
   dashboard + Notion update at start/blocker/done.
2. WIP cap 3 build slices total, 1 per lane. Epics = Backlog containers only;
   only child story slices In Progress. Scrum pickup trigger: In Review first,
   then Urgent/High ready; stale >2h chase/reassign same cycle.
3. Automated CI gates fail the PR (no manual-only bottleneck): tests/run.py,
   security_gate, Semgrep/Gitleaks/Trivy/zizmor, qa_gate (destination-detail +
   plan-card click/select + checkout journey + logged-in explicit handling).
   QA and quality jobs run parallel; QA_BASE_URL defaults to staging
   test.blackbyte.net so the gate never silently skips.
4. Developer finish = same-cycle In Review + commit/PR/CI/staging evidence +
   named QA (qa-playwright) AND Security (pentest-security) validators.
   Done only after QA + security evidence both pass; any fail returns
   In Progress with deduped defect. Coins only validated Done.
5. Every blocker: Gemini way-out → owner → next action → evidence; internal
   handoff blockers are never labelled as needing Sohail unless they do.
6. Live chilly.red parked/deprecated, dry-run ON, staging only, no
   spend/outward/destructive/credentials without Sohail.

Acceptance: Given a story In Review, when coordinator/tracker runs, then QA,
Security and Defect Hunter slices are spawned in parallel same cycle; PR CI
runs tests+security+QA gates in parallel and fails on any gate failure.
Test: tests/agents/test_quality_security_gate.py in tests/run.py.
