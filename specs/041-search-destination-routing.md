# SPEC-041 Search destination routing (user-found escape 2026-12-17)
Given staging search, When user types exact destination or alias (India, UAE, USA, UK), Then route to that destination's plans page if category exists; never elsewhere/empty.
Given ambiguous "United", Then filtered destinations showing United Arab Emirates/United Kingdom/United States only.
Given unknown destination, Then destinations page with honest no-match, query preserved.
Guardrail: qa_gate functional journeys India/UAE/United assert URL+visible destination/plans; TDD wired.
Live parked, dry-run ON.
