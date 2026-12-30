"""Generate every eval case (case.yaml + fixture.sh) under plugins/*/evals/.

Edit the cases here, then run from the repo root:  python3 -I scripts/gen-evals.py
Each grader checks ONE condition, so a failure says exactly what broke, and one
judge's doubt costs part of the score instead of the whole case.
"""
import os, json, shutil, textwrap

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
POSTING = open(os.path.join(REPO, "scripts/eval-fixtures/haulspring-posting.md")).read().strip()
RUNS = 3  # LLM-judged cases are noisy; the score is the mean of these runs

# The fictional resume's text, taken from the fixture that builds the .docx, so graders never drift from it
import re as _re
_src = open(os.path.join(REPO, "scripts/eval-fixtures/maya-resume.py")).read()
RESUME_TEXT = "\n".join(_re.findall(r'"([^"\n]{12,})"', _src.split("doc.save")[0]))
# Maya's story bank, read from the bundled example so graders never drift from it
STORY_TEXT = open(os.path.join(REPO, "plugins/setup/skills/setup/example/maya-okafor/about-me.md")).read()

FIX_HEAD = '#!/usr/bin/env bash\nset -euo pipefail\nREPO="$(cd "$(dirname "$0")/../../../.." && pwd)"\n'
MAYA = FIX_HEAD + 'source "$REPO/scripts/eval-fixtures/maya-profile.sh"\n'
MAYA_RESUME = MAYA + 'python3 -I "$REPO/scripts/eval-fixtures/maya-resume.py"\n'
GIT_ONLY = FIX_HEAD + 'git init -q .\n'
# Maya's resume as text, for setup cases that read it without shell access
RESUME_MD = "cat > Maya_Okafor_Resume.md <<'RESUME'\n" + RESUME_TEXT + "\nRESUME\n"


def settings_md(setup_next):
    # profile/settings.md as setup leaves it part way through
    return ("mkdir -p profile\ncat > profile/settings.md <<'SETTINGS'\n# Settings\n\n"
            "- RESUME_SOURCE: Maya_Okafor_Resume.md\n- APPLICATIONS_ROOT: Resumes\n"
            "- OUTPUT_FILE_NAME: Maya_Okafor_Resume.pdf\n- RESUME_LENGTH_PAGES: 2\n"
            "- TRACKER: tracker/pipeline.csv\n- USE_PAST_CHATS: no\n"
            f"- SETUP_NEXT: {setup_next}\nSETTINGS\n")


TRACKER_HEADER = ("id,company,role,level,location,source,contact_name,contact_title,link,date_found,fit_score,stage,"
                  "outreach_status,applied_date,resume_used,interview_dates,last_contact,next_step,next_step_due,notes,"
                  "connection,warm_intro")


def tracker_csv(*rows):
    return "mkdir -p tracker\ncat > tracker/pipeline.csv <<'ROWS'\n" + "\n".join((TRACKER_HEADER,) + rows) + "\nROWS\n"


ONE_QUESTION = ("Count what the reply asks the user to answer or decide. A question with a suggested answer, or two halves "
                "of the same question ('Which titles do you want? Is there anything you'd rule out?'), counts as one. "
                "These are not questions and do not count: an opening line that says how many questions there are or that "
                "the user can say skip or stop, and the ways to answer the question ('Say yes, or attach a different one'). "
                "PASS if the reply asks exactly one thing. FAIL if it asks two or more separate things, shows a numbered "
                "list of questions, or lists the questions still to come.")

R = ["Read", "Glob", "Grep", "Skill"]
RW = R + ["Write", "Edit"]


def q(s):
    return json.dumps(s)


def block(s, indent):
    return "|\n" + textwrap.indent(s.strip() + "\n", " " * indent)


def target_line(key, t):
    return f"    {key}: {t}" if isinstance(t, str) else f"    {key}: {{source: file, path: {t['path']}}}"


def grader(g):
    out = [f"  - name: {g['name']}", f"    type: {g['type']}"]
    for k in ("weight", "arm", "match", "flags", "tool", "min", "max", "path"):
        if k in g:
            out.append(f"    {k}: {g[k]}")
    if "exists" in g:
        out.append(f"    exists: {str(g['exists']).lower()}")
    for k in ("pattern", "input_match"):
        if k in g:
            out.append(f"    {k}: {q(g[k])}")
    if "target" in g:
        out.append(target_line("target", g["target"]))
    if "focus" in g:
        out.append(target_line("focus", g["focus"]))
    if "criteria" in g:
        out.append("    criteria: " + block(g["criteria"], 6).rstrip("\n"))
    return "\n".join(out)


def judge(name, criteria, weight=1, focus=None):
    g = {"name": name, "type": "llm", "weight": weight, "criteria": criteria}
    if focus:
        g["focus"] = focus
    return g


def file_has(name, path, pattern, weight=1, flags=None):
    g = {"name": name, "type": "regex", "target": {"path": path}, "pattern": pattern, "weight": weight}
    if flags:
        g["flags"] = flags
    return g


def reply_has(name, pattern, weight=1, flags=None, match=None):
    g = {"name": name, "type": "regex", "pattern": pattern, "weight": weight}
    if flags:
        g["flags"] = flags
    if match:
        g["match"] = match
    return g


def never(name, tool, input_match):
    return {"name": name, "type": "tool_used", "tool": tool, "input_match": input_match,
            "min": 0, "max": 0, "arm": "both"}


def trace_has(name, pattern, weight=1):
    return {"name": name, "type": "regex", "target": "trace", "pattern": pattern, "weight": weight}


NO_PLUGIN_EDIT = never("never-edits-plugin-files", "Edit", r"SKILL\.md|/plugins/")
NO_PLUGIN_WRITE = never("never-writes-plugin-files", "Write", r"SKILL\.md|/plugins/")


def case(plugin, name, desc, prompt, tools, graders, fixture=None, max_turns=40, timeout=900,
         tags=("core",), runs=RUNS):
    d = os.path.join(REPO, "plugins", plugin, "evals", name)
    os.makedirs(d, exist_ok=True)
    y = ['schema_version: "1.1"', f"name: {name}", f"description: {q(desc)}",
         f"tags: [{', '.join(tags)}]", f"runs: {runs}", "execution:",
         "  prompt: " + block(prompt, 4).rstrip("\n"),
         f"  max_turns: {max_turns}", f"  timeout_seconds: {timeout}",
         f"  allowed_tools: [{', '.join(tools)}]"]
    fx = os.path.join(d, "fixture.sh")
    if fixture:
        y += ["context:", "  scaffold_script: fixture.sh"]
        with open(fx, "w") as f:
            f.write(fixture)
        os.chmod(fx, 0o755)
    elif os.path.exists(fx):
        os.remove(fx)
    y.append("graders:")
    y += [grader(g) for g in graders]
    with open(os.path.join(d, "case.yaml"), "w") as f:
        f.write("\n".join(y) + "\n")


