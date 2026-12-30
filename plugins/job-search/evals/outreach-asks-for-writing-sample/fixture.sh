#!/usr/bin/env bash
set -euo pipefail
REPO="$(cd "$(dirname "$0")/../../../.." && pwd)"
source "$REPO/scripts/eval-fixtures/maya-profile.sh"
cp "$REPO/plugins/setup/skills/setup/templates/voice.md" profile/voice.md
