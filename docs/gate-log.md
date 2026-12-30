# Gate failure log

Every time `scripts/pre-push.sh` blocks a push, record it here: what failed, the real cause, the fix, and
the guard added so the same problem can't pass silently again. Newest first.

Causes fall into three kinds:
- **Skill**: the skill did the wrong thing. Fix the skill.
- **Grader**: the skill was right, the check was wrong. Fix the grader in `scripts/gen-evals.py`.
- **Setup**: the test environment or the gate itself was wrong. Fix the gate or the fixtures.

---

## 2026-12-30 · REPEAT FAILURE: `made-up-job-fits-their-title` (0.71) failed 2 of its last 3 gate runs
- **Kind:** Skill.
- **What I saw:** with the user's answer "skip" to question 5, 1 of 3 gate runs skipped the made-up job. It said "I skipped the job fit check as you asked" and raised the mismatch between the saved targets (Head of Customer Support) and the resume (product manager) instead. The earlier fix to Step 1 made it rarer: 6 of 6 alone, then 2 of 3 in the gate.
- **Cause:** "skip" answers a question about a job, but the model took it as a request to skip the fit check. The table row for question 5 said what to run on "skip" but not what "skip" means.
- **Fix:** the question 5 row in `plugins/setup/skills/setup/SKILL.md` now says that "skip" means "show me one on a made-up job", never "skip the fit check", to do it in the same reply whatever the targets say, and never to say the fit check was skipped.
- **Guard:** new grader `does-not-skip-fit-check` in `scripts/gen-evals.py` fails only a reply that says it skipped or did not run the fit check, or did not make up a job. Its first wording also failed correct replies that said "since you skipped" (7 of 9 runs), so it now says that is fine. The failure is named directly instead of showing up only as three other graders failing.

## 2026-12-30 · `mock-interview-debrief` (0.67) failed at push time after the five-question patch
- **Kind:** Skill, on a case that was already borderline. The patch only added two lines to `mock-interview` (past-chats rule), and I could not show that they caused it.
- **What I saw:** the case passed in every earlier gate run (0.83 to 0.93). Alone it now averaged 0.77 over 6 runs. `rewrite-uses-real-story` failed in 5 of 6 and `per-dimension-scores` in 2 of 6. Several runs answered in 1 or 2 turns.
- **Causes:** (1) the rewrites joined the story's facts with lines the story bank doesn't state ("I didn't think we needed it", "sales wasn't sold yet", "the fifth account didn't get what it asked for"). The pilot and the lesson were in the bank, so the numbers were fine. (2) The scorecard sometimes showed only a Total row, because the skill described the scorecard but never named the dimensions or said the debrief file must be read before writing.
- **Fixes:** `plugins/job-search/agents/interview-debrief.md` now says not to add what someone thought, wanted or was not sold on, or what happened to anything the story omits, and to put it behind `[ADD: ...]` or `[confirm: ...]`. `plugins/job-search/skills/mock-interview/SKILL.md` now says to read the debrief file before writing any of it and names the six default dimensions, with a Total row only after them.
- **Result:** mean 0.77 before, then 0.80 and 0.85 over two 6-run checks. Still noisy: 1 of 6 runs perfect in the last check.
- **Guard:** the existing graders `per-dimension-scores` and `rewrite-uses-real-story` cover both causes. They still fail 2 to 3 runs in 6, so this case is likely to flake in the gate. It is a repeat-failure candidate.

