# Next steps (2026-11-20)

## Lekhni: is it worth testing? (side task, park it)

Lekhni already sets `num_ctx` to 16384 and sizes it per call (`notes.py:138`, `notes.py:2005`). The silent-truncation problem from the online report does not apply. Nothing to fix there.

Candidates to compare, all through the existing `scripts/compare_models.py`:

| Candidate | Why | Risk |
|---|---|---|
| `qwen3:8b` (today) | Baseline | Slow on long notes |
| Liquid LFM2-2.6B-Transcript | Built for meeting notes. About 2.7 GB. | Vendor scores only |
| Gemma 4 E2B, 128K context | May remove the chunk step | One developer's report |
| Inkling 2 Mini | New. 26B, needs 32 GB by their claim. | Probably does not fit 16 GB |

The `minutes-core` project only confirms that Lekhni's chunk-then-merge design is common. We do not need to check it.

Verdict: worth one run, not urgent. It does not block the goal-contract experiment. Do it after S9.

## goal-contract-experiment: what the online notes change

1. Add arm R to S9. It re-injects the goal text at session start, with no tree and no live checks. If R ties T, the tree adds nothing beyond restating the goal. Cost: about $0.60.
2. Cite Task Memory Engine and Mage as prior work. Claim only the tree-versus-flat test.
3. Keep R7. Online evidence says a rule in context is not always followed. Checking the work is the part that adds value.

## Order of work

1. You decide: greenfield S9 yes or no, and arm R yes or no.
2. I rewrite Part 8 and ADR-27 for S9 (architecture, adr, logic_flow, api). Each gets its Visual Level chart. Then I stop for your review.
3. You approve the docs.
4. I build S9 (prompts, scenario, arm R, scoring, tests). All tests must pass.
5. Screen run: arm A, 3 valid runs. Stop if fewer than 2 are stale.
6. Main batch if the screen passes: A 3, N 8, T 8, F 8, R 8. Cost cap about $5.
7. Score with the pre-registered thresholds. Update the write-up with the S7 and S9 results and the prior work.
8. You decide: publish or not, and commit or not. Nothing is committed now.

## Is it a waste of time?

No for S9. S7 showed that a repo can carry the goal, so the open question is the greenfield case. S9 answers it, and a negative result is still a result. The Lekhni test is the side task. Skip it if time is short.
