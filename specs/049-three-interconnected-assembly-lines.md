# SPEC-049 Three interconnected assembly lines
Issue #207. Sohail approved 2026-12-18. Live parked, dry-run ON, private pages.
## Lines
- Line A Build: Stages 1-5 Intake, Design, Build, Data, Platform continuously work and commit versioned artifacts to GitHub queue; never wait for Stage 6.
- Line B Validation: Stage 6 independent parallel functional, security, defect, frontend slices, one owner each.
- Line C Release/Operate: Stage 7 only validated artifacts; staging release, monitoring, support, growth, payments, legal.
## Queues and backpressure
- Build-to-validation queue cap 6 artifacts; validation active cap 3; release queue cap 2.
- At cap, Line A continues discovery/design/defect preparation but stops starting new build artifacts; coordinator escalates oldest validation item.
- Artifact identity: issue, commit SHA, pull request, version, checksum, evidence links, owner, validator.
- Failed validation returns defect to Line A; validated artifact moves to Line C. No bypass, no Done without evidence.
## Acceptance
Given Line A artifact committed, when queue below cap, then Stage 6 pulls independently. Given queue at cap, then backpressure applies. Given artifact unvalidated, then Stage 7 cannot release it.
