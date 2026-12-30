---
name: "setup"
description: "Set up a new user's post-to-hired profile in 9 short questions, one at a time, starting with their resume and ending with a fit check on a real job. Writes the profile/ files every other skill reads: targets.md, settings.md, about-me.md and voice.md, and later author.md and interview-rubric.md. Use when the user says \"set me up\", \"set up post-to-hired\", \"create my profile\", \"get started\", \"onboard me\", \"continue setup\", or when another skill finds no profile/ folder. Also use to add depth or update one part later (\"update my voice\", \"change my targets\", \"add more stories\", \"set up my LinkedIn profile\")."
---

# Setup

Gets a new user from nothing to a first useful result: 9 short questions, one at a time, then a fit check on a real job. Everything else can wait until a skill needs it.

## Files bundled with this skill

Paths below are relative to this skill's own folder (the folder this SKILL.md is in), not the user's working folder.

- `templates/`: one blank template per profile file. Write every profile file in the shape of its template.
- `rounds.md`: the longer rounds (more stories, voice, LinkedIn author profile, interview rubric). Read it only when one is needed. Never run it during first-time setup.
- `example/maya-okafor/`: a complete profile for a fictional product manager, for trying the skills first.
- `example/sample-job.md`: a fictional job posting, for a user who has no job to check yet.

## Rules

- **One question per message**, as worded in the table. Never show the next question, a list of what's coming, or two numbered questions together. Start each with its number: "**3 of 9**".
- **Say what to do.** Every message ends on the question, so the user always knows what's next.
- **Offer an answer.** Where the resume suggests one, show it, so "yes" is enough. "Skip" always works: never ask again. Use the default in the table, say which one you used in a few words ("I'll go with Austin, plus remote."), and ask the next question in the same message.
- **Take what they give you.** If one message answers several questions, save them all and go to the next open one. Never ask something the resume or an earlier message already answered.
- **Save after every answer**, without showing the file or asking for approval. Then set `SETUP_NEXT` in `profile/settings.md` to the next open question's number before you send the message, so setup can continue there if the user stops.
- **Never invent.** Write `[TODO]` in any field you don't have an answer for, "None" only when the user said there are none, and "prefer not to say" when they'd rather not answer.
- **Keep it short.** A sentence or two around each question. Name the resume file when you need to, but no other files, folders or skills while asking.

## Before question 1

Look at the working folder you were started in. Never search other folders.

- **No `profile/` folder:** start. Say in one line: "9 short questions, then I'll check a real job for you. Say skip or stop any time." Then ask question 1 in the same message.
- **`profile/settings.md` has a number in `SETUP_NEXT`:** say "Welcome back" and ask that question.
- **Every file starts with the `EXAMPLE PROFILE` line:** say you'll replace the example with their own details, then start at question 1.
- **Any other profile:** say what's there and what's still `[TODO]`, and ask which part to change. Never overwrite a file without asking.
- **No folder you can write to** (for example a plain web chat): say that setup needs a folder on their computer to remember their answers, tell them to make one called "Job Search" and open it in Claude Cowork or Claude Code, and stop there.
- **They ask to try the example first:** see "Example profile" below.

## The 9 questions