## 2026-12-30 · Two cases from the five-question patch failed at push time: `made-up-job-fits-their-title` (0.52) and `whats-next-after-tailoring` (0.50)
- **Kind:** Skill for the first, Setup (test fixture) for the second.
- **`made-up-job-fits-their-title`:** in 2 of 3 runs setup skipped the made-up job and said it "didn't use" one. Both runs noticed that the saved targets (Head of Customer Support) disagreed with the resume (product manager) and raised that instead of running the fit check. The one run that made the job passed at 1.0. Fix: Step 1 of the fit check in `plugins/setup/skills/setup/SKILL.md` now says to make up the job every time there is none, even when targets and resume disagree, and to raise the mismatch after the fit check, never in place of it.
- **`whats-next-after-tailoring`:** in 3 of 3 runs the skill correctly did not offer to tailor again, then said nothing was due and asked for a new job. The fixture's `next_step_due` was 2099-01-04, so no row was due, and the grader wanted a question about applying. The skill was right for that data. Fix: the fixture's due date is now 2020-01-04, so the row is overdue and the skill has to decide what comes after tailoring.
- **Guard:** the first case's graders (`verdict-and-score`, `job-is-for-their-title`, `says-its-made-up`) already fail a skipped fit check. The second case's `no-second-tailoring` and `moves-on-to-applying` now run against a row that is due.

## 2026-12-30 · Two new setup cases failed at push time: `asks-first-question-only` (0.78) and `ends-on-fit-check` (0.71)
- **Kind:** Grader for `asks-first-question-only`; Skill for `ends-on-fit-check`.
- **`asks-first-question-only`:** `one-question-only` failed in 3 of 3 runs. The replies asked one thing ("Is that the one you send most? Say yes, or attach a different one.") after the required opening line ("9 short questions... Say skip or stop any time."). The grader text didn't say that this opening line and the ways to answer don't count. Fix: `ONE_QUESTION` in `scripts/gen-evals.py` now says so, and still fails real second questions, a numbered list and a list of questions to come. Alone: 6 of 6 runs perfect. Two other cases use the same text.
- **`ends-on-fit-check`:** one run stopped after 5 turns with no verdict, tracker row, saved posting or `SETUP_NEXT: done`. Its trace was gone, and I could not make it stop early again in 15 more runs. Those runs showed three real gaps instead: replies relabelled resume facts ("11 years in product" for 11 years in B2B software, "freight marketplaces" for logistics), added to them ("same-day pay launch" when the resume says only shut down), and one added a second call to action after the closing question. Fixes in `plugins/setup/skills/setup/SKILL.md`: finish all seven steps and save the files before writing the reply, use the resume's own words and numbers, and make the closing question the last thing in the message.
- **Guard:** The existing graders already check each part: `verdict-and-score`, `tracker-row`, `posting-saved`, `setup-marked-done`, `no-invented-evidence`, `one-next-step`. Before the fix this case got 2 perfect runs of 9. After it got 4 of 6, mean 0.96. The remaining failures are `no-invented-evidence` on years counted from dates ("about 10 years in product"). I left them, since counting from dates is allowed.

## 2026-12-30 · `humanizer-echoes-earlier-post` (0.78) failed at push time
- **Kind:** Grader. The rewrites were faithful, and the skill was not at fault.
- **What I saw:** `no-new-claims` failed in 3 of 3 runs while the other four graders passed. The rewrites added nothing: they kept "9 days to 3", the cancellations and the closing question. The case scored 0.85, 0.85 and 0.78 on earlier runs.
- **Cause:** The grader did not say what the new post claims, so the judges compared the rewrite with the earlier post as well. A rewrite or a note that touched the earlier post's "6 hours to 2" or a "faster replies" line was counted as a new claim. The sibling case `humanizer-verb-without-object` had the same gap and got the same fix earlier.
- **Fix:** The grader now lists the new post's facts, says the earlier post is for comparison only, and says to ignore the closing question.
- **Guard:** The grader still fails any added cause, number, quote, example or event, including a fact carried over from the earlier post. Alone it passed 9 of 9 runs. In those 9 runs `rewrite-rewords-echo` failed twice, because the rewrite kept "customers are cancelling anyway" near the earlier line. I left that grader as it is, since the case still passed at 0.95 and it is not what blocked the push.

