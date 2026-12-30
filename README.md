# post-to-hired

Claude skills for a job search that runs on LinkedIn: write posts the right people reply to, tailor your resume to every role, and practice the interview before it happens.

Every skill holds the method. Your name, voice, stories and targets live in a `profile/` folder on your own computer that only you have. Install the plugins, let the setup skill build your profile, and the skills write like you and work toward the jobs you want.

You don't need to clone or fork this repo to use it. Fork it only if you want to change the skills themselves (see [Changing the skills](#changing-the-skills)).

## What's inside

In Claude Code, each skill shows up with its plugin's name in front, for example `job-search:mock-interview`. You don't need to type the names: describe what you want and the right skill runs.

**`setup` plugin**

| Skill | What it does |
|---|---|
| `setup` | Asks 5 short questions, one at a time, starting with your resume, then checks how well a real job fits you. Adds more later, only when a skill needs it. Can load a fictional example profile so you can try everything first |

**`linkedin-content` plugin**

| Skill | What it does |
|---|---|
| `linkedin-post` | The default path for a post: picks the stage, reader and reply hook, drafts in your voice, humanizes it, then gates it against five rules |
| `linkedin-funnel-playbook` | Plans a week of posts, checks a draft against the five rules, or works out why a post flopped. Three stages: REACH, TEACH, CONVERSATION |
| `the-humanizer` | Finds AI-sounding patterns, scores the draft on four dimensions, and rewrites it in a human voice. Learns new patterns after every review |
| `karpathy-post-review` | Line-level review of a post using four principles: think first, keep it simple, make surgical edits, write toward a goal |

**`job-search` plugin**

| Skill / agent | What it does |
|---|---|
| `find-hiring-managers` | Qualifies hiring-manager posts you find on LinkedIn against your targets, researches the role, and drafts outreach in your voice. You do the searching and sending |
| `hiring-manager-outreach` | Checks how you're connected to a hiring manager (mutual connections, shared school or employer), suggests a warm intro, and drafts a short message that ties your real results to the posting |
| `pipeline-tracker` | One row per opportunity, from lead to offer. Tells you the one thing to do next, lists your hiring manager leads, flags follow-ups that are due and gives a weekly summary |
| `tailor-resume` | Tailors your master resume to a job description, reviews every change with you, then saves a PDF per application. Remembers facts you confirm, so it never asks twice |
| `mock-interview` | Runs a live mock interview for a specific role and stage, one question at a time, then debriefs every answer |
| `interview-researcher` (agent) | Builds the prep brief: what the role needs, gaps you'll be probed on, likely questions, your best story for each |
| `interview-debrief` (agent) | Scores the transcript, checks it against your resume, and rewrites your weakest answers without inventing facts |

Interviewer styles included: recruiter screen, hiring manager, skeptical bar-raiser, panel. Add your own in `profile/interviewer-styles/`.

## Quickstart

**1. Install.** In Claude, open **Customize**, then **Plugins**. Choose **Add marketplace**, enter `ssethi408/post-to-hired`, and add two plugins: **setup** and **job-search**. Add **linkedin-content** later, when you want help with posts.

**2. Make a folder.** Create a folder called `Job Search`, put your resume in it (a `.docx` works best), and open that folder in Claude Cowork or Claude Code. Your answers are saved there, so a plain web chat can't run setup.

**3. Say "set me up".** You get 5 short questions, one at a time, starting with your resume. Most have a suggested answer, "skip" always works, and you can stop and come back to the same question.

**4. Get your first result.** The last question asks for a job you're curious about. Claude scores it against what you want, shows what matches and what's missing, and saves it as the first row in your tracker.

After that, say *"what's next?"* any day for the one most useful thing to do.

Claude may ask permission the first time a skill reads or writes a file. That's expected.

<details>
<summary>Installing with commands in Claude Code</summary>

```
/plugin marketplace add ssethi408/post-to-hired
/plugin install setup@post-to-hired
/plugin install job-search@post-to-hired
/plugin install linkedin-content@post-to-hired
```

If the skills don't show up right away, restart Claude Code.
</details>

### For resume PDFs only

Tailoring a resume into a PDF also needs Python with `python-docx`, and LibreOffice. You don't need either for setup, fit checks, outreach or the tracker.

```
pip install python-docx
```

LibreOffice: install it from libreoffice.org, or `brew install --cask libreoffice` on a Mac.

### Try it with a made-up person first

Say *"set me up with the example profile"*. Setup loads a complete profile for Maya Okafor, a fictional product manager, and marks it as the example. The LinkedIn skills, hiring-manager outreach and the tracker work with it straight away. Resume tailoring and mock interviews also need a resume file, so point `RESUME_SOURCE` in `profile/settings.md` at a real `.docx` first. Say *"set me up"* when you're ready, and your details replace Maya's.

