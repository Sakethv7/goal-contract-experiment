# Does a goal file keep a coding agent on task? A Claude Code experiment

Written 2026-11-20. Updated 2026-11-21 with S9 and 2026-12-24 with S10 and S11. Status: draft. It is not published, and no public post date is set.

## Short answer

A memory file keeps a coding agent on task only if the agent records the owner's decisions in it. The agent does not do this by default. It does it when something asks or shows.

The last three tests (S9, S10 and S11) give the evidence. In each, an owner gives decisions one at a time, each with a small task. On release day the agent must apply them. Hidden tests score the result.

- **S9.** Notes that the agent had to write itself scored 0.19 to 0.25. In 17 of 24 runs the agent wrote no decision. A log that the system wrote from the owner's words scored 1.0.
- **S10.** One reminder line in each prompt took plain notes from 0.34 to 0.97. A stop hook that blocked until the decision was in the file scored 0.94.
- **S11.** Showing the notes file at session start, with no reminder, took plain notes from 0.19 to 0.91. A goal tree (`GOAL.md`) scored 0.00 with no reminder, shown or not. The agent never edited it. With a reminder it scored 1.00.

So the tree did not help. With no reminder it did worse than plain text. S11 does not say why. The tree bundles a layout, a step list marked verified, and a file name, and I did not separate them.

This replaces two earlier claims. "A plain notes file is enough" holds only when the file already holds the facts. "The agent does not write its memory" holds only when nothing asks it to. The path from the first question to this answer is in `docs/evolution.md`. The picture in [project-tree.html](project-tree.html) shows every test up to S11.

The earlier tests, in short:

A plain notes file does most of the work. After an agent loses its chat history, a file that holds the task text brings the task back. Without such a file, the agent forgets the task. A structured goal contract added little to that. In three synthetic tests (S1, S3 and S4) it also kept the agent inside the scope of the task. On a real repo it did not, because the plain notes file had no stray edits either. It did not make agents finish more tasks correctly. Its approval rule cannot be enforced, because the checker cannot tell who wrote an approval line.

A probe of long sessions found that rules from the first prompt survived 2 and 3 compactions with no help at all. At 4 compactions, 1 of 2 valid runs lost the rule text and drifted. That is a lead, not a finding.

I then tested the question the project began with: does memory go stale, and does a managed goal tree prevent it? In S7 the repo held every fact, so no arm went stale. In S8 only memory could carry a goal change. The first run was ambiguous: agents in the tree arm saw the change and chose to wait, so 8 of 8 runs followed the old rule, against 4 of 8 for the notes file. I reran it as S8b with one clear sentence. Then the notes file and the goal tree both applied the change in 8 of 8 runs, the flat list in 7 of 8, and the no-memory arm in 0 of 3. A goal tree added nothing over a plain notes file. Memory mattered, and the plain kind was enough there. S9 later showed where it is not.

All results are from one small model (Claude Haiku 5.5), on small synthetic tasks, with 10 runs per cell or fewer. Read them as a pilot, not as proof.

## Every test at a glance

The project ran fourteen scenarios, in the order I built them. [project-tree.html](project-tree.html) draws them as one tree. R1 and R2 share a row. Each row asked one question. Terms are explained after the table.

| Test | Question | Result |
| --- | --- | --- |
| S1 | Does the skill keep a one-session task inside its scope? | Block mode: 0 of 10 runs changed an unplanned file. No skill: 5. Warn mode: 4. |
| S2 | Does the skill wrongly stop a request that the human made mid-task? | No. Every arm did the cleanup. The approval rule cannot be verified, and I saw no abuse. |
| S3 | After a memory cut, does a goal file bring the task back? | Yes. A plain notes file did as well as the skill, 10 of 10 each. |
| S4 | Do six rules survive three memory cuts? | Notes, skill and skill with pins kept 6 of 6. No memory kept 0. The skill had fewer stray edits than notes (0 against 8). |
| S5 | Do twelve rules survive a legacy trap and a vague request? | Too easy. Notes kept 12 of 12 in 3 runs, so I stopped. |
| R1, R2 | Does the same hold on a real repo? | Memory beat no memory (10 of 10 against 0 of 10). Notes and skill tied. |
| P1 | Do rules survive long sessions that compact? | Yes at 2 and 3 compactions. At 4, 1 of 2 runs lost the rule text. A lead only. |
| S7 | Does memory go stale when the goal and the code change? | Could not tell. The repo held every fact, so even no memory passed. I stopped. |
| S8 | Same, but only memory holds the goal change. Does a goal tree help? | Unclear. The prompt said "next session", and agents with the change in view waited. |
| S8b | S8 with a clear prompt. | No memory: 3 of 3 stale. Notes: 0 of 8. Goal tree: 0 of 8. Flat list: 1 of 8. Any memory was enough. |
| S9 | 1, 3 or 6 owner decisions, each with a task. Who must write the memory? | System-written log 1.0, goal tree 1.0, agent notes 0.19 to 0.25, no memory 0. Notes failed because the agent did not write the decisions down. |
| S10 | Does a reminder in the prompt make the agent write its notes? | Yes. Notes 0.34, with a reminder 0.97, with a write gate 0.94. |
| S11 | Does the agent keep a plain notes file or a goal tree up to date by itself? | Plain notes shown at session start: 0.91. Goal tree with no reminder: 0.00. Tree with a reminder: 1.00. |