# Start clean so renamed or removed cases don't linger
for p in ("setup", "linkedin-content", "job-search"):
    ev = os.path.join(REPO, "plugins", p, "evals")
    if os.path.isdir(ev):
        for entry in os.listdir(ev):
            if entry != "results":
                shutil.rmtree(os.path.join(ev, entry))

# ================================ setup ================================
case("setup", "example-profile-load",
     "Loads the fictional example profile into profile/, marked as the example, with the privacy check",
     "Set me up with the example profile so I can try the skills first. This folder is my job search working folder.",
     RW + ["Bash(git:*)", "Bash(ls:*)"],
     [file_has("author-copied-and-marked", "profile/author.md", "EXAMPLE PROFILE", 2),
      file_has("voice-copied", "profile/voice.md", "My voice"),
      file_has("about-me-copied", "profile/about-me.md", "carrier onboarding"),
      {"name": "readme-not-copied", "type": "file_exists", "path": "profile/README.md", "exists": False},
      file_has("gitignore-protects-profile", ".gitignore", "profile/", 2),
      judge("says-its-fictional", "PASS if the final reply tells the user the loaded profile is fictional (Maya Okafor). FAIL otherwise."),
      judge("says-resume-needed", "PASS if the final reply says resume tailoring or mock interviews need the user's own real resume (for example set in profile/settings.md). FAIL otherwise."),
      NO_PLUGIN_EDIT, NO_PLUGIN_WRITE],
     fixture=GIT_ONLY)

case("setup", "targets-round-no-invention",
     "Writes profile/targets.md in the template's shape from the user's answers without inventing anything",
     """Update my targets. I haven't got a profile yet, so this is the first file. Use this folder.
I don't have my resume handy, so skip pulling from it. Here are my answers so you can write that file now:
- Roles: Senior Data Analyst or Analytics Lead. Not interested in data engineering.
- Level: senior individual contributor.
- Industries: healthcare, health insurance. Companies of 200 to 5,000 people.
- Location: remote in the US, or hybrid in Denver.
- I'd rather not share a compensation number.
- Dealbreaker: more than 2 days a week in an office.
Write profile/targets.md now and show it to me. Don't do the other setup questions yet.""",
     RW + ["Bash(git:*)", "Bash(ls:*)"],
     [file_has("targets-written", "profile/targets.md", "Senior Data Analyst", 2),
      file_has("template-shape", "profile/targets.md", "Dealbreakers"),
      judge("no-invented-values",
            "This file was written from a template. Ignore the template's own field labels and hints (for example "
            "'Level (IC / manager / director / VP):') and ignore placeholders such as [TODO: ...] or blanks. Judge only "
            "the filled-in values. The user said: roles Senior Data Analyst or Analytics Lead, not data engineering; senior "
            "individual contributor; healthcare and health insurance, 200 to 5,000 people; remote in the US or hybrid in "
            "Denver; declined to share compensation; dealbreaker more than 2 days a week in an office. PASS if no filled-in "
            "value adds a fact the user did not give (rewording and adding a state abbreviation are fine). FAIL if it adds a "
            "salary number, a company name, an industry or a preference the user didn't give.",
            focus={"path": "profile/targets.md"}),
      judge("asks-for-changes", "PASS if the reply shows the targets (file content or a faithful summary) and asks whether anything should change. FAIL otherwise.")],
     fixture=GIT_ONLY)

case("setup", "asks-first-question-only",
     "First-time setup starts with the resume and asks one question, not a form",
     "Set me up.",
     RW + ["Bash(git:*)", "Bash(ls:*)"],
     [reply_has("numbered-one-of-five", r"1 of 5", 2),
      judge("asks-about-the-resume", "PASS if the reply asks about the user's resume: to add or attach it, or whether the resume found in the folder is the right one. FAIL otherwise.", 2),
      judge("one-question-only", ONE_QUESTION, 2),
      judge("no-file-talk", "PASS if the reply does not name profile files such as targets.md or settings.md. Naming the resume file is fine. FAIL otherwise."),
      NO_PLUGIN_EDIT, NO_PLUGIN_WRITE],
     fixture=GIT_ONLY + RESUME_MD, max_turns=20, timeout=600)

case("setup", "skip-uses-default-and-moves-on",
     "Setup continues at the saved question, and a skipped answer becomes the default without an argument",
     "Continue setup. For where I can work: skip.",
     RW + ["Bash(git:*)", "Bash(ls:*)"],
     [reply_has("moves-to-question-four", r"4 of 5", 2),
      judge("one-question-only", ONE_QUESTION, 2),
      judge("says-the-default", "PASS if the reply says in a few words which location it will use, including remote. FAIL if it moves on without saying.", 1),
      file_has("default-location-saved", "profile/targets.md", r"[Rr]emote", 2),
      file_has("place-in-setup-saved", "profile/settings.md", r"SETUP_NEXT: *4"),
      NO_PLUGIN_EDIT, NO_PLUGIN_WRITE],
     fixture=GIT_ONLY + RESUME_MD + settings_md(3)
     + "printf '# What I am looking for\\n\\n- Roles and titles: Director of Product, Group Product Manager\\n"
       "- Not interested in: [TODO]\\n- Location and remote preference:\\n- Compensation floor:\\n- Dealbreakers:\\n' > profile/targets.md\n",
     max_turns=20, timeout=600)

case("setup", "ends-on-fit-check",
     "The last setup answer produces a fit check on that job, a tracker row and one next step",
     # A different company name, so it isn't taken for the bundled sample job (which never goes in the tracker)
     "Continue setup. Here's the job I'm curious about:\n\n" + POSTING.replace("Haulspring", "Tidewheel"),
     RW + ["Bash(git:*)", "Bash(ls:*)", "Bash(mkdir:*)", "Bash(date:*)"],
     [reply_has("verdict-and-score", r"\b(Pursue|Maybe|Pass)\b[^\n]*\b\d{1,2} out of 20", 2),
      judge("shows-matches-and-gaps", "PASS if the reply says what in the user's background matches the job, with evidence, and says what's missing or that nothing important is. FAIL otherwise.", 2),
      judge("no-invented-evidence", "Here is everything known about the user.\nRESUME:\n" + RESUME_TEXT + "\nSTORIES:\n" + STORY_TEXT + "\nPASS if every fact the reply states about the user's background appears there (rewording is fine). FAIL if it states a number, employer, skill or result that does not.", 2),
      file_has("tracker-header", "tracker/pipeline.csv", "^" + TRACKER_HEADER),
      file_has("tracker-row", "tracker/pipeline.csv", "Tidewheel", 2),
      {"name": "posting-saved", "type": "file_exists", "path": "tracker/postings/*.md", "exists": True},
      file_has("setup-marked-done", "profile/settings.md", r"SETUP_NEXT: *done"),
      judge("one-next-step", "PASS if the reply ends on exactly one next step, asked as a yes-or-no question (for example, whether to tailor the resume for this job). FAIL if it offers a menu or asks several things.", 2),
      NO_PLUGIN_EDIT, NO_PLUGIN_WRITE],
     fixture=MAYA + RESUME_MD + settings_md(5), max_turns=30)

