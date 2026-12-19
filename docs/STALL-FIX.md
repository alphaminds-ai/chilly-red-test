# Stall fix: operating rules (SPEC-069)

Date: 2026-12-19 (Asia/Dubai). Status: operating rule. This is the one
place that states how the factory avoids stalling: watchdog minute
checks, caps, acknowledge/heartbeat/verdict, dashboard freshness,
quota budgets, runner queue discipline, spawn/escalate dedupe with
alert recovery, the Stage 05 gate, Daily Bugs automation, focus
lifted, and the honest 10/10 caveat. Spec:
`specs/069-stall-fix-operating-rules.md`. Guarded by
`tests/agents/test_stall_fix_docs.py` (wired in `tests/run.py`).
Live chilly.red parked, provisioning dry-run ON, no secrets or
personal data in Git, issues, logs, or dashboard. The repository is
public: assume everything here is world-readable.

## 1. Watchdog minute checks

- The idle watchdog checks **every minute** (deterministic, zero model
  tokens, silent when healthy). It reads heartbeat leases, not prose:
  assignment or a label alone is not execution.
- **Idle over 60 seconds** with no lease is a coordinator defect in the
  same cycle. The watchdog wakes the coordinator, which pulls the
  highest-severity ready work first: defects and P1 containment, then
  items in review awaiting verdicts, then urgent/high backlog.
- A spawn takes a 30-minute lease with a 10-minute cooldown. One lease
  per agent, one purpose per lease (assembly or hunt). A lease with no
  heartbeat inside its interval is stale: reallocate, do not wait for
  the next tracker or coordinator cycle.
- Focus-paused or parked lanes are not idle and are never woken; they
  consume no caps until the owner resumes them.

## 2. Caps (hard)

Active 9, build 3 (one slice per lane, one expedite defect inside the
cap), validation 3, ready 6, design 2, staging 2. Caps are hard: no
spawn, hunt slice, or backlog pull may exceed them; excess waits
visibly in the ready queue, oldest/highest-severity first. Empty caps
with ready work available is the stall defect this document exists to
prevent; full caps with no verdicts moving is a validation bottleneck,
escalated, not solved by starting more build work.

## 3. Acknowledge, heartbeat, verdict (HANDOFF)

- The finisher, in the same turn the job is done: sets
  `status:in-review`, adds next-owner labels (validators
  qa-playwright + pentest-security + defect-hunter in parallel, plus
  ui-ux-design frontend slice for user-interface changes), posts a
  HANDOFF comment (handoff time, next owners, pickup-acknowledge due
  +15 minutes, verdict due +1 hour), releases the lease, and
  spawns/notifies the next owners. Never wait for tracker/coordinator.
- The receiver must acknowledge immediately (ACK comment with time and
  30-minute lease plus heartbeat), update at least every 30 minutes,
  and return a verdict (PASS/FAIL with evidence) within 1 hour.
  Pickup over 15 minutes, acknowledge over 30 minutes, verdict over
  1 hour, or blocked over 30 minutes breaches: comment, dashboard
  blocker, coordinator escalation in the same run.
- Blocked is split honestly: `blocked-internal` (way-out owned by
  coordinator + architect) versus `blocked-needs-owner` (queued for
  the owner: live, spend, destructive, credentials, legal/pricing).
  Unknown stays unknown; a false Done is reopened and siblings audited.

## 4. Dashboard freshness

- The dashboard refreshes so the snapshot stays **under 10 minutes**
  old, shows its snapshot time, and derives Daily Bugs and counts from
  the shared GitHub export, not from copied snapshots.
- A dashboard **stale** over 30 minutes, or counts contradicting the
  tracker/repository/heartbeat, is a defect fixed in the same cycle
  and labelled stale honestly until fixed. Never present stale as
  current; never hand-edit the dashboard artifact source to fake
  freshness — publish through the normal dashboard/Minutes route.

## 5. Quota budgets (GitHub API)

- Quota first: check the shared meter before a batch of calls. Local
  budgets stay safely under the official shared limit: **4,000/hour**
  of **5,000/hour** (1,000 reserve), lane budgets dispatcher 600,
  tracker 400, status 300, dashboard 600, coordinator 300, agents
  1,800; content writes 400/hour and 60/minute; internal concurrency
  20.