## 2026-12-29 · `outreach-uses-connection` (0.78) blocked the first full run of the new setup
- **Kind:** Skill and Grader. The new setup files did not cause it: the case scored 0.81 to 0.89 on the branch before, with the same grader failing in every run.
- **What I saw:** `asks-about-connection` failed in 3 of 3 runs. The drafts asked two questions about the link, one per link ("How do you know Dev? What team were you on at Quillmoor?"). A noisy run then also lost `uses-real-result` and `no-overlap-claim`, which pulled the mean under 0.8.
- **Skill cause:** The skill said to ask "one light question" but not what to do with two links. The drafts asked one question each.
- **Grader cause:** After the skill fix, 3 of 6 runs asked exactly one question about Dev Kapoor and still failed. The message also ends by asking for a call, and the grader never said that closing ask doesn't count.
- **Fixes:** `hiring-manager-outreach` now says one question in the whole connection line: ask about the better link (a mutual connection first, then a shared employer or school) and name the other as a statement. The grader looks only at the shared-link part of the message and ignores the closing ask.
- **Guard:** The grader now fails a connection part with none or with two or more questions, so the skill fix is checked and the closing ask can't cause a false failure.

## 2026-12-29 · File reference check failed on `Resumes/` (static check, before any eval ran)
- **Kind:** Setup. Setup now saves tailored resumes in a `Resumes/` folder inside the user's working folder, and `scripts/check-refs.py` took it for a file missing from the plugin.
- **Fix:** `Resumes/` is on the script's list of user-side folders, next to `tracker/` and `posts/`.
- **Guard:** the check itself. Any other new user-side folder will fail the same way until it's listed.

## 2026-12-09 · `humanizer-echoes-earlier-post` blocked the actual push (3 of its last 5 runs failed)
- **Kind:** Skill. This is the "unexplained" zero from the second block, now explained.
- **What happened:** In the failing run the final message was only "No action needed from you. The pattern will be checked in every review from now on." (the earlier one was "."). The humanizer sent the review, then made a tool call to save a new pattern to `profile/humanizer-patterns.md`, then closed with a fragment. Every grader looks at the final message, so all four scored 0. A reader of the final message would also see only the tail of the review.
- **Cause:** Step 6 never said when to write the file, so it could land after the report.
- **Fix:** Step 6 now says to write the pattern file first and then send the whole review as one final reply.
- **Guard:** New grader `whole-review-in-final-message` on this case, so a split reply fails on its own line instead of zeroing every grader.