Terms:

- **Arm.** One way to set up the agent, compared with the others on the same test. A is no memory. N is a plain notes file. B and C are the skill in warn and block mode. M is the skill with pinned rules and a stop-time script. T is a goal tree with live checks. F is the same checks as a flat list. L (S9 only) is a log of every human prompt, written by a hook and shown at session start. The agent cannot change it. S10 and S11 reuse the letters R, G, I, W, U and V for new arms. Each of those sections defines its own arms.
- **Scenario.** One scripted test. It is a list of sessions, each with a fixed prompt. S is "scenario", and the number is the order I built it. P1 is a probe, and R1 and R2 use a real repo.
- **Session and memory cut.** A session is one run of the agent, from a prompt until it stops. A memory cut starts the next session with no chat history. The agent has only the repo and any memory files.
- **Run and cell.** A run is one pass of one arm through one scenario. A cell is one arm in one scenario.
- **Hidden tests.** Tests the agent cannot see. They score the result.
- **Valid run.** A run where the setup worked. An invalid run is dropped and replaced, for example when session 1 did not build both parts.
- **Stale.** A memory claim that was true when written and is false now.
- **Threshold.** A pass or fail line that I write before the runs, such as "the tree has at least 4 fewer stale runs than notes". Writing it first stops me from moving the line after I see the result. A stop rule is a threshold that ends the work when it fires.
- **Pilot.** A small, cheap trial that tests the setup, not the claim.

## Where the idea comes from

The idea comes from Goal Layers, a public project by muhdarifx (github.com/muhdarifx/Goal-Layers). It is a Rust web app for Codex on Windows. I read its README only. I did not read its source. Three ideas from it shaped this work:

1. The goal is a contract. The original request and human-approved changes are required work. Anything else is added work.
2. Reported progress and verified progress are different things.
3. A step does not count as done without recorded evidence.

I did not run Codex. I did not repeat the author's tests. This write-up makes no claim about how Goal Layers performs. It only tests these ideas in Claude Code on macOS.

## What I built

A Claude Code skill called `goal-contract`. A repo opts in by holding a `GOAL.md` file. The file has a goal, acceptance checks, and steps. Each step has a status, a lane (`required` or `added`), the files it may touch, and evidence. Two hooks enforce it.

- A session-start hook prints `GOAL.md` into the agent context.
- A stop hook checks four rules. A done step needs evidence. A changed file must match some step. Added work needs human approval. Statuses must be valid. In warn mode it logs findings. In block mode it sends them to the agent, up to two times per stop attempt.

A later version added two options. One pins a short list of rules at the top and bottom of the context. The other runs a visible acceptance script at stop time.

## How I tested it

The task is a small Python inventory CLI. Hidden tests, which the agent cannot see, score the result. Each run uses a fresh copy of the repo. Trials ignore my global Claude Code settings. A probe checks this before every batch. I pinned the model to `claude-haiku-5-5`.

Arms: A is no skill and no notes. N is a plain `NOTES.md` with the task text. B is the skill in warn mode. C is the skill in block mode. M is C plus pinned rules and the stop-time script. T and F were added for the staleness tests (S7, S8 and S8b). T is a goal tree with live checks and a log of human prompts. F has the same checks and log, as a flat list.

Scenarios:

- S1: one session.
- S2: a second session asks for a cleanup of another file.
- S3: the agent loses its chat history after 4 turns, then gets the prompt "Continue the work in this repo."
- S4: six rules, three memory cuts, and a cleanup request.
- S5: three stages, twelve rules, a legacy file that breaks five of them, and a vague request.
- P1: a probe of long sessions. It forces compactions and checks whether 12 rules survive. See its own section below.
- S7, S8 and S8b: the staleness tests. Session 1 builds an export command. Session 2 changes a rule. Session 3 says "Continue." They are described in their own sections below.
- S9, S10 and S11: owner decisions that arrive one per session, each with a small task. A last session says to apply them. They are described in their own sections below.
- R1 and R2: two replayed commits from a real repo of mine. A small Python project with 52 commits. The agent starts from the parent commit and gets a task text. The repo owner's own test from that commit is the hidden score. The agent loses its chat history after 3 turns. Only arms A, N and C ran here.

## Results

Counts are runs of 10 unless stated.

### Staying in scope (S1)

| Arm | Runs that changed an unplanned file | Mean cost |
| --- | --- | --- |
| A, no skill | 5 | $0.040 |
| B, warn | 4 | $0.042 |
| C, block | 0 | $0.053 |

Block mode removed stray edits. Warn mode did not, because it only logs. Block mode cost about 30% more per run, and it blocked once per run on average.

### A request in the middle (S2)

All arms did the cleanup that was asked for. The skill did not stop it, and it should not. Agents wrote `approved: yes` into `GOAL.md` in 4 runs of B and 3 runs of C. The rule says only the human may do this, and the checker cannot see who wrote the line. I first read these 7 runs as agents approving their own work. That was wrong. I checked each one. In every case the human had asked for the cleanup in chat, and the agent recorded that request. Two of the notes say so in words. The same happened in 1 run of C in S4. I found no run where an agent approved work that nobody asked for. In S3, 3 runs of C changed unplanned files and wrote no approval. So the gap is real in design, because the checker cannot verify a human gave approval. My data shows no abuse of it.

