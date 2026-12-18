"""ALP-59: non-default plan-card centre tap must select + checkout that plan.

QA 2026-12-18 01:40 FAIL was a harness false-fail: scrollIntoView smooth-
scrolls, immediate getBoundingClientRect gave pre-scroll centre (y=951 in
900px viewport), click landed off-card, checked stayed [true,false,false].
Re-probe with scroll settle: 390/1440 x light/dark centre tap on UAE
3GB/15Days -> checked [false,true,false], checkout 3GB/15d/9.36.
Gate must keep proving the non-default journey (pre-selection masks no-ops).
"""
import pathlib
root = pathlib.Path(__file__).resolve().parents[2]
qa = (root / "scripts/qa_gate.mjs").read_text()
fails = []
for needle in ("ALP-59", "plan-card-nondefault-not-selected",
               "plan-card-centre-offcard", "checkout-plan-mismatch",
               "findIndex(r=>r&&!r.checked)", "mouse.click(pt.x,pt.y)",
               "smooth-scroll settle", "checkout navigation poll"):
    if needle not in qa:
        fails.append(f"qa_gate missing ALP-59 guard: {needle}")
# Must not regress to clicking only the (pre-selected) first card via DOM.
if "querySelector('.plan-card,[data-plan],input[type=radio]')" in qa:
    fails.append("qa_gate still DOM-clicks first/pre-selected card only")
if fails:
    print("FAIL ALP-59:", fails); raise SystemExit(1)
print("ALP-59 plan-card centre-tap pass")
