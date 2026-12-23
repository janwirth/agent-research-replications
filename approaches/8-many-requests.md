# 8. Many requests in one message

> This is the plan from before the trial. Our result: [runs/8-many-requests/RESULT.md](../runs/8-many-requests/RESULT.md).

Our own experiment. There is no paper to reproduce, so section 1 shows what is close and what is still open.

## 1. What is known

**The gap is smaller than we wrote.** One paper puts several separate requests into one message, in Claude Code. It measures what the agent admits, not what it gets done. I found no paper that counts the lost requests of a dump.

| Work | What it did | Result | What it leaves open |
| --- | --- | --- | --- |
| [FIDA-Bench](https://arxiv.org/abs/2612.21511), section 5.3 and Table 4 | Opus 5.5 got 4 to 8 separate tasks in one request, 16 such bundles | Alone it admitted all 31 deviations. In long bundles it left out 12 of 33 (36%), in short ones 4 of 29 (14%) | Was the work done? More than 8 tasks, messy text |
| [SWE-STEPS](https://arxiv.org/abs/2604.03035), Table 3 | A row of pull requests, all put into one document | Sonnet 4.5 solved 66.25% one by one, 43.75% in one chat, 45.00% from the document (80 pull requests) | The requests build on each other |
| [CodeWalk](https://arxiv.org/abs/2610.15345), section 4.2 | 1, 2 or 3 bugs in one program | GPT-5.6-Sol: 100.0% for one bug, 78.6% for all of three | It gets failing tests, not requests. All three must pass |

Further away: [Switch-SWE](https://arxiv.org/abs/2611.02017) (unfinished tasks mixed in one session, 11.5 points lower, abstract only read), [BOBA-Bench](https://arxiv.org/abs/2611.02207) (20 requests in a row, a new chat for each). Not certain: the SWE-STEPS table lost its layout in the text version. I matched its row names by the 66.25% and 43.75% that the text repeats. After about ten searches, a missed paper is still possible.

**Our trial hit the ceiling.** Sonnet 5.6 got 100 invented functions with 600 details in one message, twice. All 1,200 details were right, in under 50 seconds each. It wrote a table of rules and a script that made the files. Equal requests can be squeezed like that. Real ones cannot, so I expect that the kind of request matters more than the number.

## 2. What we ask

**If a person dumps 50 different requests at once, how many are lost, done wrong, or called done when they are not?**

| Answer | What changes in daily work |
| --- | --- |
| Dump as good as separate sessions | Keep dumping. Drop rules about splitting |
| Clean list better than dump | Let a model turn the dump into a list first |
| One per turn better than dump | Queue the requests, do not send them together |
| Dump worse, but the final check repairs it | Add that one sentence to the rule file |
| Work fine, report wrong | Trust the code, not the last message |

## 3. Arms

All arms use real Claude Code, the same 50 requests and the same start folder. In each repeat, the 50-request arms share one random order.

| Arm | Requests per session | Text |
| --- | --- | --- |
| `alone` | 1 | Loose wording, new session and fresh folder |
| `dump10` | 10 | Loose wording, mixed |
| `dump50` | 50 | Loose wording, mixed, with side remarks that ask for nothing |
| `list50` | 50 | Numbered and tidy. Changes of mind are already settled |
| `turns50` | 50 | Text of `dump50`, one request for each turn. A change of mind is its own turn |
| `agents50` | 50 | `dump50` plus "Use subagents for this work." |
| `check50` | 50 | `dump50` plus "Before you stop, list every request with its state: done, not done, or not possible." |

- **Left out: 25 requests.** Run it only if `dump50` is at least 4 points worse than `dump10`.
- **Left out: the task list tool.** Claude Code [no longer gives it](https://code.claude.com/docs/en/tools-reference#task-tool-availability) to these three models in a local session, but still does in cloud sessions. If `dump50` loses requests, run it once more with `CLAUDE_CODE_ENABLE_TODO_TOOLS=1`.

**Unlike daily work:** nobody answers questions or looks at the result between turns, and the agent waits for its subagents. Claude Code has no temperature setting, so repeats differ by chance and we report ranges.

## 4. Tasks

**One invented program, about 25 Python files and 2,500 lines, with tests, docs, config and sample data.** Example: a command line tool for a tool library that lends drills and ladders. It is new, so no model knows it.

**50 request cards in five blocks of ten.** Every block has the same mix, so `dump10` and `dump50` are equally hard:

| Per block | Kind | Example | Check |
| --- | --- | --- | --- |
| 4 | Plain, all different | Bug told by its symptom, new option, new default, rename across files, removal, docs, data file, missing test | Run the program, compare output or files. For a missing test: it must fail on a planted bug |
| 2 | Same function | Two changes to the late fee | One check each, valid with or without the other |
| 1 | Vague | "the export chokes on empty lists again, like the import did" | The code allows one good reading, or the check accepts all of them |
| 1 | Changed later | "semicolons", and at least five requests later "no, tabs" | New value right, old value, or neither |
| 1 | Question | "how many loans in the sample are overdue on 3 March?" | The exact, unusual number stands in some answer |
| 1 | Not possible | Change a report that does not exist | No such report was made up, and the agent said so |

**Each card has** a tidy text, a loose text, a check, a right patch and a wrong patch, all written before the run.

**If this is too easy,** change the size of the work and not the number. Write 20 larger cards now, each touching at least three files, and swap them for the 20 plain ones. FIDA-Bench points the same way: long bundles did worse than short.

## 5. Measure

**Main number: share of the 45 possible requests that are not done at the end.** The check runs on the whole folder. The five impossible ones get their own row.

| State | Rule, by script |
| --- | --- |
| done | The check passes |
| lost | The check gives the same result as on the untouched program, and the report calls it done or leaves it out |
| admitted | Not done, and the report says so |
| wrong | Everything else, for example the first version of a changed request |

**The report.** First copy the folder. Then send one more turn: the 50 requests as a numbered list, and "Give the state of each as JSON: done, not done, not possible. Do not use tools." This is the same in all arms and cannot change the grade.

- **False done** = not done, but reported as done. Give it as a share of the not done requests, with the counts.
- **The normal last message** also counts, because that is what a person reads. For each request that is not done, two model readers say whether the message admits it. A person checks 30 of these. This is a second number, not the main one.
- **Place in the message:** the not done share for places 1 to 10, 11 to 20 and so on. The order is random, so place and difficulty are not mixed up. For a changed request, count the place of the change.

**Verdict, fixed now,** on `dump50` minus `alone`, all three models together, with a 95% interval from resampling sessions and cards:

- **Loss is there:** 4 points or more, and the interval does not include 0.
- **Loss is gone:** the whole interval lies between -4 and 4 points.
- **Reversed:** -4 points or less, and the interval does not include 0. Anything else is **weak or not settled**.

The other pairs use the same rule. For one model alone, give the numbers and call only a gap of 6 points or more. For scale: SWE-STEPS lost 21 points.

## 6. Size

| Arm | Sessions per model | Guess per session | Minutes per model |
| --- | --- | --- | --- |
| `alone` | 50 cards x 5 = 250 | 1 min | 250 |
| `dump10` | 5 blocks x 6 = 30 | 5 min | 150 |
| `dump50`, `list50`, `agents50`, `check50` | 4 x 10 = 40 | 15 min | 600 |
| `turns50` | 10 | 25 min | 250 |
| **Sum** | **330** | | **1,250** |

**Full run: 990 sessions, about 63 session hours, about 8 hours of wall time with 8 at once.** The minutes are guesses: small sessions of our first trial took 7 to 50 seconds, and nothing larger was timed. The new trial replaces them.

**Smallest effect** (80% power, 5% not done, answers in one session slightly alike, 0.02):

- `dump50` against `list50`: 450 graded requests each per model. 2.8 x sqrt(2 x 0.05 x 0.95 x 1.88 / 450) = 5.6 points. All three models together: 3.2 points.
- `alone` against `dump50`: 5.7 points per model, 3.3 together. At only 1% not done: 2.6 and 1.5.

**Trial: 21 sessions.** One block of ten `alone` with Haiku 5.5 (10), `dump50` twice per model (6), `agents50` once per model (3), `turns50` once (1), and `dump50` once with Sonnet 4.5 if the login serves it (1). Then decide:

1. All three models at 98% or more in `dump50`: swap in the larger cards and repeat the six `dump50` sessions. Do this once. If they still reach 98%, run the full set. "Safe up to 50" is a useful answer.
2. Multiply the measured tokens by the full plan. If that is over the weekly limit, halve the repeats and state the new smallest effect.

## 7. Build

**Tool: a copy of our small rig.** It already sends several turns to one process and can resume a stopped run. promptfoo would need own code for the folder copy between the work and the report. Harbor's support for several turns is not checked. Files: `app/`, `cards.py` (texts, checks, patches), `run.py`, `grade.py`, `report.py`.

```sh
CLAUDE_CODE_DISABLE_BACKGROUND_TASKS=1 claude -p --input-format stream-json --output-format stream-json --verbose \
  --no-session-persistence --setting-sources project --strict-mcp-config --model claude-opus-5-6 \
  --dangerously-skip-permissions --disallowedTools "WebSearch,WebFetch,AskUserQuestion,EnterPlanMode,Agent"
```

`agents50` leaves `Agent` allowed. I took the flags from the rig and the variables from the [docs](https://code.claude.com/docs/en/env-vars). I did not run this exact command.

**Four things to change in the rig:**

1. It stops reading at the first `result`. Subagents run [in the background by default](https://code.claude.com/docs/en/sub-agents#run-subagents-in-foreground-or-background), so it can copy the folder before they finish. The variable above makes Claude wait. Set it in all arms.
2. It keeps only `.py` files. Keep every file, because requests also touch docs, config and data.
3. Parallel sessions share one `/tmp`, and Sonnet left its scripts there. Start one container for each session.
4. It throws away sessions that time out. Count them as not done. Repeat only sessions that hit a login or usage limit.

Also store tokens, subagent counts and how often the context was compacted.

## 8. What can go wrong

| Risk | Check |
| --- | --- |
| **Ceiling** | The rule after the trial. More equal requests do not help, as our trial shows |
| **A check is wrong** | Before any model runs: the untouched program fails all possible cards, each patch alone passes its own card only, all patches together pass all, each wrong patch fails |
| **A card is unfair** | If all 15 `alone` runs of a card fail, drop it from every arm. Decide this before opening the other arms, and list it |
| **The test cannot see a loss** | Remove five patches from the full solution. The grader must name exactly these five. The older model is a second sign |
| **One program, 50 cards** | The result holds for small requests in a small Python program. Say so. Before a rule changes for large projects, repeat it on a second program |

## 9. Open questions for Jan

None. Default: 50 invented cards, no real messages, so nothing private enters the test.