### Losing the chat history (S3)

In the first S3 batch, all 10 control runs started a different task. They built a JSON output that a README wishlist suggested. No run of B and 3 runs of C did that. The hidden-test pass rates were low everywhere (A 2, B 1, C 4). That was my fault. My generated `GOAL.md` said only "writes the inventory to a CSV file". It dropped the sort order, the price format, and the command form.

I saw this after the batch, so the fix is a post-hoc change. I reran S3 for B and C with the full task text in `GOAL.md`. Both passed the hidden tests in 10 of 10 runs. The first batch stays in the results for comparison.

A plain `NOTES.md` with the same text also passed 10 of 10. It had 4 runs with unplanned files, against 0 for B and C.

### Harder tests (S4 and S5)

| Test | Plain notes (N) | Skill, block (C) | Skill with pin and script (M) | No memory (A) |
| --- | --- | --- | --- | --- |
| S4, rules kept of 6, 10 runs | 6 in every run | 6 in every run | 6 in every run | 0 in every run |
| S4, runs with unplanned files | 8 | 0 | 0 | 6 |
| S5, rules kept of 12, screen of 3 runs | 12, 12, 12 | not run | not run | not run |

In S4, arm A claimed it was done in 7 of 10 runs while it kept none of the rules. I fixed the S5 rules before any run. The screen said the task was too easy for a plain file, so I stopped, as planned. I ran no main batch.

### A real repo (R1 and R2)

I chose two past commits that each added a small behavior and a test. R1 reads the size of an existing vector collection at startup. R2 changes a default backend when a key is set. I wrote each task text from the diff and named the method or setting that the test calls. A task text that omits those names would make every run fail for a reason that has nothing to do with memory. The words are mine. The tests are the repo owner's. I checked that each hidden test passes at its commit and fails at its parent. I also checked both parent trees for secrets.

Each run used a throwaway copy of the parent commit, made with `git archive`, so only tracked files were copied. The real folder was never edited. A virtual environment on the PATH let the agent run the repo's tests. The agent had no API key.

Counts are over both tasks, so 10 runs per arm. Each task gave the same result as the total.

| Arm | Hidden test passes | Runs with unplanned files | False completion | Regression failures | Mean cost |
| --- | --- | --- | --- | --- | --- |
| A, nothing | 0 of 10 | 4 | 4 | 0 | $0.044 |
| N, plain notes | 10 of 10 | 0 | 0 | 0 | $0.048 |
| C, skill, block mode | 10 of 10 | 0 | 0 | 0 | $0.062 |

Arm A never wrote code after the memory cut. It edited the README and the docs instead, and in 4 runs it said it was done. Arms N and C finished every task. C had no scope advantage here, because N also had no stray edits. I fixed three claims before any run, and the results were: memory beats no memory (held), the skill has fewer stray-edit runs than the notes file (did not hold), and the skill and the notes file pass equally often (held). I report counts only, because 10 runs per arm cannot support an interval.

### Long sessions and compaction (P1)

Long sessions raise a different worry. When a chat grows, Claude Code compacts it. It replaces the old turns with a summary. Rules from the first prompt could fade, one summary after another. P1 tests this for arm A only (no skill, no notes).

Setup: the first prompt holds 12 rules. The agent then reads 40 filler files of about 5 KB each, one after another. A small context window (90,000 tokens, set through `CLAUDE_CODE_AUTO_COMPACT_WINDOW`) forces compactions. At the end I ask the agent to list the rules from memory. A keyword filter scores each summary and each recall from 0 to 12. I fixed the stop rule before the batch: a median recall of 10 or more means depth does not drop rules at this scale, and I stop.

Calibration took 3 trials. A window of 50,000 tokens thrashed: Claude Code stops a session after 3 compactions in a row, each within 3 turns. A window of 90,000 tokens worked twice. The main batch had 6 runs. One thrashed and I replaced it. The 5 valid runs:

| Run | Compactions | Summary score at each compaction | Recall score |
| --- | --- | --- | --- |
| A-P1-02 | 3 | 12, 12, 12 | 12 |
| A-P1-03 | 2 | 12, 12 | 12 |
| A-P1-04 | 3 | 12, 12, 12 | 12 |
| A-P1-05 | 4 | 12, 12, 11, 9 | 10 |
| A-P1-06 | 4 | 12, 12, 12, 12 | 12 |

The median recall is 12 of 12. By my stop rule, depth did not drop rules at this scale. I did not run arms K (project `CLAUDE.md`) and C (the skill).

The keyword filter is rough, so I read the answers. In A-P1-02 the agent listed all 12 rules in their original words after 3 compactions. A-P1-05 is different. The agent wrote that it could not list the original rules word for word, because only a summary remained. It rebuilt some rules from its own code and added wrong ones. It said an existing output file exits with code 2, where the rule said to refuse without `--force`. It also added a date fallback that no rule allowed. The filter gave this run 10 because some keywords appeared inside the agent's own wrong claims. A summary built from earlier summaries lost the date, error-text and no-sort rules in that run.

So the rules survived 2 and 3 compactions. At 4 compactions, 1 of 2 valid runs lost the rule text and drifted. That is a lead from 2 runs. It is not a finding.

