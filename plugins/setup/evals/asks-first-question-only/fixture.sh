#!/usr/bin/env bash
set -euo pipefail
REPO="$(cd "$(dirname "$0")/../../../.." && pwd)"
git init -q .
cat > Maya_Okafor_Resume.md <<'RESUME'
Senior Product Manager | Chicago, IL (remote) | maya.okafor@example.com
Senior product manager with 11 years in B2B software, the last 6 in logistics. 
Leads a team of 4 PMs owning carrier onboarding and payments.
Quillmoor Freight, Senior Product Manager, 2020 to present
Cut carrier onboarding from 9 days to 2 by automating insurance checks; drop-off fell from 30% to 11%.
Shut down same-day pay after 6 months at 4% adoption and moved the team to onboarding.
Built three pricing rules that covered 4 of the 5 largest shippers in 7 weeks.
Manage 4 product managers.
Ledgerline Payroll, Product Manager, 2016 to 2020
Owned the employer onboarding flow for a payroll product.
Brightway Brokerage, Business Analyst, 2013 to 2016
Analyzed lane pricing and carrier performance for a freight brokerage.
B.S. Industrial Engineering
RESUME
