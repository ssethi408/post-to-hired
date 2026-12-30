#!/usr/bin/env bash
set -euo pipefail
REPO="$(cd "$(dirname "$0")/../../../.." && pwd)"
source "$REPO/scripts/eval-fixtures/maya-profile.sh"
mkdir -p tracker
cat > tracker/pipeline.csv <<'ROWS'
id,company,role,level,location,source,contact_name,contact_title,link,date_found,fit_score,stage,outreach_status,applied_date,resume_used,interview_dates,last_contact,next_step,next_step_due,notes,connection,warm_intro
fernwick-director-of-product-2026-12,Fernwick Logistics,Director of Product,Director,Remote US,job board,Priya Raman,VP Product,,2026-12-01,18,Lead,,,,,,Draft outreach,2026-12-03,Contact is a best guess. Found on the company's team page.,,
haulspring-director-of-product-2026-12,Haulspring,Director of Product,Director,Remote US,LinkedIn post,Sam Ortega,CPO,,2026-12-02,17,Contacted,Sent,,,,2026-12-02,Follow up,2026-12-09,Contact confirmed 2026-12-02.,,
parcelvane-group-pm-2026-12,Parcelvane,Group Product Manager,Senior IC,Chicago,job board,,,,2026-12-02,15,Applied,,2026-12-02,,,,Check status,2026-12-11,,,
oldco-head-of-product-2026-11,Oldco,Head of Product,Director,Remote US,LinkedIn post,Dana Whitlock,CEO,,2026-11-10,16,Closed,Sent,,,,2026-11-12,,,Went quiet,,
ROWS
