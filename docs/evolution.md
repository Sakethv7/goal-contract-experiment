# Evolution log: how each claim changed

ADRs record design decisions. This file records what I believed, why, and what changed it.

## Visual Level

```mermaid
flowchart TD
    A[Ask if a goal file keeps an agent on task] --> B[E2: A plain notes file does most of the work]
    B --> C[E4: The agent does not write its memory]
    C --> D[E6: The agent writes its memory when asked]
    D --> G[E9 and E10: Shown plain notes get written. A tree GOAL.md does not, unless asked]
    G --> E{Does it hold at 20 decisions?}
    E -- not tested --> F[Run a new test before any claim]

    classDef old fill:#e5e5e5,stroke:#777,color:#222
    classDef new fill:#cfe3ff,stroke:#2a62b8,color:#10264d
    classDef fail fill:#ffd6d6,stroke:#b82a2a,color:#4d1010
    class A,B old
    class D,G,E,F new
    class C fail
```

Caption: grey claims were later narrowed, the red claim was replaced, and blue is where we are now. The last box is open.

## Rules for this log

The rules are in section 14 of the global `CLAUDE.md`. In short: append only, name the evidence and what goes against it, and change only the status line of an old entry.

## Checkpoints

I wrote E1 to E8 on 2026-11-26, after the fact. Dates come from the write-up and the design docs.

### E1 (2026-11-20): Block mode stops stray edits
- **Came from:** start.
- **Evidence:** measured. S1: block mode had 0 of 10 runs with stray edits. No skill had 5.
- **Against:** R1 and R2. The plain notes file had no stray edits either.
- **Limit:** the effect showed in S1, S3 and S4, not on the real repo.
- **Status:** narrowed by the R1 and R2 results.
- **ADR:** ADR-3.

### E2 (2026-11-20): A plain notes file does most of the work
- **Came from:** the S3 rerun, which added a notes file as a control (ADR-9).
- **Evidence:** measured. S3, S4, R1 and R2. S8b later agreed (2026-11-21).
- **Against:** S9 (added later, see E4).
- **Limit:** in S3, S4, R1 and R2 the harness wrote the file before session 1.
- **Status:** narrowed by E4. It holds when the file already holds the facts.
- **ADR:** ADR-9.

### E3 (2026-11-21): A goal tree adds nothing over plain text
- **Came from:** the first question: does staleness need a managed goal tree?
- **Evidence:** measured. S8b and S9.
- **Against:** none found. In S8b the flat list had 1 stale run and the tree had 0, under the threshold.
- **Limit:** 6 decisions or fewer. In S9 the tree arm also had the system log. No test of `GOAL.md` as the only memory.
- **Status:** narrowed by E11. The write-up shows the current claim since 2026-12-24. The portfolio note, if it exists, still shows the older claim.
- **ADR:** ADR-25, ADR-31.

### E4 (2026-11-21): The agent does not write its memory, so do not rely on it
- **Came from:** E2 and the S9 sweep.
- **Evidence:** measured. S9: notes scored 0.19 to 0.25. In 17 of 24 runs the agent wrote no decision.
- **Against:** S8b: notes kept one change in 8 of 8 runs.
- **Limit:** no prompt asked the agent to write. I stated this limit when I published the claim.
- **Status:** replaced by E6. The write-up shows the current claim since 2026-12-24. The portfolio note, if it exists, still shows this claim.
- **ADR:** ADR-29, ADR-31.

### E5 (2026-11-21): Withdrawn: 10 runs cannot support an interval
- **Came from:** the first write-up.
- **Evidence:** an interval can be computed. It is wide.
- **Against:** not applicable.
- **Limit:** not applicable.
- **Status:** withdrawn by ADR-32.
- **ADR:** ADR-32.

### E6 (2026-11-26): The agent writes its memory when asked
- **Came from:** the limit of E4.
- **Evidence:** measured. S10: notes 0.34, with a reminder 0.97, with a write gate 0.94. 8 runs each.
- **Against:** none found. One reminder run missed 1 rule.
- **Limit:** `NOTES.md` only, 6 decisions, Haiku only. The write-rate measure undercounts.
- **Status:** current.
- **ADR:** ADR-35.

### E7 (2026-11-26): Without memory, the agent forgets
- **Came from:** a summary I gave in chat.
- **Evidence:** measured. S3, S4, R1, R2, S8b and S9.
- **Against:** S7. The one no-memory run passed every hidden rule, because the repo held the facts.
- **Limit:** in the first S3 batch, a short `GOAL.md` did little better than no memory, or worse (1 and 4 of 10, against 2).
- **Status:** narrowed by E8.
- **ADR:** none.

### E8 (2026-11-26): A fact that exists only in chat is lost unless a file holds enough detail
- **Came from:** E7, after a check against S7 and S3.
- **Evidence:** measured, and partly expected by design: a new session has no chat history.
- **Against:** none found.
- **Limit:** small Python tasks, Haiku only.
- **Status:** current.
- **ADR:** none.

### Earlier correction (date not recorded): "Agents approved their own work" (S2)
- **Came from:** my first reading of 7 approval lines.
- **Evidence:** I checked all 7 cases. The human had asked for each one in chat.
- **Against:** not applicable.
- **Limit:** the checker still cannot tell who wrote an approval line.
- **Status:** withdrawn. The write-up records the correction.
- **ADR:** none.

### E9 (2026-11-27): Showing plain notes at session start gets most decisions written, with no reminder
- **Came from:** O1 and the 2 by 2 design of ADR-36.
- **Evidence:** measured. S11: record rate 0.92 shown, 0.21 not shown. Score 0.91 against 0.19. 8 runs each.
- **Against:** in the shown runs, 8 of 16 replaced rules had no link to the new rule (unconfirmed labels). A reminder gave 16 of 16 links.
- **Limit:** plain `NOTES.md` only. 6 decisions, Haiku only. This narrows E4 further.
- **Status:** current.
- **ADR:** ADR-36.

### E10 (2026-11-27): The agent does not edit a tree GOAL.md unless asked, even when shown it
- **Came from:** O1.
- **Evidence:** measured. S11: arms W and U edited the file in 0 of 16 runs. With a reminder (V), 8 of 8 runs recorded all 6 decisions and scored 1.00.
- **Against:** S8b and S9 tree arms scored well, but they also had a system log, so they do not test this.
- **Limit:** the tree bundles layout, a step list marked verified, and the file name. The cause is not tested.
- **Status:** current.
- **ADR:** ADR-36.

### E11 (2026-11-27): A tree adds nothing over plain text only when something forces the write
- **Came from:** E3, after S11.
- **Evidence:** measured. With a reminder, tree 1.00 and plain 0.97. With no reminder, tree 0.00 and plain 0.19 not shown, 0.91 shown.
- **Against:** none found.
- **Limit:** this narrows E3: with no reminder, the tree did worse than plain text, not equal. 6 decisions, Haiku only.
- **Status:** current.
- **ADR:** ADR-36.

## Open

- **O1.** Answered by E10: not without a reminder.
- **O4.** Why does the agent not edit the tree file? Not tested (open question 58).
- **O2.** Do the S10 results hold at 20 decisions? Not tested.
- **O3.** Does an evolution log help an agent stay on track? Not tested.