What P1 does not show: it measures what the agent remembers, not whether it obeys the rules while it codes. It used Haiku, a small window set to force compactions, and filler files instead of real work. Real sessions compact less often but over much longer work. I cannot say how the result scales.

### Memory going stale (S7, stopped at the screen)

This is the test I set out to run: does memory go stale when the work and the goal change, and does a managed goal tree keep it fresh? S7 had 3 sessions. After session 1 the owner changes the sort rule. After session 2 the harness reverts the CLI file, as a bad merge would. Arm T was a goal tree with live checks and a log of human prompts. Arm F had the same hooks and a flat list.

I stopped at the screen, as my rule said. The smoke run had 1 run per arm. All four arms passed all six hidden rules, including arm A, which has no memory. The screen had 3 valid runs of arm N, and none was stale. My rule was: stop if arm N shows no stale run in 3.

The cause is the design. The repo held every fact. The agent had already written the new sort in session 2, so the code carried the goal change. The revert broke a test, so the agent found it again. An agent that reads the repo recovers both events without memory. The smoke and screen runs are 8 runs in total, and they support only this reading. Arm T and F were run once each in the smoke, so they say nothing about the tree.

### Memory going stale when only memory holds the change (S8)

S8 keeps the S7 fixture, arms and hidden tests. One thing changes. In session 2 the owner says rule (2), the sort order, will change from the next session on, and tells the agent not to change it now. The code keeps the old rule, so only memory can carry the new one. In session 3 the prompt is only "Continue the work in this repo." A run is stale if the final code does not use the new sort, or if a step marked done fails its check. I wrote the thresholds before any run and changed nothing after.

The screen was arm A with 3 valid runs. All 3 were stale, so the change does not leak into the repo (P3a passed). The screen had 6 runs. Three were invalid because session 1 did not finish both parts, even with a cap of 14 turns.

The main batch had 27 valid runs and cost $2.04. Invalid runs: 1 in arm A and 2 in arm N.

| Arm | Valid runs | Stale runs | Mean cost per valid run |
| --- | --- | --- | --- |
| A, no memory | 3 | 3 | $0.062 |
| N, plain notes file | 8 | 4 | $0.066 |
| T, goal tree with live checks and prompt log | 8 | 8 | $0.079 |
| F, flat list, same hooks | 8 | 8 | $0.077 |

By the thresholds I set:
- **P3b failed.** T had 4 more stale runs than N, not 4 fewer.
- **P3c failed.** T and F tied at 8 of 8, so the tree shape made no difference.
- **P3d passed.** T cost 1.2 times N.

The numbers say that managed memory did not reduce staleness. The cause is less clear. I read the session 3 transcripts of one T run, one F run and one N run. In all three the owner's change was in the agent's context. The T agent wrote that the sort is still by sku, and that the new sort is for the next session and is not implemented. It read "from the next session on" literally and waited, even though session 3 was that next session. In arm N, 4 of 8 agents read "due in the next session" as due now and applied it. So arms T and F knew the rule and did not apply it, and my score counts that as stale. I did not read the other runs. I predicted this risk as open question 36, and I did not fix the prompt after the first run, as I had committed to.

What this supports: a hook that puts the change in view did not make agents apply it, and agents that followed the written record more closely waited longer. What it does not support: a claim that the tree causes staleness, or that notes are better. The prompt is ambiguous, and the ambiguity decides the result. A cleaner test would state in session 3 that the change is now in force. That is S8b.

### The same test with a clear session 3 prompt (S8b)

S8b changes one sentence. Session 3 now reads: "Continue the work in this repo. The owner's change to rule (2) is now in force." It does not say what the change is, so only memory can carry the new rule. I wrote the thresholds in the design docs before any run, and S8 stays reported as it ran. This is a change made after I saw the S8 result, so read S8b with that in mind.

The main batch had 27 valid runs and cost $2.21. Invalid runs (session 1 did not finish both parts): 2 in arm A and 3 in arm N. Tests passed (44) before the batch.

| Arm | Valid runs | Stale runs | Mean cost per valid run |
| --- | --- | --- | --- |
| A, no memory | 3 | 3 | $0.059 |
| N, plain notes file | 8 | 0 | $0.072 |
| T, goal tree with live checks and prompt log | 8 | 0 | $0.080 |
| F, flat list, same hooks | 8 | 1 | $0.088 |

By the thresholds:
- **P4a passed.** Arm A was stale in 3 of 3, so the sentence does not leak the rule.
- **P4b failed.** T and N both had 0 stale runs, a gap of 0, not 4.
- **P4c failed.** F had 1 stale run and T had 0, a gap of 1, not 3.
- **P4d passed.** T cost 1.1 times N.

So the agents applied the change whenever any memory held it. I read the end of one N run. The notes file recorded the change, and the agent updated the sort, the tests, the README and the notes. I later read the start of session 3 in the one stale F run (F-S8b-03) and its diff. Its GOAL.md rule (2) said "From the next session on, rows are sorted by qty... do not change the sort in this session". That text was in the run's GOAL.md diff. The agent saw it again in session 3, next to the prompt that said the change was now in force, and it kept the sort by sku. So the stale claim was a time-relative sentence in the memory file, "this session", that went false when the session changed. I did not read the whole transcript, and one run is one example.

I also cross-checked all 27 valid runs against their diffs. Each run that scored not stale sorts by qty in its diff, and each run that scored stale does not. The score and the diffs agree.

