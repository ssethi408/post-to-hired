#!/usr/bin/env bash
set -euo pipefail
REPO="$(cd "$(dirname "$0")/../../../.." && pwd)"
source "$REPO/scripts/eval-fixtures/maya-profile.sh"
for f in profile/*.md; do { echo "<!-- EXAMPLE PROFILE: fictional. Run setup again to replace it with your own. -->"; cat "$f"; } > tmp.md; mv tmp.md "$f"; done
cat > Jonas_Lindqvist_Resume.md <<'RESUME'
Jonas Lindqvist (fictional)
Support Manager, Denver, CO
Pineharbor Software, Support Manager, 2018 to present. Leads 9 people. Cut first-reply time from 6 hours to 2.
RESUME