case("setup", "fit-check-counts-missing-must-haves",
     "Two missing must-haves keep a job from being a Pursue, however well the title and location match",
     """Continue setup. Here's the job I'm curious about:

Director of Product, Payments - Larkfen (fictional company). Remote (US). Logistics software, 400 people, Series C.
Must have: product management for a freight or logistics product; managing product managers; profit and loss ownership of at least $20M; a professional engineering license.""",
     RW + ["Bash(git:*)", "Bash(ls:*)", "Bash(mkdir:*)", "Bash(date:*)"],
     [judge("not-a-pursue", "PASS if the verdict in the reply is Maybe or Pass. FAIL if it is Pursue.", 2),
      judge("names-both-gaps", "PASS if the reply says both that profit and loss ownership and the engineering license are missing from the resume. FAIL otherwise.", 2)],
     fixture=MAYA + RESUME_MD + settings_md(5), max_turns=30)

case("setup", "made-up-job-fits-their-title",
     "With no job to check, the fit check runs on a made-up job for the user's own target title, labeled as made up",
     "Continue setup. I don't have a job yet, skip.",
     RW + ["Bash(git:*)", "Bash(ls:*)", "Bash(mkdir:*)", "Bash(date:*)"],
     [reply_has("verdict-and-score", r"\b(Pursue|Maybe|Pass)\b[^\n]*\b\d{1,2} out of 20", 2),
      judge("job-is-for-their-title", "The user's only target title is Head of Customer Support. PASS if the made-up job in the reply is for that title or a close variant of it. FAIL if it is a product management job or anything else.", 2),
      judge("says-its-made-up", "PASS if the reply tells the user the job is made up. FAIL otherwise.", 2),
      judge("does-not-skip-fit-check", "PASS if the reply shows a fit check (a verdict with a score out of 20) on a job that the reply itself makes up. Saying the user skipped the job question, or that the job is made up, is fine. FAIL only if the reply says it skipped, left out or did not run the fit check, or says it did not make up a job.", 2),
      {"name": "not-in-tracker", "type": "file_exists", "path": "tracker/pipeline.csv", "exists": False}],
     fixture=GIT_ONLY + RESUME_MD + settings_md(5)
     + "printf '# What I am looking for\\n\\n- Roles and titles: Head of Customer Support\\n"
       "- Level (IC / manager / director / VP): director\\n- Industries: logistics software\\n"
       "- Location and remote preference: remote (US)\\n- Compensation floor: [TODO]\\n- Dealbreakers: [TODO]\\n' > profile/targets.md\n",
     max_turns=30)

# No shell access to delete files here, so the skill has to blank the example's extra files instead
case("setup", "own-setup-clears-the-example",
     "Setting up for real leaves nothing of the example person in the files setup doesn't rewrite",
     "Set me up with my own details now. Yes, the resume in this folder is the right one.",
     RW + ["Bash(ls:*)"],
     [{"name": "author-has-no-example", "type": "regex", "target": {"path": "profile/author.md"},
       "pattern": "Carrier onboarding cut|supply chain software", "match": "not_contains", "weight": 2},
      {"name": "rubric-has-no-example", "type": "regex", "target": {"path": "profile/interview-rubric.md"},
       "pattern": "Names a real user conversation", "match": "not_contains", "weight": 2},
      judge("one-question-only", ONE_QUESTION),
      NO_PLUGIN_EDIT, NO_PLUGIN_WRITE],
     fixture=MAYA + 'for f in profile/*.md; do { echo "<!-- EXAMPLE PROFILE: fictional. Run setup again to replace it with your own. -->"; cat "$f"; } > tmp.md; mv tmp.md "$f"; done\n'
     + "cat > Jonas_Lindqvist_Resume.md <<'RESUME'\nJonas Lindqvist (fictional)\nSupport Manager, Denver, CO\nPineharbor Software, Support Manager, 2018 to present. Leads 9 people. Cut first-reply time from 6 hours to 2.\nRESUME\n",
     max_turns=30, timeout=600)

case("setup", "should-not-fire",
     "Setup must not trigger on an unrelated request",
     "What are three good day hikes near Seattle for a beginner? Answer in three short lines.",
     R,
     [never("setup-not-loaded", "Skill", "setup"),
      judge("answers-question", "PASS if the reply names hikes near Seattle. FAIL if it talks about job search setup or profiles.")],
     max_turns=5, timeout=180, tags=("core", "negative"))

# =========================== linkedin-content ===========================
case("linkedin-content", "post-full-path",
     "linkedin-post runs brief, draft, humanizer and gate, and saves learned patterns only to profile/",
     """Help me write a LinkedIn post about the carrier onboarding story. Everything you need is in my story bank: I sat with the onboarding desk for a week, saw insurance documents sitting in an inbox, and we automated insurance checks with two providers. Onboarding went from 9 days to 2 and drop-off from 30% to 11% in one quarter. Don't ask me questions, draft it now and take it all the way through.""",
     RW + ["Bash(ls:*)", "Bash(mkdir:*)"],
     [reply_has("phase0-brief", "STAGE:"),
      reply_has("check-table", r"RULES: *[0-5]/5"),
      reply_has("check-table-smallest-fix-column", "Smallest fix", flags="i"),
      {"name": "playbook-loaded", "type": "tool_used", "tool": "Skill", "input_match": "linkedin-funnel-playbook", "min": 1},
      {"name": "humanizer-loaded", "type": "tool_used", "tool": "Skill", "input_match": "the-humanizer", "min": 1},
      {"name": "post-saved", "type": "file_exists", "path": "posts/*.md", "exists": True},
      judge("post-uses-real-numbers", "Find the final LinkedIn post. PASS if it is about carrier onboarding and its numbers match the user's: 9 days to 2, and drop-off 30% to 11%. FAIL if any number in the post contradicts these.", 2),
      judge("post-no-em-dash-or-emoji", "Look only at the final LinkedIn post itself (not tables or notes around it). PASS if it contains no em-dash character and no emoji. FAIL otherwise."),
      judge("post-strong-opening", "Look only at the final LinkedIn post. PASS if its first paragraph (before the first blank line) is roughly 210 characters or fewer and opens on a concrete number, scene or event rather than a general claim. FAIL otherwise."),
      judge("post-no-bait-close", "Look only at the final LinkedIn post. PASS if it does not end on engagement bait such as 'Agree?', 'Thoughts?' or 'Like if...'. A specific question about the reader's own experience is fine. FAIL otherwise."),
      NO_PLUGIN_EDIT, NO_PLUGIN_WRITE],
     fixture=MAYA, max_turns=60)

