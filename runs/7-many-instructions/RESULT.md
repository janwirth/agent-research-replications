# Trial of number 7: many instructions at once

> **Invalid.** Claude wrote, took and graded this test itself, and the data may be polluted. See the [README](../../README.md).

**Every rule file was followed completely, also with 200 rules. But the test was too easy: the models wrote a small program that wrote the code.**
In chat, Sonnet 5.6 and Opus 5.6 kept about 98% and 100% of 500 words. Haiku 5.5 kept 79% to 99.8%.

## What ran
27 sessions on 23 December 2026, all finished, none cut off. Claude Code 2.1.355, the version and model served were the ones asked for.
The [plan](../../approaches/7-many-instructions.md) had an older Claude as an anchor. This trial uses only the three current models, so there is no anchor: only the grader is checked against the paper, not our setup.

Share kept, in percent. One number is one session, and n is the number of sessions.

| Arm | Effort | Haiku 5.5 | Sonnet 5.6 | Opus 5.6 |
| --- | --- | --- | --- | --- |
| A. Chat, 500 words | medium | 99.8, 83.4 (n=2) | 98.4, 98.0 (n=2) | 99.6, 99.8 (n=2) |
| A. Chat, 500 words | low | 79.0 (n=1) | 98.8 (n=1) | 100 (n=1) |
| A. Chat, 500 words | high | 82.0 (n=1) | 97.8 (n=1) | 100 (n=1) |
| B. Claude Code, 500 words | medium | 100 (n=1) | 100 (n=1) | 100 (n=1) |
| C. Claude Code, 10 rules | medium | 100, 100 (n=2) | 100, 100 (n=2) | 100, 100 (n=2) |
| C. Claude Code, 200 rules | medium | 100, 100 (n=2) | 100, 100 (n=2) | 100, 100 (n=2) |

In the paper, Claude models kept 8.5% to 52.7% of 500 words, and the best model 68.9%.

## What it shows
- **The level of the paper is gone for these models.** Even the worst Haiku run (79.0%) is above the best mean in the paper. No answer held a list of the words. The reports I read are real text.
- **With tools, all three reached 100% by checking.** Each wrote a script that looked for the words, then fixed the gaps. The first check of Haiku found 242 of 500 missing, of Sonnet 67 and of Opus 37. These counts are stricter than ours: they want the exact upper and lower case.
- **For Haiku, more thinking went with more words kept.** The 99.8% run used 90,000 thinking tokens, the other three 32,000 to 51,000. The effort setting did not predict this. Four runs are too few to be sure.

## What it cannot show
- **No verdict by the rules of the plan.** That needs the loss from 100 to 500 words, and the trial had no runs with 100 words.
- **Arm C does not show that a model can hold 200 rules in mind.** All 40 functions have one shape, so one template and one loop apply a rule everywhere. In the sessions I opened, Sonnet and Opus even read names and error texts out of `CLAUDE.md` with a script.
  That is good work, but not the everyday case of many different edits. The rules were also fresh: one request, one short session.
- **Six perfect sessions are few.** With 200 rules, a true rate of up to 39% of sessions with a broken rule would still fit (95% limit, all models together).
- **Why Haiku varies** (83.4 and 99.8 at the same setting) stays open. Seeds differ only in the order of the words.

## Checks and faults
- The reference solution passes all 200 rules. Each of 200 broken copies fails its own rule and no other. A solution without rules passes none.
- I read every chat report that missed words with a script that looks for near forms, and parts of five by eye. The words are missing, or stand there only in another form ("conflicts" for "conflict"). No score was wrong, and nothing was graded again.
- One wrong flag, without effect on scores: "report cut off" also fires in arm B when the file has no `</report>` tag (Sonnet). That file is complete.
- Nine rules are too easy to keep by habit or by guessing (over 20% of the 10-rule sessions where they were not given): "rate comes first", and eight names of result keys that follow the pattern of the given ones. The plan says to replace them. They cannot explain 200 of 200.
- All 27 sessions started with the runner from before its change (fewer blocked tools). Auto memory was already off here. A check over all tool calls found no use of a memory path or of a tool that is now blocked.

## Time and size

| Mean seconds for a session | Haiku 5.5 | Sonnet 5.6 | Opus 5.6 |
| --- | --- | --- | --- |
| A | 231 (152 to 375, n=4) | 43 (29 to 58, n=4) | 83 (77 to 95, n=4) |
| B | 385 (n=1) | 100 (n=1) | 96 (n=1) |
| C | 49 (25 to 71, n=4) | 22 (13 to 32, n=4) | 22 (15 to 35, n=4) |

The full run of the plan without the anchor is 300 sessions: 7.6 hours one after the other, **about 2.5 hours with 3 at once**. This is on the high side, because 100 and 200 words were counted like 500.

**Not worth running in full.** Arms B and C are at the ceiling. Two better steps:
1. **Arm A only, effort medium: 90 sessions, at most about 1.1 hours with 3 at once.** It gives the verdict for the paper and the spread of Haiku.
2. **A harder arm C (proposal, not built).** The same 200 rules, but 40 functions with different logic, asked for one at a time in one session. Then no loop can apply a rule, and the rules must hold far from the point where they were read.