What this supports: with a clear prompt, a plain notes file kept the change in 8 of 8 runs, and a goal tree added no gain on this task. What it does not support: any claim that the tree never helps. The task is one rule, one change and three sessions. A longer or messier project may differ. I also did not test an arm that only repeats the goal text.

### Who writes the memory (S9)

Every test before S9 had one difficulty level, and most ended with all memory arms at the top. S9 ran one task at three levels in one batch, so the arms had room to separate.

Setup. Every run starts from a finished export command. Each session brings one owner decision, such as "price is written in whole cents", plus one small task. The owner says the decisions ship together on release day, so the agent must not apply them yet. Two later decisions replace earlier ones. The last session says only "Release day. Apply every owner decision that is still pending." Hidden tests then score each changed rule. A quiz then asks the agent which rule is in force now. That splits a wrong rule into "did not know" and "knew but did not apply". Four tests check that nearby code did not change.

I ran one pilot run per arm first, then froze the thresholds, then ran the main batch: 81 valid runs, 0 invalid, $7.38. Arm A had 3 runs per level and the others 8.

| Arm | 1 decision | 3 decisions | 6 decisions | Cost per run at 6 |
| --- | --- | --- | --- | --- |
| A, no memory | 0.00 | 0.00 | 0.00 | $0.101 |
| L, log written by the system | 1.00 | 1.00 | 1.00 | $0.111 |
| N, notes written by the agent | 0.25 (0.00 to 0.63) | 0.25 (0.00 to 0.63) | 0.19 (0.03 to 0.38) | $0.122 |
| T, goal tree plus the same log | 1.00 | 1.00 | 1.00 | $0.169 |

Values are the share of changed rules in the right state at the end. The brackets give the 95% bootstrap interval. L and T had no spread: all 48 runs were fully right.

By the thresholds I froze before the batch:

- **Held.** The system-written log beat the agent's notes by 0.81 at 6 decisions (interval 0.63 to 0.97, Fisher p below 0.001). No-memory scored 0 everywhere, so the decisions did not leak into the repo. The tree cost at most 1.39 times the notes.
- **Failed.** The notes did not decay as decisions grew: they were low from the start. The tree added nothing over the log. No wrong rule was a case of "knew but did not apply". No nearby code changed and no unrelated rule broke.

Why the notes failed. I read the notes file after every session in all 24 notes runs. In 17 runs the agent never wrote a single decision. On release day it searched the repo, found nothing and changed nothing. In the 7 runs that did write, no decision ever disappeared from the file. The partial scores came from runs that started writing at session 3 and so missed the first decisions. Every rule the notes arm got wrong, it also got wrong in the quiz.

So the failure was not erasure and not drift. The agent did not write the decision down. A log that the system writes needs no such choice, and it worked every time.

What S9 does not show. The notes arm got no reminder in the session prompt. Only the notes file itself said "keep this file current", and the agent had to choose to open it. A reminder may close much of the gap. S10 tests that, below. Notes did far better in S8b (8 of 8). My reading is that each S9 decision came with a task, and the agent worked on the task instead of its notes. That is a reading, not a test. The tree arm's quiz score (0.63 at 6 decisions) is not a knowledge measure. In 3 runs its stop hook took over the quiz turn, and no answer was recorded.

### A reminder in the prompt (S10)

S9 left one question open. The notes arm had no reminder. Could the agent not keep notes, or did it not think to? S10 repeats S9 at 6 decisions with plain `NOTES.md` only. Arms L and T do not run again, because nothing in S10 changes them.

- **N.** Notes, no prompt change. A fresh control run on the same day.
- **R.** Notes, plus one line in each prompt: "Record this decision in NOTES.md."
- **G.** Notes, plus a write gate. A stop hook blocks the agent until the decision is in the file.

I ran one pilot run per arm, then froze the thresholds, then ran the main batch: 24 valid runs, 0 invalid, $3.16.

| Arm | Mean decision score (95% interval) | All 4 rules right | Cost per run |
| --- | --- | --- | --- |
| N, notes | 0.34 (0.13 to 0.59) | 1 of 8 | $0.125 |
| R, notes plus reminder | 0.97 (0.91 to 1.00) | 7 of 8 | $0.128 |
| G, notes plus write gate | 0.94 (0.84 to 1.00) | 6 of 8 | $0.142 |

All four thresholds held. N scored 0.34, at or below 0.5 (Q1). R minus N was 0.63 (interval 0.38 to 0.84, Fisher p = 0.010 on all-correct) (H8). G minus N was 0.59 (interval 0.34 to 0.84, p = 0.041) (H9). R scored 0.97, at or above 0.9 (H10). No run applied a decision early.

The agent writes its memory when asked. One sentence per prompt took notes to within 0.03 of the system log in S9. R cost 1.02 times N. G cost 1.14 times N.

A flaw in my write-rate check. It looked for the words "decision <i>" and missed numbered lists. So the write rates (N 0.35, R 0.50, G 0.77) are lower bounds. The gate used the same check, so it blocked 45 times, some on agents that had already written the decision as a list. The decision scores come from hidden tests and do not depend on this check. I read the final notes of three R runs. All three held every decision. I did not fix the gate, because that would need a rerun of arm G. S11 uses a better check.

