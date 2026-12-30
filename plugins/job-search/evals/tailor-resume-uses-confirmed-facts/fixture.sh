#!/usr/bin/env bash
set -euo pipefail
REPO="$(cd "$(dirname "$0")/../../../.." && pwd)"
source "$REPO/scripts/eval-fixtures/maya-profile.sh"
python3 -I "$REPO/scripts/eval-fixtures/maya-resume.py"
printf '\n## Confirmed facts\n- Quillmoor Freight: also owned the carrier mobile app, used by 12,000 carriers a week (confirmed 2026-11-20)\n' >> profile/about-me.md