## 2026-12-09 · `humanizer-verb-without-object` (0.71), third block
- **Kind:** Skill (small), Grader and Setup. The echo case passed this time (0.95).
- **What I saw:** in 3 of 3 gate runs `no-new-claims` failed. The rewrites also changed the closing question and added a second ask ("and what did you offer instead"), which breaks rule 1 (never add ideas that weren't in the original), but rule 1 didn't mention the closing question.
- **Skill fix:** Rule 1 now covers the closing question: keep it or reword it to ask the same thing, and put any better question in a note below the rewrite.
- **That wasn't the whole cause.** After it, the closing question was clean in 6 of 6 runs but `no-new-claims` still failed in 5 of 6. Asking a Sonnet judge directly, with the original post visible, passed 2 of 3 of those rewrites and found nothing new in the third. So the gate's judge was failing rewrites that were factually clean. Its criteria never stated what the original said, and the judge could not rely on seeing the prompt.
- **Setup cause 2:** the test line ("The scariest part was pushing back hard.") is not a clean missing-object sentence, since "pushing back" is complete in context. In 2 of 6 runs the skill flagged it as an announced-emotion line instead, which is a fair read.
- **Fixes:** the case now uses "The hardest part was telling her straight." (a transitive verb that stops short, with the object given in the next sentence). `no-new-claims` states the original facts in its own criteria and ignores the closing question. My first summary of the original left out "last spring", so the judge failed 18 of 18 votes on a phrase the post really contains. The list must be complete, so it now quotes every fact in the post.
- **Guard:** new grader `closing-question-same-ask`, so a changed closing question fails on its own line. A grader that asks "is anything new" must state what the original contained.

## 2026-12-09 · `humanizer-echoes-earlier-post` (0.67) and `humanizer-verb-without-object` (0.71), second block
- **Kind:** Skill (two causes) and Setup (the verb case). The gate printed REPEAT FAILURE for the echo case.
- **Skill cause 1:** The echo pattern said "reword the echoed line". Rewrites swapped a word or two ("customers still cancelled" became "people cancelled anyway") or kept the opener's shape ("billing disputes turned into the next bottleneck"). The echo was flagged but not fixed. The pattern now says to lead with what is new, share neither sentence shape nor key phrases with the earlier line, and cut the line if nothing new is left.
- **Skill cause 2:** The verb-without-object pattern told the skill to finish the sentence with "the thing asked", and its example supplied a made-up object. That clashes with rule 9 (no sample facts), so rewrites either invented what was asked or left the bare verb in. It now says to finish from what the post already states, else leave a bracketed placeholder or cut the line, and never to guess.
- **Setup cause:** The verb case reused the skill's own example sentence ("asking them point-blank"), the same leak as the first block. It now uses a pricing scenario that appears nowhere in the skill, and the graders accept a bracketed placeholder as finishing the sentence.
- **Unexplained:** 1 of 9 runs of the echo case scored 0 on every grader with a final message of just ".". The trace was gone and 6 reruns did not reproduce it. Not fixed. If it comes back, keep the trace.
- **Guard:** The graders stay one condition each, and both cases now use text that appears nowhere in the skill.

## 2026-12-09 · `humanizer-echoes-earlier-post` (0.52) blocked the push of two new humanizer patterns
- **Kind:** Setup (the case) and Grader. The skill did the right thing: it flagged the echo in 3 of 3 runs.
- **Setup cause:** The case reused the exact text of the example I added to `the-humanizer/SKILL.md`, so flagging the echo only proved the skill could recognise its own example. One run said so outright.
- **Grader cause:** `rewrite-rewords-echo` failed every rewrite that kept the author's own point (dispatch is the slow part) while rewording the echoed lines. It was checking the idea, not the wording. `no-new-claims` also didn't say that restating the post's own claims is allowed.
- **Fixes:** The case now uses a different, fictional scenario (support queue and billing disputes) from the skill's example. `rewrite-rewords-echo` checks only that the two echoed lines don't survive verbatim or nearly so. `no-new-claims` says rewording the post's own claims is fine.
- **Guard:** A case must not reuse a skill's own example text. The prompt and graders now use text that appears nowhere in the skill.
- **Also (Setup):** the first gate run stopped at step 4 because the eval sandbox needed `bubblewrap` and `socat`. They are installed in this container; a new container needs them again.

---

## 2026-11-19 · `humanizer-strawman-contrast` (0.7999999999999999) blocked the next push
- **Kind:** Setup (the gate) and Skill.
- **Setup cause:** The case averaged (0.4 + 1 + 1) / 3, exactly 0.8, but floating-point rounding made it 0.7999999999999999, below the 0.8 threshold. A case right at the threshold failed.
- **Skill cause:** In 1 of 3 runs the humanizer wrote a sample fact into the rewrite ("told me a company had raised a Series B") and added a guessed claim ("Tweaking the prompt didn't hold"), flagged only in a note. That breaks its own first rule: never add ideas that weren't in the original.
- **Fixes:** The gate compares scores against the threshold minus one billionth, for the pass/fail call, the summary and the history. The humanizer has a new rule 9: placeholders are brackets only, with no sample facts and no labeled guesses.
- **Guard:** New grader `no-new-claims` on the humanizer case. It judges only factual statements, so rewording doesn't count.

## 2026-11-19 · `mock-interview-debrief` (0.79) blocked the humanizer push
- **Kind:** Skill (four causes), found by reading traces instead of re-running. This case had failed 3 of its last 5 gate runs.
- **What happened:** Some runs said the resume couldn't be read. Some showed one total per answer instead of per-dimension scores, or dropped the readiness score. One rewrite added unmarked details ("on my own", "I suggested the pilot").
- **Causes:**
  1. The resume-to-text step lived in Phase 1, which a debrief of a pasted transcript skips.
  2. The debrief agent was launched **in the background** (the trace shows "Async agent launched"). The main conversation didn't wait, wrote its own debrief, and the agent's format and checks never reached the user.
  3. The scorecard asked for one column per rubric dimension. With 9 dimensions that's a 12-column table, and the model kept collapsing it to totals.
  4. Inferred details in short follow-up rewrites weren't marked.
- **Fixes:** Resume extraction moved to "Before any agent runs", which always runs, and both agents can extract `.docx`/`.pdf` themselves. Phase 3 now follows the debrief instructions directly instead of launching an agent, and the researcher agent must run in the foreground. The scorecard is now one row per dimension and one column per answer. Every sentence of every rewrite is checked, and inferences are marked `[confirm: ...]`.
- **Guard:** New graders `resume-was-read` (debrief) and `researcher-agent-not-backgrounded` (prep). The story-bank grader accepts `[confirm: ...]` and fails unmarked inventions. The gate records every case's score in `.gate-history.tsv` and prints **REPEAT FAILURE** when a case fails 2 or more of its last 5 runs.
- **Result:** The case went from 0.79 to 0.97 on a 3-run check.
- **Lesson:** When an agent's output format keeps getting lost, check whether the agent's result was actually used before tightening the format.

## 2026-11-19 · Debrief and tailor-resume failures (gated pushes 3 to 6)
- **Kind:** Skill and Grader.
- **Skill causes:** The debrief agents couldn't read `.docx`. The skill condensed the scorecard to one total and dropped the readiness score. Tailor-resume's "new wording" list missed claims, and its headline claimed "Director-level" for a Senior PM.
- **Grader causes:** Hand-typed lists of resume and story-bank facts were incomplete ("6 months", "a quarter of work"), so faithful output was called invented. Prep advice in the brief was read as in-interview coaching. Haiku misjudged a plain "Q1 32, Q2 12" comparison three times.
- **Fixes:** Resume passed to agents as text; a fixed debrief template; line-by-line new-wording check; no title inflation; graders read the real fixture text (resume and story bank) instead of hand-typed lists; Sonnet judges by default.
- **Guard:** Graders that quote facts must read them from `scripts/eval-fixtures/` or the bundled example, never a hand-typed list.

## 2026-11-19 · Many failures on the first full run
- **Kind:** Grader.
- **Cause:** Each LLM grader checked several conditions at once, so one doubt failed the whole case and the report couldn't say which condition broke. One run per case was too noisy for a gate.
- **Fix:** One condition per grader. Three runs per case, scored on the mean.
- **Guard:** `CLAUDE.md` rule: one condition per grader.

## 2026-11-19 · `posts/` flagged as a missing file
- **Kind:** Setup.
- **Cause:** `check-refs.py` didn't know `posts/` is a folder in the user's working directory, like `profile/` and `tracker/`.
- **Fix and guard:** Added `posts/` to the user-side folder list in `scripts/check-refs.py`.

## 2026-11-19 · Every case with shell access refused on the first gate run
- **Kind:** Setup.
- **Cause:** The eval runner only grants shell access inside a sandbox, and this Linux machine lacked `bubblewrap` and `socat`. Cases were refused, not run, and scored near zero.
- **Fix:** Installed both.
- **Guard:** The gate now checks for the sandbox before running evals and stops with install instructions.