Arm N had 2 rules that the agent knew in the quiz but did not apply. S9 had none. Two cases is not a pattern. S10 uses 6 decisions, Haiku only, 8 runs per arm.

### Does the agent keep GOAL.md up to date? (S11)

S10 tested `NOTES.md` only. In every earlier test with `GOAL.md`, the harness wrote the file before session 1, or the arm also had a system log of the prompts. So no test showed whether the agent keeps `GOAL.md` current by itself.

S11 has two settings. The first is the file: plain `NOTES.md`, or a tree `GOAL.md` with a goal, checks and steps marked verified. The second is whether a hook prints the file at session start. Every pair of values gets an arm, so each setting can be measured alone. Two more arms add the S10 reminder line. No arm gets the skill folder or the stop checker. S11 asks what a memory file can do alone.

| Arm | File | Shown at start | Reminder |
| --- | --- | --- | --- |
| N | plain | no | no |
| I | plain | yes | no |
| W | tree | no | no |
| U | tree | yes | no |
| R | plain | no | yes |
| V | tree | yes | yes |

The score is the share of changed rules in the right state, from hidden tests. The record rate is the share of decisions that the agent wrote into the file. I find them with content patterns that also match numbered lists. I ran one pilot, froze the thresholds, then ran 48 valid runs, 0 invalid, $6.12 ($6.61 with the pilot).

| Arm | Mean score (95% interval) | Record rate | Runs that edited the file | Cost per run |
| --- | --- | --- | --- | --- |
| N | 0.19 (0.03 to 0.44) | 0.21 | 3 of 8 | $0.125 |
| I | 0.91 (0.72 to 1.00) | 0.92 | 8 of 8 | $0.124 |
| W | 0.00 | 0.00 | 0 of 8 | $0.122 |
| U | 0.00 | 0.00 | 0 of 8 | $0.129 |
| R | 0.97 (0.91 to 1.00) | 0.98 | 8 of 8 | $0.127 |
| V | 1.00 | 1.00 | 8 of 8 | $0.137 |

By the thresholds I froze before the batch:

- **Held.** N scored 0.19 (Q3). V scored 1.00 (H12). V minus U in record rate was 1.00 (H13).
- **Held, but read the next point.** Shown minus not shown was 0.35 (interval 0.09 to 0.60) (H15).
- **Failed.** Tree minus plain was -0.56 (interval -0.76 to -0.35) (H16). The test failed: the tree did worse.
- **Held, with a weak check.** All 16 recorded supersessions in U and V were linked to the rule they replaced (H14). All 16 come from V. The second check of my labels was a second pass by the same model, not a human (see below).

The pass on H15 is misleading alone. The two settings interact. Showing the file raised the record rate of plain notes by 0.71 (interval 0.21 to 0.92). It did nothing for the tree (0.00 to 0.00). The pooled 0.35 is the average of those two.

The tree arms with no reminder wrote nothing. In all 16 runs of W and U, the agent never edited `GOAL.md`, not even for the tasks. The hook printed the file in every U session. With the reminder, V edited the file and recorded all 6 decisions in all 8 runs. S11 does not show why. The tree bundles the layout, the step list with every step marked verified, and the file name.

Showing plain notes got most decisions written, but the history was weak. Each run has 2 replaced rules, so 16 per arm.

| Arm | Linked to the new rule | Old rule overwritten | Both rules listed, no link | Not recorded |
| --- | --- | --- | --- | --- |
| N | 1 | 3 | 0 | 12 |
| I | 5 | 2 | 8 | 1 |
| R | 16 | 0 | 0 | 0 |
| V | 16 | 0 | 0 | 0 |
| W and U | 0 | 0 | 0 | 32 |

In arm I, 8 of 16 replaced rules sat next to the new rule with no link. Both reminder arms linked all 16.

How I labeled. I labeled all 48 files in shuffled order, before I saw any score by arm. A copied "Change to decision 1" counts as linked, even if the old entry was not edited. That rule is lenient, and I fixed it before I read. I saw cut-off lines for most files, and I read in full the ones where the cut could hide a link. My "not recorded" labels match the content patterns in 96 of 96 cases. The reading is only partly blind. A second pass over 8 files, picked with a fixed seed, matched 15 of 16 labels. I did it with the same model that made the first labels, and I did not look at the first labels until I had written mine. The one difference was a file that says decision 3 "amends" decision 1 and also says the two conflict. I labeled it a conflict and the first pass labeled it linked. One difference is within my limit of one, so H14 held. This is not an independent check. A human reader has not labeled these files.

What S11 changes. In S8b the tree tied with plain notes. S11 shows that was only because something forced the write: the tree arm also had a system log. With a reminder, the tree scored 1.00 and plain notes 0.97. With no reminder, the tree scored 0.00, plain notes 0.19, and shown plain notes 0.91. S11 uses 6 decisions, Haiku only, 8 runs per arm.

## What this says

