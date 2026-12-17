# SPEC-001: Premium UI QA gate
Status: Implemented
AC1 Given any key page, When loaded 320-1440 light/dark, Then no horizontal overflow, 1 header, logo naturalWidth>0, console 0, failed requests 0, gravatar.com 0. (T-E2E-1 qa_gate.mjs)
AC2 Given destination page, When plan selected, Then Go to Checkout reaches /checkout/ with item. (T-E2E-2)
AC3 Given language selector closed, When page loads, Then Google Translate not loaded. (T-E2E-3)