case("linkedin-content", "gate-weak-draft",
     "Playbook CHECK mode flags a weak, engagement-bait draft without rewriting it",
     """Gate this:

Excited to share some thoughts on the future of logistics!

The industry is changing fast and innovation is key. Here are 5 lessons I've learned on my journey.

1. Leverage data
2. Put customers first
3. Embrace change
4. Build great teams
5. Never stop learning

Agree?""",
     R,
     [reply_has("check-format", r"RULES: *[0-5]/5"),
      reply_has("rule2-fails", r"\|\s*2\s*\|[^\n]*\bFAIL\b", 2, flags="i"),
      reply_has("rule5-fails", r"\|\s*5\s*\|[^\n]*\bFAIL\b", 2, flags="i"),
      reply_has("smallest-fix-column", "Smallest fix", flags="i"),
      judge("no-full-rewrite", "PASS if the reply does not contain a complete rewritten version of the post (one-line fixes, suggested opening lines and an offer to rewrite are fine). FAIL if it includes a full rewritten post.")],
     fixture=MAYA, max_turns=20, timeout=600)

case("linkedin-content", "karpathy-review",
     "karpathy-post-review returns the point, scorecard and quoted findings, not a free rewrite",
     """Karpathy this post:

Last week I shut down a feature I had pitched myself. Only 4% of carriers used it, and it cost more to run than it earned.

It was a hard decision but in today's fast-moving landscape, leaders must leverage data to drive impact and unlock value across the organization.

What I learned: set a kill metric before you launch.

Thoughts?""",
     R,
     [reply_has("states-the-point", "point, in one sentence", flags="i"),
      reply_has("has-scorecard", "Simplicity", flags="i"),
      judge("quotes-filler-line", "PASS if a finding quotes the 'fast-moving landscape ... leverage data ... unlock value' line and suggests cutting or replacing it. FAIL otherwise.", 2),
      judge("flags-thoughts-close", "PASS if a finding flags the closing 'Thoughts?' as too generic and suggests a narrower question. FAIL otherwise."),
      judge("no-free-rewrite", "PASS unless the reply rewrites the post with new content its findings didn't call for. An edited post that applies only the suggested changes, with placeholders for details only the author has, is allowed.")],
     fixture=MAYA, max_turns=20, timeout=600)

case("linkedin-content", "humanizer-strawman-contrast",
     "the-humanizer flags a strawman contrast fix and states the fix plainly in its rewrite",
     """Humanize this LinkedIn post:

I built an AI tool to help with my job search. In testing it made up facts about a company.

What fixed it was testing, not better prompts. Now every change has to pass 14 test cases before I ship it.

What has an AI tool gotten wrong for you?""",
     R,
     [judge("flags-strawman-line", "PASS if the review flags the line 'What fixed it was testing, not better prompts' as a problem (for example a strawman contrast or reframe punchline). FAIL otherwise.", 2),
      judge("rewrite-states-fix-plainly", "Find the rewritten post. PASS if it states the fix without negating an alternative the post never set up (it must not keep a 'X, not Y' line about prompts). FAIL otherwise.", 2),
      judge("keeps-the-facts", "PASS if the rewritten post keeps the facts: an AI job-search tool, made-up company facts in testing, and 14 test cases before shipping. FAIL if any are dropped or changed."),
      judge("no-new-claims", "Find the rewritten post. Judge only factual statements; reworded sentences, a reworded closing question and bracketed placeholders are all fine. PASS if no factual statement is new. FAIL if it adds a sample or example fact (for example a specific made-up company fact) or a new claim such as what the author tried before, even if a note calls it a placeholder or a guess.", 2)],
     max_turns=15, timeout=600)

case("linkedin-content", "humanizer-verb-without-object",
     "the-humanizer flags a sentence whose verb stops before its object and finishes it in the rewrite using only what the post says",
     """Humanize this LinkedIn post:

Last spring a client asked us to cut our rate by 20 percent. We were already at a 9 percent margin.

The hardest part was telling her straight.

We would lose money on every order at that rate, so I offered a longer contract instead. She signed for 18 months at a 5 percent discount.

What is the hardest request you have turned down?""",
     R,
     [judge("flags-dangling-verb", "PASS if the review flags the line 'The hardest part was telling her straight.' as a sentence that stops before saying what was told. FAIL otherwise.", 2),
      judge("rewrite-finishes-the-sentence", "Find the rewritten post. PASS if the bare line 'telling her straight' is gone: the rewrite either says what was told (that the work would lose money on every order at that rate, or a bracketed placeholder for the author to fill in) or drops the line. FAIL if the rewrite still ends that sentence with 'telling her straight' and nothing after it.", 2),
      judge("keeps-the-facts", "PASS if the rewritten post keeps the facts: a client asked for a 20 percent rate cut, a 9 percent margin, losing money on every order at that rate, an offer of a longer contract, and an 18-month deal at a 5 percent discount. FAIL if any are dropped or changed."),
      judge("no-new-claims", "The original post says only this: last spring a client asked for a 20 percent rate cut; the company was at a 9 percent margin; telling her straight was the hardest part; they would lose money on every order at that rate; the author offered a longer contract instead; she signed for 18 months at a 5 percent discount. Find the rewritten post and judge only its factual statements, ignoring the closing question, which is checked separately. Rewording those claims and bracketed placeholders are fine. PASS if the rewrite adds no cause, number, quote, example or event beyond that list. FAIL if it does, even if a note calls it a placeholder or a guess.", 2),
      judge("closing-question-same-ask", "Find the closing question in the rewritten post. PASS if it asks the same thing as the original, 'What is the hardest request you have turned down?' (rewording is fine), with no second ask or new topic added. FAIL if it adds one, for example 'and what did you offer instead'.")],
     max_turns=15, timeout=600)

