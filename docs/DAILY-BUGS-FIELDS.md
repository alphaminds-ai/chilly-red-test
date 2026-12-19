# Daily Bugs fields

Every open bug carries finder, severity, owner, fixer, validator and age.
Finder is recorded at creation by the hunting lane (`finder:<lane>` label
or explicit title/body evidence); severity is triaged by the finder
(`severity:p0`-`p3`; priority is not severity); owner/fixer is a build
lane (`agent:<lane>`, finder is never fixer); validator is named at
pull/handoff (`next-owner:<lane>`, never backfilled as a guessed
default); age is computed from the creation timestamp at sync, not typed.
A genuinely unknown field is written as unknown with a named owner to
fill it, never guessed and never silently blank.

Automation at creation: `.github/ISSUE_TEMPLATE/bug-defect.yml` requires
all fields at filing, and `.github/workflows/daily-bugs-fields.yml` flags
a new `bug` issue missing finder/severity/owner/validator labels with one
marker comment (idempotent, no guessed values). Merge gate: the Protect
main ruleset requires Stage 05 merge gate plus the other required checks;
green checks alone never merge without validator verdicts on the exact
head. Live chilly.red stays parked; provisioning dry-run stays ON.
