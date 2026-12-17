#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../.."
# CI QA targets staging directly; never a local webServer/PHP dev server.
case "${QA_BASE_URL:-}" in
  *chillyred.online*|*chilly.red*|"") export QA_BASE_URL="https://test.blackbyte.net" ;;
esac
node scripts/qa_gate.mjs