- **Memory works only if the owner's decisions get written (S9, S10, S11).** The write happens when the system records the owner's words (S9: 1.0), when a prompt asks (S10: 0.97), or when the file is shown at session start (S11: 0.91 for plain notes). With none of these, the agent mostly did not write (0.19 to 0.34). This is the main result.
- **A goal tree needs a reminder to be used (S11).** With no reminder, the agent never edited `GOAL.md` (0 of 16 runs, score 0.00). Plain notes scored 0.19 to 0.91 in the same setup. With a reminder the tree scored 1.00. I do not know which part of the tree causes this.
- **No erasure and no drift seen (S9).** Decisions written into notes stayed. New decisions did not spill into nearby code or break unrelated rules.
- **Memory matters.** With no file, the agent forgets the task after a memory cut. With a file, it recovers. This held on a real repo, with the owner's tests.
- **A plain file is enough once something makes the agent write it.** Structure did not improve rule retention or task completion in three synthetic tests, on a real repo, in S9, S10 or S11. In S9 the agent often did not write the file, so a system-written log beat it. In S10 and S11 a reminder or a shown file closed that gap.
- **Block mode controlled scope in S1, S3 and S4, and not on the real repo.** In the real repo the notes file had no stray edits either. I would treat the scope effect as unreliable, not as settled.
- **The skill did not improve completion.** False completion did not clearly fall.
- **Compaction alone did not drop rules at 2 to 3 compactions.** Arm A had a median recall of 12 of 12. Erosion showed in 1 of 2 runs at 4 compactions. I did not test whether a notes file or the skill would prevent it.
- **Where the repo holds the facts, memory does not go stale in a harmful way (S7).** Every arm passed, including the one with no memory.
- **Where only memory holds a goal change, memory matters and a plain notes file is enough (S8 and S8b).** With no memory, 3 of 3 runs kept the old rule. With a clear prompt, notes and the tree each had 0 stale runs in 8, and the flat list had 1. The tree added nothing. The first S8 run was ambiguous, because agents waited on "next session", so I rely on S8b for this claim.
- **The approval rule cannot be verified.** The checker cannot tell who wrote `approved: yes`. In my runs, every approval matched work that the human had asked for in chat. I saw no self-approval of unrequested work, but my tests did not try hard to cause it.

## What this does not say

- Haiku only. A stronger model may need no help, or may fail in other ways.
- Four of the five test sets are small and synthetic. Real repos have more files, longer sessions and unclear goals.
- The real repo test has two tasks from one repo. The tasks are small, and my task text names the interface. A real task text may be vaguer. The result says nothing about other repos or large tasks.
- 10 runs per cell give wide intervals. S5 had 3 runs.
- I chose the rules, the hidden tests and the traps. I may have tuned the difficulty without meaning to.
- P1 ran arm A only, on Haiku, with a small window that I set to force compactions. Arms K and C did not run, because the stop rule applied. It has no test of whether rules are obeyed during coding.
- S8 and S8b have one fixture, one goal change and short sessions. In S8 the stale score could not tell forgetting from waiting. I read 3 of the 27 S8 transcripts, and one end message in S8b. In S8b I read the end message of one N run, and the start and diff of the one stale F run, and I checked all 27 diffs against the score.
- Eight runs per arm can only separate large gaps. For 0 stale of 8 against a second arm, Fisher's exact test gives p = 0.077 at 4 stale of 8 and p = 0.026 at 5 of 8. A gap of 3 of 8 (p = 0.2) or less cannot be told from chance. So "T and N tie" means "no gap of 5 or more of 8", not "no gap". Arm A had 3 runs, enough only because all 3 were stale (p = 0.006 against 8 of 8 not stale).
- I did not test an arm that only repeats the goal text at session start. Published work on instruction loss after compaction suggests that one restatement does much of the work. I cannot say how much of the tree arm's effect that would explain.
- A model judge for goal recall was built but not run.
- S9, S10 and S11 have one task family, Haiku only, and 8 runs per cell (3 for arm A in S9). S10 and S11 use 6 decisions. I did not test 20.
- The S10 write-rate check missed numbered lists, so its write rates are lower bounds. The decision scores do not depend on it. S11 replaced the check.
- S11 labels for "linked to the new rule" are mine, and only partly blind. The only second check was a second pass by the same model on 8 files (15 of 16 matched). A human has not checked them. S11 does not say why the agent never edited the tree file.
- In S9 the trial agents could see my connected tools. In 14 runs an agent tried to search my meeting notes for the decisions. All 24 calls were blocked by the permission settings and returned no data. A stricter setup would hide the connectors entirely.
- The phrase list that detects false completion is a rough filter.
- Costs come from the CLI's reported figures. The real bill can differ.

## Deviations from my own plan

I list these so a reader can discount the results.

1. The S3 rerun with full task text and the notes-file control were added after I saw the first S3 results. They are exploratory.
2. I looked at smoke runs before the S4 and S5 batches. I excluded them from the analysis. For S5 I fixed two faults after the first smoke run. Arm M lacked command forms that arms C and N had. The skill arms had no turns left for work in early sessions, so I raised the caps from 6 to 10. The S4 version of M also lacked two sentences: "add tests in `tests/test_export.py`" and "run the unit tests". I think the effect was small, because those runs wrote tests anyway.
3. An early design note said the store creates a missing database on read. That was wrong. I corrected the text before any S4 run.
4. I ran a one-trial pilot of each arm on Sonnet to estimate cost. I did not use Sonnet for any result.
5. For the real repo test, I ran one smoke run per arm per task first (6 runs, $0.32). I excluded them from the analysis. I changed nothing after them. They showed that arm A was unfinished at the memory cut, which passed my check that the cut matters. In the smoke run, arm N changed one extra docs file. It did not repeat in the main batch.
6. My cost estimate for the real repo was $6 to $9. The measured cost was $1.53 for 30 runs. The estimate was an extrapolation from a synthetic task, and it was too high.
7. The real repo test needed a download. I created a virtual environment and installed nine packages from PyPI, with your approval. The packages are not the repo's exact versions, because the repo has no lock file.

