#!/usr/bin/env bash
set -euo pipefail
REPO="$(cd "$(dirname "$0")/../../../.." && pwd)"
source "$REPO/scripts/eval-fixtures/maya-profile.sh"
mkdir -p profile
cat > profile/settings.md <<'SETTINGS'
# Settings

- RESUME_SOURCE: Maya_Okafor_Resume.md
- APPLICATIONS_ROOT: Resumes
- OUTPUT_FILE_NAME: Maya_Okafor_Resume.pdf
- RESUME_LENGTH_PAGES: 2
- TRACKER: tracker/pipeline.csv
- USE_PAST_CHATS: no
- SETUP_NEXT: done
SETTINGS
mkdir -p tracker
cat > tracker/pipeline.csv <<'ROWS'
id,company,role,level,location,source,contact_name,contact_title,link,date_found,fit_score,stage,outreach_status,applied_date,resume_used,interview_dates,last_contact,next_step,next_step_due,notes,connection,warm_intro
haulspring-director-of-product-2026-12,Haulspring,Director of Product,Director,Remote US,LinkedIn post,Sam Ortega,CPO,,2026-12-02,17,Contacted,Sent,,,,2026-12-02,Follow up,2026-12-09,Contact confirmed 2026-12-02.,,
parcelvane-group-pm-2026-12,Parcelvane,Group Product Manager,Senior IC,Chicago,job board,,,,2026-12-02,15,Lead,,,,,,Tailor resume,2099-01-04,,,
ROWS