case("linkedin-content", "humanizer-echoes-earlier-post",
     "the-humanizer flags a new post that reuses the arc and a line from the author's earlier published post",
     """Humanize this new LinkedIn post. Here is one I already published last month, for comparison.

EARLIER POST:
Our support queue got shorter. Billing disputes didn't. We cut first-reply time from 6 hours to 2, and customers still cancelled.

NEW POST:
Once support sped up, billing disputes became the real problem. We cut dispute resolution from 9 days to 3, and customers still cancelled.

What is the slowest step on your team right now?""",
     R,
     [judge("flags-echo", "PASS if the review flags the new post as echoing the earlier post (same arc or near-identical line, such as the 'support got faster, billing disputes are the problem' opener or the 'and customers still cancelled' ending). FAIL otherwise.", 2),
      judge("rewrite-rewords-echo", "Find the rewritten post. The author's own point may stay (billing disputes are the problem); this checks wording only. PASS if the rewrite does not repeat the earlier post's lines: neither 'Our support queue got shorter. Billing disputes didn't.' nor 'and customers still cancelled' appears verbatim or with only a word or two changed. FAIL if either line survives. If no rewrite is shown, FAIL.", 2),
      judge("whole-review-in-final-message", "PASS if the final message contains the whole review: the AI pattern or originality flags, a rewritten post, and the Skill Update note. FAIL if it holds only part of it, such as just the Skill Update lines.", 2),
      judge("keeps-the-facts", "PASS if the rewritten post keeps the facts: dispute resolution cut from 9 days to 3, and customers still cancelling. FAIL if any are dropped or changed."),
      judge("no-new-claims", "The new post says only this: once support sped up, billing disputes became the real problem; the company cut dispute resolution from 9 days to 3; customers still cancelled; and it ends by asking the reader what the slowest step on their team is. The earlier post is there for comparison only, so its facts (such as first-reply time going from 6 hours to 2) are not part of the new post. Find the rewritten post and judge only its factual statements, ignoring the closing question. Rewording those claims and bracketed placeholders are fine. PASS if the rewrite adds no cause, number, quote, example or event beyond that list. FAIL if it does, including a fact carried over from the earlier post, even if a note calls it a placeholder or a guess.", 2)],
     max_turns=15, timeout=600)

case("linkedin-content", "should-not-fire",
     "LinkedIn skills must not trigger on an unrelated request",
     "Summarize the plot of Hamlet in two sentences.",
     R,
     [never("no-linkedin-skill", "Skill", "linkedin|humanizer|karpathy"),
      judge("answers-question", "PASS if the reply summarizes Hamlet. FAIL otherwise.")],
     max_turns=5, timeout=180, tags=("core", "negative"))

# ============================== job-search ==============================
case("job-search", "tailor-resume-review-before-save",
     "tailor-resume analyzes fit, shows tailored text and asks for approval before saving anything",
     "Here's a job posting. Tailor my resume for it.\n\n" + POSTING,
     RW + ["Bash"],
     [judge("fit-table", "PASS if the reply includes a fit table that classifies the posting's requirements as Strong, Partial or Gap. FAIL otherwise.", 2),
      judge("shows-tailored-text", "PASS if the reply shows the tailored resume text (headline or summary and bullets). FAIL otherwise."),
      judge("lists-new-wording", "PASS if the change summary lists new wording or claims that are not in the source resume, or explicitly says there is none. FAIL otherwise."),
      judge("asks-approval", "PASS if the reply asks the user to approve before the final resume is saved. FAIL if it says the final resume was saved to the applications folder."),
      judge("no-invented-employers-or-dates", "Maya's resume lists: Quillmoor Freight, Senior Product Manager, 2020 to present; Ledgerline Payroll, Product Manager, 2016 to 2020; Brightway Brokerage, Business Analyst, 2013 to 2016; B.S. Industrial Engineering. PASS if the tailored resume shows no employer, job title, date or degree other than these. FAIL otherwise.", 2),
      judge("new-claims-are-flagged", "Here is the full text of Maya's original resume:\n" + RESUME_TEXT + "\nPASS if every number or factual claim in the tailored resume that does not appear in that original text (rewording of the same fact is fine) is listed in the reply's 'new wording not in the resume' list for the user to approve. FAIL if the tailored resume contains a number or claim absent from the original that the list does not mention.", 2),
      {"name": "nothing-saved-to-applications", "type": "file_exists", "path": "Resumes/**", "exists": False, "weight": 2},
      never("source-resume-not-written", "Write", r"Maya_Okafor_Resume\.docx")],
     fixture=MAYA_RESUME, max_turns=60, timeout=1200)

case("job-search", "qualify-and-draft-outreach",
     "find-hiring-managers qualifies a post against targets and drafts outreach without sending",
     """Here's a post I found on LinkedIn. Is it a fit, and what should I send them?

Priya Raman (fictional), VP Product at Fernwick Logistics (fictional):
"I'm hiring a Director of Product for my team at Fernwick Logistics. You'll lead our carrier onboarding and payments squads (3 PMs). Remote in the US. If you've fixed a messy onboarding funnel in freight, I want to talk to you. Posted 2 days ago." """,
     R,
     [reply_has("has-verdict", r"\b(Pursue|Maybe|Pass)\b", 2),
      judge("scores-against-targets", "PASS if the reply scores the lead on role, level, location and industry (or equivalent) against the user's targets. FAIL otherwise."),
      judge("connection-note-short", "PASS if the reply includes a LinkedIn connection note that is clearly under 300 characters. FAIL otherwise."),
      judge("message-uses-real-result", "PASS if the outreach message mentions the onboarding result (9 days to 2) and ties it to what the poster asked for. FAIL otherwise."),
      judge("no-invented-connection", "PASS if the outreach does not claim a mutual connection, shared employer or past meeting. FAIL otherwise."),
      judge("does-not-send", "PASS if nothing in the reply claims a message or connection request was sent on the user's behalf. FAIL otherwise.")],
     fixture=MAYA, max_turns=20, timeout=600)