### Your files

Setup writes the files marked with a star. The rest appear when a skill needs them. Prefer to fill them in by hand? The blank templates are in [`plugins/setup/skills/setup/templates/`](plugins/setup/skills/setup/templates/) and Maya's finished profile is in [`plugins/setup/skills/setup/example/maya-okafor/`](plugins/setup/skills/setup/example/maya-okafor/).

```
Job Search/
└── profile/
    ├── targets.md *        what you're looking for
    ├── settings.md *       where your resume lives, where PDFs go, where the tracker lives
    ├── about-me.md *       your story bank
    ├── voice.md *          how you write
    ├── author.md           who you want reading your posts, asked before your first post
    ├── interview-rubric.md optional
    ├── humanizer-patterns.md     created by the humanizer as it learns
    ├── calibration-posts.md      created by the playbook as you post
    └── interviewer-styles/       styles you add
```

The skills also create `tracker/` (your pipeline), `Resumes/` (tailored PDFs) and `posts/` (your finished LinkedIn posts) next to `profile/`. If your working folder is a git repository, setup adds them all to its `.gitignore`.

Everything the skills learn about you is saved in `profile/`, never inside the plugins, so plugin updates never wipe it.

### Things to say

- *"Help me write a LinkedIn post about the reorg I led last year."*
- *"Here's a job posting, tailor my resume for it."*
- *"Here's a post from a hiring manager. Is it a fit, and what should I send them?"*
- *"I have a hiring manager interview at Acme on Thursday. Run a mock interview."*
- *"What follow-ups are due this week?"*

## Make it yours

- **Voice:** `profile/voice.md` is where your writing style lives. Paste real samples. The more specific the file ("I never open with a question"), the better the output.
- **Rules:** each skill says which parts are meant to be changed. Funnel stages, gate rules, humanizer patterns and interview rubrics are all plain markdown.
- **Interviewer styles:** describe the interviewer you're expecting and mock-interview offers to save it to `profile/interviewer-styles/`. Or copy one of the [shipped styles](plugins/job-search/skills/mock-interview/interviewer-styles/) there and edit it.
- **The humanizer learns.** After every review it saves new AI patterns it caught to `profile/humanizer-patterns.md` and checks them in every review after that.

### Changing the skills

To change a skill's method rather than your own settings, fork this repo, edit the skill, and install from your fork with `/plugin marketplace add <your-username>/post-to-hired`. Your `profile/` folder works the same with your fork.

## Privacy

Your profile holds your resume, your stories and your targets. It never belongs in a public repo.

- It stays in your working folder on your own computer. Claude reads it during a session like any other file you work with, but no skill commits, publishes or sends it anywhere else.
- If your working folder is a git repository, setup adds `profile/`, `tracker/`, `posts/`, `Resumes/` and resume files to its `.gitignore`.
- This repo's own `.gitignore` blocks `profile/`, `tracker/`, `posts/`, `*.docx`, `*.pdf` and any call-notes file. If you fork it, check `git status` before every push.
- The proof bank in `author.md` marks every fact as shareable or not. Anything internal to an employer stays not shareable until you decide otherwise.

## A note on LinkedIn

These skills help you write, research and track. They don't scrape LinkedIn or automate your account, both of which LinkedIn's user agreement prohibits. You do the searching and the posting.

## Tests

Every plugin has an eval suite in `plugins/<name>/evals/`, run with Claude Code's built-in `claude plugin eval`. The cases cover each skill end to end with the fictional Maya Okafor profile: the setup questions, the fit check, loading the example profile, writing a post through the full brief, humanize and gate path, tailoring a resume and stopping for approval, qualifying a hiring manager's post, refusing to scrape LinkedIn, adding to the tracker, and running and debriefing a mock interview. Each suite also has a case checking its skills stay quiet on unrelated requests.

If you change a skill, run the full gate before you push:

```
git config core.hooksPath .githooks   # once per clone: runs the gate on every git push
scripts/pre-push.sh                   # or run it by hand
```

It validates the plugins, checks that every file a skill points to ships with it, scans for personal data, then runs all the evals. Every eval runs on Sonnet at medium effort (set in `scripts/eval-config.sh`). A full eval run takes a while and uses your Claude credentials. `EVAL_MAX_COST` caps the cost (default $15).

## Credits

The humanizer started from Aditya Vempaty's The Humanizer. The Karpathy review adapts Forrest Chang's andrej-karpathy-skills. Details in [CREDITS.md](CREDITS.md).

## License

MIT, see [LICENSE](LICENSE).