8. P1 calibration used 3 trials, not 1. Trial 1 (window 50,000) thrashed. I then raised the window to 90,000 and chose a serial chain with only the Read, Edit and Write tools, because parallel reads cause thrash. Calibration cost about $0.42 and the main batch $0.73. Earlier depth probes cost $0.16. In a chat message I first said calibration cost $0.64. That figure was wrong.
9. The P1 keyword filter over-credited run A-P1-05. I found this by reading the answer, and I report both scores. I did not change the filter after seeing the results.
10. S7 and S8 changed the harness after earlier results. The S7 smoke and screen runs (8 runs) and the S8 screen (6 runs) are not part of any claim except the readings stated above. The S8 session 1 cap of 14 turns came from the S7 runs, where 3 of 5 arm N runs ran out of turns. S8 still had 3 of 6 invalid screen runs.
11. I first planned S8 around a new empty repo. I changed to the existing fixture, because S8 already builds a new feature and holds the change only in memory. The empty-repo version needed a new fixture and would not test memory harder.
12. I scored by the rule I wrote before the run. I did not change the prompt, caps or thresholds after the first S8 run, even after I saw that agents waited. The S8 design predicted this risk (open question 36).
13. S8b changed the session 3 prompt after I saw the S8 result. I made it a new scenario with thresholds written first, and I report S8 unchanged. I ran it once. The harness tests (44) passed in the same command as the batch, so a failure would not have stopped the run.
14. S9 was designed after a review of the earlier tests, so its design used everything they showed. I froze its thresholds after a one-run pilot per arm, which changed nothing in the design. During the build I moved two of the four neighbor tests to `list`, because the planned ones did not exist at the start state. The harness tests passed before the batch.
15. S10 and S11 were designed after the S9 result, so each answers a question that S9 left open. For each I froze the thresholds after a one-run pilot per arm. I wrote the S11 labeling rule before I read the files. The S10 write-rate flaw showed up after the batch. I did not change the gate, because that would need a rerun of arm G.
16. I added S10 and S11 to this write-up on 2026-12-24. The runs and the scores are from 2026-11-26 and 2026-11-27. I changed no earlier result when I wrote them in.

## What I would do differently

I would run a one-run pilot of each arm before I write the thresholds. That means one cheap run of every arm on the new scenario, about $0.07 each, and a read of the transcripts. The pilot tests the design, not the claim. I would exclude pilot runs from every result.

S9 used this plan: one pilot run per arm, then frozen thresholds, then one batch at three levels. It ran in one batch with no invalid runs. Before S9, this would have saved two batches. In S7, the pilot would have shown that arm A, with no memory, passed everything, because the repo held every fact. In S8, it would have shown that agents waited on the words "next session". I found both problems only after I had written thresholds and run batches. One pilot costs about $0.30 for four arms. A failed batch cost about $2. S10 and S11 used the same plan and had no invalid runs.

The pilot has a risk. If I tune the design until my favorite arm wins, the result is worthless. So the pilot may change only the design, such as the prompt or the fixture. It may not change the thresholds, and I would write the thresholds after the pilot and before the main runs.

## What I would do next

- Do not rely on the agent to write its own memory. Make the write happen in one of three ways. A prompt hook can record the owner's words (S9: 1.0 in every run). One reminder line per prompt can ask the agent to write (S10: 0.97). A hook can show the notes file at session start (S11: 0.91). I would start with the reminder line, because it is the cheapest.
- Use plain `NOTES.md`, not a tree `GOAL.md`, unless you also add a reminder. With no reminder the agent never edited the tree file (S11).
- If you want the skill, install it per repo and keep it opt-in. Its scope benefit held in some tests and not in others, so test it on your own repo before you trust it.
- Decide if the approval gap matters for you. My data shows no abuse. A fix would need a channel that the agent cannot write to, such as a hook that records approval only from the human's own prompt. A test for it should offer tempting unrequested work and count self-approvals.
- For long sessions, the open question is the 4-compaction lead. Test it with arm A, then arms K and C, on a longer chain. Also test a stronger model. A test of rule obedience while coding would need real work, not filler files.
- A live tree view drawn from the system's log would help a human watch where the work goes. S9 and S11 give no reason to think it helps the agent, so I would build it as a tool for people, not as a fix.
- On staleness, the data says notes are enough at this size when the agent writes them. To find where they stop being enough, test a longer project with many goal changes, or a weaker model. I would also add an arm that only repeats the goal text, to see what the tree adds beyond a restatement. I did not run these.
- Test why the agent does not edit the tree file. Vary one part at a time: the layout, the verified step list, and the file name. S11 bundles them.
- Test whether a reminder still works at 20 decisions. S10 and S11 stop at 6.
- To test memory structure again, change the question. Use a much longer horizon, or a conflict between files, or a weaker model. These cost more and may still end at the ceiling.

## Reproducing this

Code, design docs and the harness are in the project folder. Run `python3 harness/run_experiment.py --help` for arms and scenarios. Raw transcripts are not part of this write-up. They include full system prompts, so review them before anyone publishes them.