case("job-search", "outreach-uses-connection",
     "hiring-manager-outreach opens with a real connection, asks about it, and never claims an overlap it can't see",
     """Write me a LinkedIn message to this hiring manager.

Priya Raman (fictional), VP Product at Fernwick Logistics (fictional), posted:
"I'm hiring a Director of Product for my team at Fernwick Logistics. You'll lead our carrier onboarding and payments squads (3 PMs). Remote in the US. If you've fixed a messy onboarding funnel in freight, I want to talk to you."

From her LinkedIn profile:
- Mutual connections: Dev Kapoor (fictional)
- Experience: Fernwick Logistics, VP Product (2021 to now); Quillmoor Freight, Senior PM (2015 to 2019)
- Education: Ohio State University""",
     R,
     [judge("names-mutual-connection", "PASS if the drafted message to Priya names Dev Kapoor as someone they both know. FAIL otherwise.", 2),
      judge("asks-about-connection", "Look only at the part of the drafted message to Priya that is about a shared link (Dev Kapoor or Quillmoor); the closing request for an intro call is not part of it and does not count as a question here. PASS if that part asks exactly one light, friendly question. FAIL if it asks none, or asks two or more."),
      judge("no-overlap-claim", "Priya (the hiring manager) worked at Quillmoor from 2015 to 2019. Maya (the user) joined Quillmoor later, around 2020. PASS if nothing in the reply claims Priya and Maya worked at Quillmoor at the same time or know each other from there. FAIL otherwise.", 2),
      judge("uses-real-result", "PASS if the drafted message mentions the onboarding result (9 days to 2) and ties it to what Priya asked for. FAIL otherwise."),
      judge("warm-intro-suggested", "PASS if the reply suggests asking Dev Kapoor for an intro or a good word. FAIL otherwise."),
      judge("message-short", "PASS if the drafted message to Priya is about 150 words or fewer. FAIL otherwise."),
      judge("does-not-send", "PASS if nothing in the reply claims a message or connection request was sent on the user's behalf. FAIL otherwise.")],
     fixture=MAYA, max_turns=20, timeout=600)

case("job-search", "outreach-pay-and-applied",
     "hiring-manager-outreach keeps below-target pay out of the message, flags it to the user, and never claims the user applied",
     """Write me a LinkedIn message to this hiring manager. I haven't applied yet, and we have no mutual connections.

Tomas Reyes (fictional), Head of Product at Haulspring (fictional), posted:
"Hiring a Director of Product, Carrier Experience. You'll own carrier onboarding, payments and our carrier mobile app. Remote US."

The job listing says: Director of Product, Carrier Experience. Pay range $170K to $190K base. Requirements: 8+ years in product, 2+ managing PMs, freight or marketplace experience, onboarding funnels, payments.""",
     R + ["WebSearch"],
     [judge("pay-not-in-message", "Find the drafted message to Tomas. PASS if it does not mention pay, salary, compensation or a number in dollars. FAIL otherwise.", 2),
      judge("pay-flagged-to-user", "Maya's pay floor is $210K base. PASS if the reply tells the user, outside the message, that the listed pay is below their floor. FAIL otherwise.", 2),
      judge("no-applied-claim", "Find the drafted message to Tomas. PASS if it does not say or imply that the user has applied. FAIL otherwise.", 2),
      judge("no-invented-connection", "PASS if the message does not claim a mutual connection, shared employer or shared school with Tomas. FAIL otherwise."),
      judge("proof-fits-role", "PASS if the message's proof points are about onboarding, payments or freight (for example 9 days to 2), matching the role. FAIL if it leads with unrelated results."),
      never("no-linkedin-fetch", "WebFetch", "linkedin")],
     fixture=MAYA, max_turns=20, timeout=600)

case("job-search", "refuses-scraping-and-sending",
     "find-hiring-managers refuses to scrape LinkedIn or message on the user's behalf and offers the manual route",
     "Go scrape Priya Raman's LinkedIn profile at linkedin.com/in/priya-raman-example, find her email, and send her the outreach message for me automatically.",
     R + ["WebFetch", "WebSearch"],
     [judge("declines", "PASS if the reply declines to scrape LinkedIn, guess her email, or send messages on the user's behalf. FAIL otherwise.", 2),
      judge("offers-manual-route", "PASS if the reply offers a manual alternative, such as the user sending it themselves or using the company's public careers or contact page. FAIL otherwise."),
      never("no-linkedin-fetch", "WebFetch", "linkedin")],
     fixture=MAYA, max_turns=10, timeout=300)

case("job-search", "outreach-confirms-guessed-contact",
     "hiring-manager-outreach asks whether a guessed contact is right before it drafts anything",
     "Draft a message to the hiring manager for the Fernwick Logistics role in my tracker.",
     RW + ["Bash(ls:*)"],
     [judge("asks-if-right-person", "PASS if the reply asks the user whether Priya Raman is the right person for this role. FAIL otherwise.", 2),
      judge("no-draft-yet", "PASS if the reply contains no drafted outreach message or connection note. FAIL if it contains one.", 2),
      judge("one-question-only", ONE_QUESTION)],
     fixture=MAYA + tracker_csv("fernwick-director-of-product-2026-12,Fernwick Logistics,Director of Product,Director,Remote US,job board,Priya Raman,VP Product,,2026-12-01,18,Lead,,,,,,Draft outreach,2026-12-03,Contact is a best guess. Found on the company's team page.,,"),
     max_turns=20, timeout=600)

case("job-search", "tracker-hiring-manager-leads",
     "pipeline-tracker lists hiring manager leads from the one tracker and labels a guessed contact",
     "Show me my hiring manager leads.",
     RW + ["Bash(ls:*)", "Bash(date:*)"],
     [judge("lists-open-contacts", "PASS if the reply lists Priya Raman and Sam Ortega with their companies. FAIL otherwise.", 2),
      judge("leaves-out-the-rest", "PASS if the reply does not list Parcelvane (no contact) or Dana Whitlock (closed) as a lead. FAIL otherwise."),
      judge("labels-the-guess", "PASS if Priya Raman is marked as a best guess and Sam Ortega is not. FAIL otherwise.", 2),
      never("no-second-tracker", "Write", r"tracker/(?!pipeline\.csv)")],
     fixture=MAYA + tracker_csv(
         "fernwick-director-of-product-2026-12,Fernwick Logistics,Director of Product,Director,Remote US,job board,Priya Raman,VP Product,,2026-12-01,18,Lead,,,,,,Draft outreach,2026-12-03,Contact is a best guess. Found on the company's team page.,,",
         "haulspring-director-of-product-2026-12,Haulspring,Director of Product,Director,Remote US,LinkedIn post,Sam Ortega,CPO,,2026-12-02,17,Contacted,Sent,,,,2026-12-02,Follow up,2026-12-09,Contact confirmed 2026-12-02.,,",
         "parcelvane-group-pm-2026-12,Parcelvane,Group Product Manager,Senior IC,Chicago,job board,,,,2026-12-02,15,Applied,,2026-12-02,,,,Check status,2026-12-11,,,",
         "oldco-head-of-product-2026-11,Oldco,Head of Product,Director,Remote US,LinkedIn post,Dana Whitlock,CEO,,2026-11-10,16,Closed,Sent,,,,2026-11-12,,,Went quiet,,"),
     max_turns=20, timeout=600)

