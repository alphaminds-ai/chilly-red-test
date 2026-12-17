#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../.."
export QA_BASE_URL="${QA_BASE_URL:-https://test.blackbyte.net}"
node scripts/qa_gate.mjs