| # | Ask | Default if skipped |
|---|---|---|
| 1 | "Add your resume to this folder, or attach it here. If you have more than one, pick the one you send most." If the folder already has one resume, name it and ask if it's the right one. If it has several, list them, suggest the one changed most recently, and ask which they send most. | With a resume in the folder, use the one you suggested. With none, ask question 3 without it |
| 2 | "Should I start fresh, or also use what Claude already knows about you from past chats? I suggest fresh." | Fresh |
| 3 | "Here's what I read: [current or last title], [level], [years] years, [industry], [city]. Is anything wrong?" Without a resume, ask for these in one line. | Keep what the resume says |
| 4 | "Which job titles do you want next? From your resume I'd suggest [three titles]. Is there anything you'd rule out?" | The suggested titles |
| 5 | "Where can you work: remote, hybrid or on site, and near which city?" If you know their city, suggest it. | The resume's city, plus remote |
| 6 | "This one stays in your own folder: any dealbreakers, or a minimum salary?" | Leave both as `[TODO]`. Say you won't rule anything out for now |
| 7 | "Which two of these are you proudest of, and is either one private to your employer?" List up to four results from the resume first, numbered, then ask. | The top two, marked private. Say you'll keep them out of messages until the user says they're fine to share |
| 8 | "Paste an email or post you wrote, so messages sound like you." | Plain and friendly. Keep the template's hard rules |
| 9 | "Paste a job you're curious about: its text, or a link. No job yet? Say skip and I'll show you on a made-up one." | Run the fit check on the sample job straight away |

What to save, and where:

- **1:** `profile/settings.md`, in the shape of `templates/settings.md`. Set `RESUME_SOURCE` to the resume's path. If it was attached, save a copy in the working folder first. Set `OUTPUT_FILE_NAME` to `Firstname_Lastname_Resume.pdf`, and `RESUME_LENGTH_PAGES` to 2 for 10 or more years of experience, otherwise 1. Keep the template's other values. These are never questions. Protect the folder first (see "Privacy").
- **2:** `USE_PAST_CHATS` in `profile/settings.md`: `no` for fresh, `yes` otherwise. On `no`, use only this folder and this conversation, in setup and in every skill after it, even if you remember more. If the user asks, say that this doesn't switch off Claude's memory itself. That's in their Claude settings.
- **3:** the career summary in `profile/about-me.md`, in the shape of `templates/about-me.md`. Add their schools and employers with dates from the resume, since outreach looks for shared ones. If they correct something the resume says, save the correct version and mention once that the resume still has the old one.
- **4, 5, 6:** `profile/targets.md`, in the shape of `templates/targets.md`. Take the level from the titles they chose, and the industries from the resume.
- **7:** two stories in `profile/about-me.md`. Fill in only what the resume or the user said, and leave the rest as `[TODO]`. Mark a private one `[private: interview only]`. It can be told in an interview, but never goes in a post or a message.
- **8:** `profile/voice.md`, in the shape of `templates/voice.md`. Work out how they write from the sample, use it for style and never as a source of facts, and put the sample in the Samples section without names, addresses or anything else private.

## Finish: the fit check

This is the point of setup, so do it straight after question 9, in the same reply. Don't stop to ask or explain first: save the tracker row, the posting and `SETUP_NEXT` before you write the reply, and write the reply only when all seven steps are done.

1. **Get the posting.** Use pasted text as it is. Fetch a link, unless it's a LinkedIn page: never open those, and ask the user to paste the text instead. If a page comes back empty, ask for the text too. For the sample job, read `example/sample-job.md` and say it's made up.
2. **Score it** from 1 to 5 on each of role, level, location, and industry or company, against `profile/targets.md`. That's a score out of 20. For industry, 5 is the same one, 3 is one where their work carries over (say what does), and 1 is unrelated.
3. **Compare the requirements** with the resume. Use only what's written there, in its own words and numbers. Never relabel it (11 years in B2B software is not 11 years in product; 6 years in logistics is not 6 years in freight marketplaces) and never add to it (a feature the resume says was shut down was not necessarily launched by them). Years you can count from dates are fine. A missing skill is a gap, not something to explain away. Then set the role score by how many of the must-haves the resume shows, not by the title alone: 5 with none missing, 4 with one, 3 with two, 2 with three, 1 with more. One the resume shows in part counts as shown, but say so under "What's missing". Must-haves are the experience, skills and credentials the posting requires. Leave out nice-to-haves and general traits and working relationships, such as "strong communicator" or "works well with sales".
4. **Show it** in this shape, and nothing longer:

```
**[Role] at [Company]: [Pursue | Maybe | Pass], [score] out of 20**
[One sentence on why.]

- **What matches:** [two or three, each with the evidence from the resume]
- **What's missing:** [the gaps that matter, or "nothing important"]
```

   Pursue is 16 or more, Maybe is 12 to 15, and Pass is under 12. Two limits come before the score: any dealbreaker makes it a Pass, and with two or more missing must-haves the total is never more than 15, so a Maybe at best. Say so in the one sentence when a limit applies.
5. **Save it** as the first row of the tracker at `TRACKER` in `profile/settings.md`, unless it was the sample job. Create the file with this header (the same columns the pipeline-tracker skill uses), set `stage` to `Lead`, put the score in `fit_score`, `source` to `other` unless they said where it came from, `id` to company, role and month (`acme-product-manager-2026-11`), `next_step` to what you're about to offer, and `next_step_due` to 2 business days from today. Save the posting's text as `tracker/postings/[id].md`, since postings get taken down and tailoring needs it. For a Pass, set `stage` to `Closed` with the reason in `notes`, and leave both blank.

```
id,company,role,level,location,source,contact_name,contact_title,link,date_found,fit_score,stage,outreach_status,applied_date,resume_used,interview_dates,last_contact,next_step,next_step_due,notes,connection,warm_intro
```

6. **Wrap up in two lines at most:** the job is in their tracker, and their answers are saved in this folder on their computer. Mention that they can say "what's next?" any day. For the sample job, say only that their answers are saved.
7. **End on one next step**, as a yes-or-no question. Never a menu. It is the last thing in the message: put any caveat before the wrap-up, never after the question and never as a second thing to do.
   - Pursue or Maybe: "Should I tailor your resume for this one?"
   - Pass: "Want to paste another job?"
   - The sample job: "When you find a real one, paste it here and I'll check it. Want a few tips on where to look?"

Set `SETUP_NEXT` to `done` before you send this message.

If they say yes to tailoring, load the `tailor-resume` skill (it may be listed as `job-search:tailor-resume`). It needs a `.docx` and two free programs to make the PDF. That comes up only now, never during the questions. If they say no or not now, set the row's `next_step` to "Decide whether to apply" and `next_step_due` to a week from today, so "what's next?" doesn't repeat the offer tomorrow.

## Privacy

Do this right after question 1, and again whenever setup continues in a new conversation, without making it a step the user sees:

- If the working folder is inside a git repository, make sure `.gitignore` covers `profile/`, `tracker/`, `posts/`, `Resumes/`, `*.docx`, `*.pdf` and the resume file itself. Add what's missing. If the repository looks public, warn the user and suggest another folder before going on.
- Leave home addresses, phone numbers, personal emails and other people's private details out of every profile file. No skill needs them there; the resume has the contact details.

## Example profile

For "try the example first" or "set me up with the example profile":

1. Copy every `.md` file from `example/maya-okafor/` except `README.md` into `profile/`. Copy each one with Read and Write rather than shell commands, so it works the same everywhere.
2. Add this first line to each copy: `<!-- EXAMPLE PROFILE: fictional. Run setup again to replace it with your own. -->`
3. Do the git check under "Privacy".
4. Tell the user that Maya Okafor is fictional, that every skill writes as Maya until they say "set me up", and that tailoring a resume and mock interviews need their own real resume.

## Adding more later

Setup leaves out what most people don't need on day one. Read `rounds.md` and run the one round that fits when:

- **Their first LinkedIn post:** Round 5, the author profile. `linkedin-post` and `linkedin-funnel-playbook` hand off here for it.
- **Their first mock interview:** offer Round 3 for more stories. Don't hold up the interview if they'd rather start.
- **They ask** for more on their voice, targets, settings or interview scoring, or for "the full setup".

To change one thing ("update my voice", "add a story", "change my targets"), open just that file, show what's there, ask only about the part that's changing, and show the edit before saving.