- One shared 10-minute cached export with ETag conditional reads,
  batched label/comment writes, fingerprint dedupe before creating,
  and deterministic local counting instead of per-item reads.
- Alerts: remaining below 1,000 warns; below 500 non-essential reads
  stop (validation and P1 containment excepted). A rate-limit 403/429
  is a **hard stop** for that provider in that task: no retry loop, no
  alternate route or token; queue the exact writes locally, report
  queued-not-applied, one re-probe after reset.

## 6. Runner queue

- Every CI/security/QA/deploy job runs on GitHub-hosted
  `ubuntu-latest` (public repository, standard-runner minutes
  unlimited, required-check job names preserved). The self-hosted lane
  stays paused/deprecated; PR #282 (all-jobs-self-hosted) is
  superseded and must not merge.
- Runner queue discipline: **cancel superseded** runs, keep concurrency
  groups so a newer head replaces queued stale work, and read queue
  state honestly — queued is not running, and a zero-step failure is a
  billing/spending-limit/permission block, neither a pass nor a code
  failure. Logs first on any failure (run ID, job, failing step,
  redacted excerpt), classify, then at most one retry of failed jobs.

## 7. Spawn/escalate dedupe and alert recovery

- Every spawn, alert, and escalation carries a **fingerprint** (item +
  lane + breach class + head SHA or lease where relevant). Dedupe by
  fingerprint before acting: one spawn per fingerprint per lease
  window, one alert per fingerprint per breach window, collapse
  duplicates into an occurrence count with fresh evidence.
- **Escalate once** per breach window to the coordinator (then
  coordinator + architect for keep/fix/rebuild tripwires); repeated
  identical escalations are noise and burn quota.
- **Alert recovery**: an alert clears only on evidence — acknowledge
  received, heartbeat resumed, verdict posted, dashboard fresh again,
  or quota back above threshold. Recovery is recorded on the item;
  a later, genuinely new breach re-alerts with a new fingerprint
  window. Silence never clears an alert, and a cleared alert never
  hides a still-open defect.

## 8. Stage 05 gate and PR #316

- Stage 05 is the full TDD suite (`python3 tests/run.py`, no sampling)
  as a required check, alongside PHP lint/secret scan/TDD/OWASP/asset
  build, QA gate (Playwright), Gitleaks, Semgrep, Trivy, and zizmor.
  Sequence: land the job, see it green on a pull request, only then
  add the context to the live Protect main ruleset.
- **PR #316** (SPEC-062 PR merge gate: block auto-merge until
  QA/Security/Defect/Stage05 green plus validator verdicts) is open,
  mergeable/clean at last check, **pending verdicts**, and **not
  merged**. Do not claim it merged. No merge of PR #316 — or of this
  change — without the HANDOFF validator verdicts (qa-playwright,
  pentest-security, defect-hunter) and all required checks green.
  Red or unknown check state blocks; unknown is never green.

## 9. Daily Bugs automation

Free dispatcher slots go to a defect-hunt slice before new assembly
pull (validation and P1 containment first, never preempted). Agents
are dual-purpose with one lease at a time; finder is never fixer and
fixer is never sole validator. Defects are deduplicated by
fingerprint and filed only with complete fields: **finder, severity,
owner, fixer, validator, age** (age computed from creation time).
Unknown fields are stated unknown with owner and date, never guessed
or backfilled as fact. Caps in section 2 and the quota hard stop in
section 5 bind hunt work exactly as they bind assembly work.

## 10. Focus lifted; 10/10 caveat

- **Focus lifted** (owner decision, 2026-12-19 07:55 Asia/Dubai):
  backlog is running within the caps in section 2. Parked roadblockers
  remain parked and untouched unless the owner resumes them; live
  chilly.red parked and dry-run ON are unchanged.
- Seven-stage cycles: **10/10 merged/tagged**, with the shared
  deploy/operations **caveat** — state the honest counted proof and do
  not overclaim end-to-end proof beyond the cycles that completed
  every stage including monitoring/incident handling. Merged, tagged,
  deployed, or configured is not the same as proven.
