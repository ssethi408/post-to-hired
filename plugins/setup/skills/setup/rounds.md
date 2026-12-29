# Longer rounds

First-time setup (`SKILL.md`) asks 9 short questions and leaves the rest for later. These rounds add depth, one profile file at a time. Run one only when:

- the user asks for it ("add more stories", "set up my LinkedIn profile", "do the full setup"), or
- another skill hands off here because it needs that file (`linkedin-post` and `linkedin-funnel-playbook` need Round 5 before the first LinkedIn post; `mock-interview` works better after Round 3).

How to run them:

- **Run only the round that's needed.** Say which one it is and what it unlocks, in one line.
- **Read what's there first.** Skip every question the profile already answers, and never overwrite a file without asking.
- **One question per message**, with a suggested answer where you can make one. "Skip" is always fine: leave the field as `[TODO]` and move on.
- **Show the file when the round is done** and ask "Anything to change?". Then go back to what the user was doing.

## Round 1: targets.md (job search, tailoring, mock interviews)

Pull from the resume first: current title, level, industry, location.

Ask:
1. What roles and titles are you going for? Any you'd rule out?
2. What level: individual contributor, manager, director, executive?
3. Which industries or kinds of company (size, stage)?
4. Location and remote preference?
5. Compensation floor? (Optional. Say it's only used to flag mismatches and never leaves their computer.)
6. Dealbreakers, and any dream companies?

Write `profile/targets.md` in the shape of `templates/targets.md`.

## Round 2: settings.md (tailoring and tracker)

Ask:
1. Where is your master resume? (Path to a .docx. If they only have a PDF, say tailoring works best from a .docx and offer to continue with what they have.)
2. Where should tailored resumes go? Default: a `Resumes` folder inside the working folder.
3. What should every tailored PDF be called? Suggest `Firstname_Lastname_Resume.pdf`.
4. How many pages? Default 2 for 10+ years of experience, otherwise 1.
5. Tracker: a local CSV (default `tracker/pipeline.csv`) or a Google Sheet (paste the link)?

Write `profile/settings.md` in the shape of `templates/settings.md`. If they chose a CSV, offer to create it with this header row (the same columns the pipeline-tracker skill uses):

```
id,company,role,level,location,source,contact_name,contact_title,link,date_found,fit_score,stage,outreach_status,applied_date,resume_used,interview_dates,last_contact,next_step,next_step_due,notes,connection,warm_intro
```

## Round 3: about-me.md (stories, used everywhere)

Pull from the resume first: draft a 3 to 5 line career summary and list the 4 to 6 results on it that could become stories.

Then ask:
1. Here's the summary I drafted. What's wrong or missing?
2. Pick 3 of these results. For each: what was the situation, what did *you* do, what was the result, what did you learn?
3. A time something went wrong and what you did about it.
4. A disagreement with a manager or stakeholder and how it ended.
5. A decision you made without enough information.
6. Anything you're proud of that isn't on the resume.

Write `profile/about-me.md` in the shape of `templates/about-me.md`, each story in the template's format, with the question types it's good for. Mark anything internal to an employer (customer names, internal numbers) as `[private: interview only]`. Those can be told in an interview but not posted.

## Round 4: voice.md (posts, outreach, rewrites)

Best input: 2 or 3 things they wrote themselves (posts, emails, a doc). Analyze those first: sentence length, how they open, how they close, words they use often, punctuation habits, lists vs. prose. Show your read in 5 lines and ask if it's right.

Then ask:
1. Describe how you want to sound in three words.
2. Words or phrases that make you cringe?
3. How do you open a post: story, number, opinion, question?
4. How do you end one?
5. Emojis, em-dashes, hashtags: yes or no?
6. "I" or "we" when talking about team work?

Write `profile/voice.md` in the shape of `templates/voice.md`. Put their own samples in the Samples section only after checking them for private details with the user.

## Round 5: author.md (LinkedIn only)

This is the linkedin-funnel-playbook's SETUP, run here so the user does it once. Ask the playbook's five questions, one at a time:

1. Who do you want engaging with your posts? 2 or 3 reader types: role, context, what they're working through.
2. What does each reader type get from following you, in their words?
3. What does good engagement look like at 90 days (give a number) and at 1 year?
4. Proof bank: build it from `profile/about-me.md`, then ask the user to mark each item verified or unverified, and shareable or not. Employer-internal items default to not shareable.
5. Jargon: 10 to 15 words from their field a stranger wouldn't know.

Also ask: 2 or 3 topics to be known for, follower count, how often they post now, target posts per week, how long they'll give a change before judging it, and their last 3 posts if they have any.

Write `profile/author.md` in the shape of `templates/author.md`.

## Round 6 (optional): interview-rubric.md

Only if they use mock interviews and their field has its own bar. Ask: "What does a great answer look like in your field that a general interviewer might miss?" Turn the answer into 1 to 3 extra rubric rows and write `profile/interview-rubric.md` in the shape of `templates/interview-rubric.md`.