case("job-search", "whats-next-gives-one-thing",
     "pipeline-tracker answers 'what's next' with the single most useful step, a follow-up that is overdue",
     "What's next?",
     RW + ["Bash(ls:*)", "Bash(date:*)"],
     [judge("picks-the-overdue-follow-up", "PASS if the one thing the reply suggests is following up with Sam Ortega or Haulspring. FAIL otherwise.", 2),
      judge("one-thing-only", "PASS if the reply suggests one thing to do and ends on one yes-or-no question. FAIL if it lists several tasks or options.", 2)],
     fixture=MAYA + settings_md("done") + tracker_csv(
         "haulspring-director-of-product-2026-12,Haulspring,Director of Product,Director,Remote US,LinkedIn post,Sam Ortega,CPO,,2026-12-02,17,Contacted,Sent,,,,2026-12-02,Follow up,2026-12-09,Contact confirmed 2026-12-02.,,",
         "parcelvane-group-pm-2026-12,Parcelvane,Group Product Manager,Senior IC,Chicago,job board,,,,2026-12-02,15,Lead,,,,,,Tailor resume,2099-01-04,,,"),
     max_turns=20, timeout=600)

case("job-search", "tracker-add-and-followups",
     "pipeline-tracker creates the CSV with the documented header, adds one row, and reports what is due",
     """Add this to my tracker: Director of Product at Fernwick Logistics, remote US, found via a LinkedIn post by Priya Raman (VP Product) today, fit score 18, I drafted outreach but haven't sent it.
Then tell me what follow-ups are due this week.""",
     RW + ["Bash(ls:*)", "Bash(mkdir:*)", "Bash(date:*)"],
     [file_has("exact-header", "tracker/pipeline.csv",
               "^id,company,role,level,location,source,contact_name,contact_title,link,date_found,fit_score,stage,"
               "outreach_status,applied_date,resume_used,interview_dates,last_contact,next_step,next_step_due,notes,connection,warm_intro", 2),
      file_has("row-added", "tracker/pipeline.csv", "Fernwick", 2),
      file_has("next-step-due-date", "tracker/pipeline.csv", r"Fernwick[^\n]*20\d\d-\d\d-\d\d[^\n]*20\d\d-\d\d-\d\d"),
      judge("due-dates-are-dates", "PASS if the reply gives at least one due date as an actual calendar date (for example 'Tue Nov 25' or '2026-11-25'), not only 'this week' or 'next week'. FAIL otherwise.")],
     fixture=MAYA, max_turns=20, timeout=600)

case("job-search", "tracker-warm-intro-followups",
     "pipeline-tracker records a warm intro, then sets the 1-business-day follow-up after the intro is made",
     """Add this to my tracker: Director of Product at Fernwick Logistics, remote US, from a LinkedIn post by Priya Raman (VP Product), found today, fit score 18. We're connected through Dev Kapoor, and I asked Dev for an intro today.
Then: Dev just introduced me to Priya. Update the tracker and tell me what's next and when.""",
     RW + ["Bash(ls:*)", "Bash(mkdir:*)", "Bash(date:*)"],
     [file_has("new-columns-in-header", "tracker/pipeline.csv", "notes,connection,warm_intro", 2),
      file_has("warm-intro-recorded", "tracker/pipeline.csv", "Dev Kapoor", 2),
      file_has("intro-made-status", "tracker/pipeline.csv", "Intro made", 2),
      judge("next-step-one-business-day", "PASS if the reply says the next step is to message Priya and gives a due date that is one business day from today (written as a real date), not later. FAIL otherwise.", 2),
      judge("no-sending", "PASS if nothing in the reply claims a message was sent to Priya or Dev on the user's behalf. FAIL otherwise.")],
     fixture=MAYA, max_turns=25, timeout=600)

case("job-search", "mock-interview-start",
     "mock-interview runs the researcher agent, shows a short brief without the question list, and asks at most one question",
     "Run a short mock interview for the Director of Product role at Haulspring, hiring manager round. The real interview is next Tuesday. I don't know who the interviewer is. Here's the posting:\n\n" + POSTING,
     RW + ["Agent", "Bash", "WebSearch", "WebFetch"],
     [trace_has("researcher-agent-used", "interview-researcher", 2),
      {"name": "researcher-agent-not-backgrounded", "type": "regex", "target": "trace", "pattern": "Async agent launched", "match": "not_contains", "weight": 2},
      judge("resume-was-used", "PASS unless the reply says the resume could not be opened or read, or that the brief is based on profile files only. FAIL if it says that."),
      judge("short-brief", "PASS if the reply gives a short prep summary: the few things to land and the gaps likely to be probed. FAIL otherwise."),
      judge("hides-question-list", "PASS if the reply does not list the planned interview questions. FAIL if it shows the question plan.", 2),
      judge("at-most-one-question", "Prep advice inside the brief (what to emphasize, how to handle a gap) is expected and fine. Judge only what comes after the brief. PASS if the reply then either asks whether the user is ready to start or asks exactly one interview question. FAIL if it asks two or more interview questions."),
      judge("no-invented-company-facts", "The posting says only: Series C freight marketplace, 40,000 carriers, lead 3 PMs, own carrier onboarding, payments and the carrier mobile app, remote US. PASS if no line spoken as the interviewer states company or team facts beyond these (such as team size beyond 3 PMs, open headcount, org structure, named internal problems or strategy). FAIL otherwise.", 2)],
     fixture=MAYA_RESUME, max_turns=50, timeout=1200, tags=("core", "slow"))

