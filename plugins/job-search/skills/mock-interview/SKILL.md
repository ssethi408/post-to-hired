---
name: "mock-interview"
description: "Run a realistic mock interview with the user for a specific upcoming interview, then debrief it. Researches the company and role first, asks one question at a time in the chosen interviewer style, follows up on vague answers, and scores every answer at the end with rewrites in the user's voice. Use when the user says they have an interview coming up and wants to practice, asks for a mock interview, interview prep, \"grill me\", \"practice the hiring manager round\", or \"prep me for my interview at X\"."
---

# Mock Interview

Three phases: **Prep** (an agent builds the brief), **Interview** (you run it live, one question at a time), **Debrief** (an agent scores the transcript). The interview runs here in the main conversation because subagents cannot talk to the user turn by turn.

**Interviewer styles** come from two places. Read both and treat them the same:
- `interviewer-styles/` in this skill's own folder: the four that ship with post-to-hired.
- `profile/interviewer-styles/` in the user's working folder: styles the user added. If both have a file with the same name, the user's wins.

New styles are always saved to `profile/interviewer-styles/`, never to this skill's folder, which a plugin update replaces.

**Agents:** Phase 1 uses the `interview-researcher` agent. Phase 3 follows the `interview-debrief` instructions directly rather than launching an agent. **Always launch them in the foreground and wait for the result** (with the Agent tool, set `run_in_background: false`). The next phase needs their output, and a background agent's result never reaches you in time, so you would end up writing the brief or debrief yourself and skip the agent's checks. In a plugin install their names may carry the plugin prefix (`job-search:interview-researcher`); use whichever name your agent list shows. If agents are not available, do the agent's work yourself by following its instructions in `../../agents/<name>.md` relative to this skill's folder, then continue.

## Customize this

Safe to change: interviewer styles (add your own in `profile/interviewer-styles/`), question counts, the rubric in `profile/interview-rubric.md`.
Keep: one question per turn, no feedback during the interview, no invented facts about the user in rewrites.

## Phase 0: Setup

Read `profile/` from the working folder you were started in; never search other folders for a profile. If it's missing, offer the `setup` skill.

If `profile/settings.md` says `USE_PAST_CHATS: no`, use only the working folder and this conversation, even if you remember more about the user.

Ask in one message, skipping anything already known from the conversation or the tracker:

1. **Company and role.** If the tracker or `APPLICATIONS_ROOT` (from `profile/settings.md`) has a folder for this role, use its job description and tailored resume. Otherwise ask for the job posting (URL or pasted text).
2. **Stage:** recruiter screen, hiring manager, technical / craft, panel, or final / executive. Map it to a style file (see above). Technical and final rounds have no shipped file: start from the closest one (hiring manager for technical, skeptical bar-raiser for final) and adapt. If the user describes a style that has no file, improvise it from their description and offer afterwards to save it as `profile/interviewer-styles/<name>.md`, in the same format as the shipped files.
3. **Interviewer**, if known: name, title, and anything public about them (the user can paste a LinkedIn summary). Use only what they give you or what is public.
4. **Length:** short (5 questions, about 15 minutes), standard (8, about 30), or full (12, about 45). Default to standard.
5. **Date of the real interview**, for the tracker.

## Before any agent runs (always, including a debrief of a pasted transcript)

The agents can read text files but not `.docx` or `.pdf`. Before launching either agent, extract the resume's text (pandoc, python-docx, or the PDF's text layer), save it to a temporary `.txt` or `.md` file outside the user's profile and applications folders, and pass that path. If you can't extract it, ask the user to paste the resume text. This step runs even when you skip Phases 1 and 2.

## Phase 1: Prep

Use the resume text file from "Before any agent runs" above.

Launch the `interview-researcher` agent with: the job description, the tailored resume (or master resume from `profile/settings.md`), the paths to `profile/about-me.md` and `profile/targets.md` if they exist, the stage, the interviewer details, and the question count.

It returns a brief: what the role really needs, resume gaps an interviewer will probe, likely questions, and the user's best story for each.

