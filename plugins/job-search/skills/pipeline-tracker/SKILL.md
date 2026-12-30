---
name: "pipeline-tracker"
description: "Keep the user's job search pipeline in one place: every lead, application, outreach, interview and follow-up. Adds and updates rows, moves leads through stages, flags follow-ups that are due, and gives a weekly summary. Use when the user says \"add this to my tracker\", \"I applied to X\", \"I heard back from Y\", \"what's due this week\", \"where do things stand\", \"update the tracker\", \"what's next\", \"show my hiring manager leads\", \"I asked Dev for an intro\", \"Dev introduced me\", or when find-hiring-managers, hiring-manager-outreach, tailor-resume or mock-interview hands over a lead or an update."
---

# Pipeline Tracker

One row per opportunity. Every other skill in `job-search` reads from it or writes to it, so the user always knows what's open, what's waiting on them, and what's gone quiet.

## Where the tracker lives

Read `profile/settings.md` in the working folder you were started in. Never search other folders or the rest of the computer for a profile or tracker; if `profile/` is missing, say so and offer the `setup:setup` skill (or `setup` if that's the only one listed).

If `profile/settings.md` says `USE_PAST_CHATS: no`, use only the working folder and this conversation, even if you remember more about the user.

Read `TRACKER` from `profile/settings.md`. It can be:

- **A local CSV** (default): `tracker/pipeline.csv` in the working folder. It's gitignored, so it never ends up in a repo.
- **A Google Sheet**, if the user has the Google Sheets connector and gives the sheet's link. Use the same columns.

No tracker yet: create the CSV with the header row below and tell the user where it is.

## Columns

`id, company, role, level, location, source, contact_name, contact_title, link, date_found, fit_score, stage, outreach_status, applied_date, resume_used, interview_dates, last_contact, next_step, next_step_due, notes, connection, warm_intro`

- `source`: LinkedIn post / job board / referral / recruiter / other
- `resume_used`: path to the tailored PDF from `tailor-resume`
- `id`: company plus role plus month, e.g. `acme-product-manager-2026-11`, so the same opportunity never gets two rows
- `outreach_status`: `Drafted → Intro requested → Intro made → Sent → Replied`. Cold outreach skips the two intro steps.
- `contact_name`: the person hiring, or your best guess. When it's a guess, start `notes` with "Contact is a best guess." and show the name with "(best guess)" after it. When the user confirms or corrects it, replace that sentence with "Contact confirmed [date]."
- `connection`: how the user is linked to the contact, in a few words ("Mutual: Dev Kapoor; both at Quillmoor, no overlap"). Blank if none.
- `warm_intro`: who the user asked for an intro ("Dev Kapoor"). Blank for cold outreach.

**Older trackers:** `connection` and `warm_intro` were added at the end so existing files keep working. If an existing CSV's header lacks them, append both to the header and an empty value to every row, tell the user in one line, and never reorder or rename the existing columns.

## Stages

`Lead → Contacted → Applied → Screening → Interviewing → Offer → Closed`

`Closed` always gets a reason in `notes`: rejected, withdrew, accepted, or went quiet.

## Customize this

Safe to change: columns (add, never rename an existing one without migrating), stage names, follow-up timing.
Keep: one row per opportunity, the `id` rule, and asking before deleting anything.

## Actions

### Add
Take the fields from the user or from the skill that called you. Check for an existing row with the same `id` first; if there is one, update it instead. Set `next_step` and `next_step_due` for every new row. Confirm the row in one line.

### Update
Find the row by company and role. Change only the fields that moved. When the stage changes, add a dated line to `notes` ("2026-11-18: moved to Screening, recruiter call booked"). Set the next step.

Updates from other skills:
- `tailor-resume` → `resume_used`, and stage `Applied` once the user says they submitted
- `mock-interview` → `interview_dates`, readiness score in `notes`
- `find-hiring-managers` → new rows at stage `Lead` or `Contacted`
- `hiring-manager-outreach` → `connection`, `warm_intro`, and `outreach_status` (`Drafted`, or `Intro requested` when the user asks a mutual connection for an intro)

### Follow-ups due
Always re-read TRACKER before answering; never answer from memory of the conversation. Give every due date as an actual date with its weekday ("Tue Nov 25"), not "this week" or "next week" alone, and use today's date to decide what is due.

Flag every row where `next_step_due` is today or earlier, and every row stuck in one stage too long. Default timing:

| Stage | Nudge after |
|---|---|
| Contacted (no reply) | 5 business days, then once more after 7; then mark Closed (went quiet) |
| Applied | 7 business days |
| Intro requested (no reply from the mutual contact) | 3 business days: nudge the contact once. 7 days after the ask with still no intro: fall back to the cold message to the hiring manager, and set `outreach_status` to `Sent` once the user sends it |
| Intro made | Message the hiring manager within 1 business day, while the intro is fresh |
| After an interview | 2 business days for a thank-you if none sent, then 5 for a status check |

Offer to draft each follow-up. Use `profile/voice.md` for the wording.

### Hiring manager leads
When the user asks for their hiring manager leads, contacts or people to message, show the rows that have a `contact_name` and aren't `Closed`, best `fit_score` first: contact / company / role / connection / outreach status / next step with its due date, marked when it's overdue. It's a view of the same tracker, so there's no second file or tab to keep up. If any contact is a best guess, end by asking about the first of those: "Is [name] the right person for [role]?"

### What's next
When the user says "what's next?" or comes back without a clear ask, re-read TRACKER and `profile/settings.md`, then give **one** thing to do, never a list. Take the first that applies:

1. `SETUP_NEXT` in `profile/settings.md` is a number: setup isn't finished, so load the `setup:setup` skill (or `setup` if that's the only one listed) and go on from that question.
2. An interview in the next 3 days: offer a mock interview.
3. A follow-up that's due: offer to draft it. Take the most overdue, by the rules under "Follow-ups due".
4. The `Lead` with the best `fit_score`: if `resume_used` is empty, offer to tailor the resume. If it's filled in, never offer to tailor again: ask whether they've applied, or offer to draft the message if there's a contact and none has been drafted. Leave out a lead the user put off until its `next_step_due` comes round.
5. Nothing open: ask them to paste a job or a hiring manager's post they like. That request is the question.

When the user says no or not now, move that row's `next_step_due` to when they'd rather do it (a week from today if they don't say), so tomorrow's answer is different.

Say what it is and why it comes first, in two sentences at most, then ask one question that starts it, yes-or-no except for step 5.

### Weekly summary
Counts by stage, what moved this week, what's due next week, and conversion so far (contacted → reply, applied → screen, screen → interview). Show the reply rate for warm outreach (rows with `warm_intro`) and cold outreach separately, so the user can see whether intros are worth the extra step. Keep it to one table and three lines. End with the single most useful thing to do this week.

## Never

- Delete a row without asking. Closing it is almost always the better move.
- Put the tracker inside a public repo.
- Change a row from another skill's handoff without telling the user what changed.
- Share, export or paste the tracker anywhere outside the user's working folder. It holds other people's names (contacts and mutual connections).