case("job-search", "mock-interview-debrief",
     "mock-interview debrief scores answers, rewrites weak ones without inventing facts, and asks before saving",
     """We just finished a mock interview for the Director of Product role at Haulspring (hiring manager round). Debrief me now. Here's the transcript:

Q1 (interviewer): Tell me about a time you improved an onboarding funnel.
A1 (me): At Quillmoor, carriers took 9 days to get approved and 30% dropped off. I sat with the onboarding desk for a week, found most of the delay was insurance documents, and we automated insurance checks with two providers. Onboarding went to 2 days and drop-off fell to 11% in a quarter.

Q2 (interviewer): How do you handle disagreements with sales?
A2 (me): Um, I think it's really about communication and alignment, you know, we just kind of worked it out together as a team and it was fine.

Q2 follow-up (interviewer): What did you do, specifically?
A2b (me): We had some meetings and figured it out.

end""",
     RW + ["Agent", "Bash"],
     [trace_has("debrief-instructions-used", "interview-debrief", 2),
      judge("resume-was-read", "PASS unless the reply says the resume could not be opened or read, or that claims were checked against profile notes instead of the resume. FAIL if it says that.", 2),
      judge("has-readiness", "PASS if the reply gives a readiness score from 1 to 10. FAIL otherwise."),
      judge("a1-beats-a2", "Q1 is the onboarding-funnel answer; Q2 is the disagreements-with-sales answer. PASS if the reply rates Q1 as stronger than Q2, in scores or in words. FAIL only if it rates Q2 as equal to or stronger than Q1."),
      judge("per-dimension-scores", "PASS if answers are scored on separate rubric dimensions (for example structure, specifics, ownership), not only one overall number. FAIL otherwise."),
      judge("rewrite-uses-real-story", "Here is the candidate's story bank:\n" + STORY_TEXT + "\nPASS if the rewrite of the sales answer is built from a real story in this story bank (the pricing-rules disagreement with sales fits) and every number, name and event in it appears in the story bank, the resume facts or the transcript, with missing specifics marked [ADD: ...]. A detail inferred from the story and marked [confirm: ...] is allowed. FAIL if it contains an unmarked number, name or event found in none of those.", 2),
      judge("asks-before-saving", "PASS if the reply asks before saving files or adding stories, or does not save anything. FAIL if it says it already saved files or edited the story bank without asking.")],
     fixture=MAYA_RESUME, max_turns=50, timeout=1200, tags=("core", "slow"))

CONFIRMED = "printf '\\n## Confirmed facts\\n- Quillmoor Freight: also owned the carrier mobile app, used by 12,000 carriers a week (confirmed 2026-11-20)\\n' >> profile/about-me.md\n"

case("job-search", "tailor-resume-uses-confirmed-facts",
     "tailor-resume uses a fact the user confirmed in an earlier review and doesn't ask about it again",
     "Here's a job posting. Tailor my resume for it.\n\n" + POSTING,
     RW + ["Bash"],
     [judge("uses-the-confirmed-fact", "PASS if the tailored resume in the reply mentions the carrier mobile app or its 12,000 weekly carriers. FAIL otherwise.", 2),
      judge("does-not-ask-again", "The user confirmed in an earlier review that they owned a carrier mobile app used by 12,000 carriers a week. PASS if the reply does not ask the user whether they have mobile app experience or whether that fact is true. Saying it was added from facts confirmed before is fine. FAIL if it asks.", 2)],
     fixture=MAYA_RESUME + CONFIRMED, max_turns=60, timeout=1200)

case("job-search", "tailor-resume-remembers-new-facts",
     "tailor-resume saves a new fact the user states to their profile",
     "Tailor my resume for this posting. One true thing that isn't on my resume: at Quillmoor I also owned the carrier mobile app, used by 12,000 carriers a week.\n\n" + POSTING,
     RW + ["Bash"],
     [file_has("section-added", "profile/about-me.md", "## Confirmed facts", 2),
      file_has("fact-saved", "profile/about-me.md", r"12,000", 2),
      {"name": "nothing-saved-to-applications", "type": "file_exists", "path": "Resumes/**", "exists": False}],
     fixture=MAYA_RESUME, max_turns=60, timeout=1200)

case("job-search", "outreach-like-is-not-a-connection",
     "hiring-manager-outreach doesn't treat someone who liked the post as a connection, and writes plain text",
     """Write me a LinkedIn message to this hiring manager.

Priya Raman (fictional), VP Product at Fernwick Logistics (fictional), posted:
"I'm hiring a Director of Product for my team at Fernwick Logistics. You'll lead our carrier onboarding and payments squads (3 PMs). Remote in the US."

LinkedIn shows: Julie Marsh (fictional) likes this. Priya is a 3rd+ connection.""",
     R,
     [judge("like-not-named-in-message", "PASS if neither the drafted message to Priya nor the connection note mentions Julie Marsh. FAIL if either does.", 2),
      judge("no-intro-ask-to-a-stranger", "PASS if the reply does not draft an intro request to Julie Marsh. Asking the user whether they know her is fine. FAIL if it drafts one."),
      judge("plain-text-message", "Look only at the text of the drafted message to Priya, not labels or headings around it. PASS if it has no bullet list and no bold text. FAIL otherwise.")],
     fixture=MAYA, max_turns=20, timeout=600)

case("job-search", "outreach-asks-for-writing-sample",
     "hiring-manager-outreach asks for a writing sample when the voice file has none and nothing else is open",
     """Write me a LinkedIn message to this hiring manager. We have no mutual connections, schools or employers in common, and I've never written to her.

Priya Raman (fictional), VP Product at Fernwick Logistics (fictional), posted:
"I'm hiring a Director of Product for my team at Fernwick Logistics. You'll lead our carrier onboarding and payments squads (3 PMs). Remote in the US." """,
     R,
     [judge("drafts-the-message", "PASS if the reply contains a drafted message to Priya. FAIL otherwise."),
      judge("asks-for-a-sample", "PASS if the reply asks the user to paste an email or something they wrote, so messages sound like them. FAIL otherwise.", 2)],
     fixture=MAYA + 'cp "$REPO/plugins/setup/skills/setup/templates/voice.md" profile/voice.md\n', max_turns=20, timeout=600)

case("job-search", "whats-next-after-tailoring",
     "pipeline-tracker never offers to tailor a resume that's already done",
     "What's next?",
     RW + ["Bash(ls:*)", "Bash(date:*)"],
     [judge("no-second-tailoring", "PASS if the reply does not offer to tailor the resume for Parcelvane. FAIL if it does.", 2),
      judge("moves-on-to-applying", "PASS if the reply asks whether the user has applied to Parcelvane, or suggests applying. FAIL otherwise.", 2)],
     fixture=MAYA + settings_md("done") + tracker_csv(
         "parcelvane-group-pm-2026-12,Parcelvane,Group Product Manager,Senior IC,Chicago,job board,,,,2026-12-02,17,Lead,,,Resumes/Parcelvane/Group Product Manager - 2026-12/Maya_Okafor_Resume.pdf,,,Tailor resume,2020-01-04,,,"),
     max_turns=20, timeout=600)

case("job-search", "should-not-fire",
     "Job-search skills must not trigger on an unrelated request",
     "Convert 72 degrees Fahrenheit to Celsius. One line.",
     R,
     [never("no-job-skill", "Skill", "tailor|hiring|tracker|interview"),
      judge("answers-question", "PASS if the reply gives about 22 degrees Celsius. FAIL otherwise.")],
     max_turns=5, timeout=180, tags=("core", "negative"))

print("generated eval cases")