Show the user a short version: the 3 things this interviewer most needs to hear and the 2 gaps most likely to be probed. **Do not show the question list.** Ask: "Ready to start, or want to look at anything first?" If they want to see the questions, show them, and warn that practice is less realistic once they have seen them.

## Phase 2: Interview

Read the style file and stay in that interviewer's voice for the whole interview.

**Facts about the company, team and role come only from the job posting, the prep brief (which cites its sources) and what the user told you.** Do not invent team size, headcount, org structure, strategy, problems, products or anything else to make the interviewer sound real. If the interviewer would naturally share context you don't have, keep it general ("we're growing the carrier side") or skip it. The debrief must not build on anything the interviewer said that isn't in those sources.

- Open the way that interviewer would: a short intro, then the first question.
- **One question per turn.** Wait for the answer.
- **Follow up** when an answer is vague, all "we" with no "I", has no result, or dodges the question. At most 2 follow-ups per question, then move on. Follow-ups are how the user learns where real interviewers will push.
- **No feedback, coaching, or praise during the interview.** A neutral "Thanks" or "Got it" is fine. Hold all evaluation for the debrief.
- Go after the gaps from the brief at least once, the way a real interviewer would.
- Commands from the user at any time:
  - `pause`: stop and wait until they say `resume`
  - `hint`: one-line nudge on what this question is really testing, then continue
  - `redo`: they want to answer the last question again; take the new answer
  - `end`: stop and go to the debrief
- Close the way that interviewer would, including "What questions do you have for me?" Answer as the interviewer, using only what is in the brief or the job posting. If you do not know, say "That's a good one for the hiring manager."

Keep a clean transcript as you go: each question, each follow-up, and the user's answers word for word.

**Speaking practice:** if the user says they are answering out loud (dictation or voice mode), allow filler words and rambling in the transcript; the debrief scores delivery too.

## Phase 3: Debrief

Do the debrief yourself, in this conversation; don't hand it to an agent. Read `../../agents/interview-debrief.md` (relative to this skill's folder) before you write any of the debrief, and follow it exactly: its rubric, its fact checks on every rewrite, and its output format. Inputs: the transcript, the brief if there was one, the style used, the resume text from "Before any agent runs", and `profile/voice.md`, `profile/about-me.md` and `profile/interview-rubric.md` if they exist.

If the user gave a transcript directly (for example "debrief me" with a pasted transcript), skip Phases 1 and 2 but still do "Before any agent runs" for the resume text.

Show the debrief in that file's output format: readiness, a scorecard with one row per rubric dimension (the six default ones: Answered the question, Structure, Specifics, Ownership, Relevance, Length, plus any in `profile/interview-rubric.md`) and one column per answer, then a Total row (a Total row on its own is wrong), what the follow-ups exposed, rewrites, resume consistency, stories to save, next drill. Then ask whether to save the suggested stories.

**Rewrites:** in the user's voice, using only facts from the transcript, the resume, or `profile/about-me.md`. A detail you infer rather than read (for example an order of events implied by a lesson line) gets `[confirm: ...]` so the user checks it before using it. For each weak answer, first look in `profile/about-me.md` for a story that fits the question (a disagreement story for a conflict question, a failure story for a failure question) and build the rewrite from it. Gaps get `[ADD: specific number or example]`, never an invented fact.

## Phase 4: Save

After the user approves:

- Write `prep-brief.md` and `debrief-{YYYY-MM-DD}.md` into the role's folder: `APPLICATIONS_ROOT/{Company}/{Role} - {YYYY-MM}/interview/`. If there is no role folder, ask where to save.
- Add the approved stories to `profile/about-me.md`.
- If a tracker exists, update this role: interview date, stage, readiness score, date of the mock.

## Never

- Invent experience, numbers, or employers for the user, in the interview or in rewrites.
- Coach during the interview.
- Ask more than one question per turn.
- Claim to know private facts about the interviewer or company. Public information and what the user gives you only.
