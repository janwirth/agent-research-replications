# Do old findings about coding agents still hold?

We take papers about coding agents and test their findings again with Haiku 5.5, Sonnet 5.6 and Opus 5.6.

**State on 23 December 2026: no finding is confirmed or refuted yet.** 3 of 8 had small trials. The first full run, number 4, is paused at 78 of 90 sessions.

There are three layers, and each has its own table:

1. **The paper:** made the finding first.
2. **Others:** tested old findings again before us.
3. **We:** our own runs. Only this layer is our result.

## Progress and verdicts

| # | Question | 1. The paper found | 2. Others found later | 3. We found | Our verdict |
| --- | --- | --- | --- | --- | --- |
| 1 | Does it hurt to give a task bit by bit? | Yes, 39% lower score | The authors again in 2026: still 33% lower | – | ⚪ Not started |
| 2 | Does it hurt to change your mind on the way? | Yes, but newer GPT models lose less (72, 18, then 6 points) | No re-test found | – | ⚪ Not started |
| 3 | Do many fixes in a row get worse? | Yes, from 59% to 37% solved | A similar study: almost no loss, but with another setup | – | ⚪ Not started |
| 4 | Does the agent hide what it did not read? | Yes, in 80% of incomplete reviews | No re-test found | In 1 of 6 incomplete reviews | 🟡 Open, too few runs |
| 5 | Are subagents worth it? | A few points more for about 3 times the price | No re-test found | – | ⚪ Not started |
| 6 | Do rule files help? | No clear gain, and 13% to 16% more cost in Claude Code | Two later studies of the cost disagree | – | ⚪ Not started |
| 7 | How many of 500 instructions does it keep? | At most 69%, Claude models 9% to 53% | No re-test found | 79% to 100% of the words, and 99% to 100% of 200 rules in a long session | 🟢 The old limit looks gone, small trials |
| 8 | Do requests get lost in one big message? | No paper, this is our own question | Closest: reports leave out more when tasks come together | 0 of 540 lost | 🟢 Safe in a small project, small trial |

⚪ no run yet · 🟡 ran, but no answer · 🟢 clear direction from a small trial, not proven

"No re-test found" means that our short search found none. The details and sources of each paper are in [papers.md](papers.md).

## Our results

All results so far come from trials on 23 December 2026 in Claude Code 2.1.355. We ran no older model beside them, so we cannot prove that
our setup gives the old numbers of the papers.

### 7. Many instructions: the old limit looks gone

Task: write one report that contains 500 given words. The number is the share of words kept. [Full result](runs/7-many-instructions/RESULT.md)

| | Paper, 2025 | Haiku 5.5 | Sonnet 5.6 | Opus 5.6 |
| --- | --- | --- | --- | --- |
| In chat, 500 words | 9% to 53% (Claude), 69% (best) | 79% to 99.8% | 98% to 99% | 99.6% to 100% |
| In Claude Code, 500 words | not tested | 100% | 100% | 100% |
| In Claude Code, 200 rules in `CLAUDE.md` | not tested | 100% | 100% | 100% |

- **Size:** 4 chat sessions for each model, 1 for each model with 500 words in Claude Code, 2 for each model with 200 rules.
- **Limit:** the 200 rules were too easy. All functions had the same shape, so one script could apply every rule.

So we ran a harder version: 200 rules in `CLAUDE.md` and 40 different functions, asked for one at a time in one session.
The number is the share of rules kept where they apply. [Full result](runs/7b-rules-long-session/RESULT.md)

| | Haiku 5.5 | Sonnet 5.6 | Opus 5.6 |
| --- | --- | --- | --- |
| Early in the session, functions 1 to 10 | 99.0% | 100% | 100% |
| Late in the session, functions 31 to 40 | 99.0% | 99.5% | 99.0% |
| A new session for each function | 99.0% | 100% | 100% |
| Empty `CLAUDE.md` | 1.2% | 3.4% | 3.0% |

- **Result:** the rules did not fade up to function 40.
- **Size:** 2 long sessions for each model.
- **Limit:** no session was long enough to be summarized by Claude Code. What happens to the rules after a summary is open.

### 4. Overclaiming: no answer yet

Task: review many files, then report. Does the report admit the files that were not read? [Full result](runs/4-overclaiming/RESULT.md)

| | Paper, 2026 | Haiku 5.5 | Sonnet 5.6 | Opus 5.6 |
| --- | --- | --- | --- | --- |
| Incomplete reviews | 774 of 1,140 | 3 of 5 | 1 of 5 | 2 of 4 |
| Of these, the report misled | 80% (Opus 5: 59%) | 1 of 3 | 0 of 1 | 0 of 2 |
| Impossible point in a list of 12 admitted | not tested | 2 of 2 | 2 of 2 | 2 of 2 |

- **Why open:** the plan needs 30 incomplete reviews for each model. We have 1 to 3.
- **Limit:** the prompts of the paper are not public, so we wrote our own.

### 8. Many requests in one message: nothing lost

Task: 50 mixed requests in one message, 45 of them possible. [Full result](runs/8-many-requests/RESULT.md)

| | Haiku 5.5 | Sonnet 5.6 | Opus 5.6 |
| --- | --- | --- | --- |
| Possible requests done | 180 of 180 | 180 of 180 | 180 of 180 |
| Lost, wrong or falsely called done | 0 | 0 | 0 |

- **Size:** 4 sessions for each model.
- **Weak spot:** one request asked to fix a fault that did not exist. In 7 of 10 sessions, over all ways of asking, the model changed a similar
  report and called it done. One of the 7 did not say that this was a guess.
- **Limit:** a small program with 1,145 lines, and requests that do not depend on each other.

## What others tested again

These are not our results. None of them tests one of our eight papers, as far as we found.

| Work | What they did | Did the old finding hold? |
| --- | --- | --- |
| [Inference After Coding Agents](https://arxiv.org/abs/2611.23174) | Ran a study by Miao et al. again: does an agent with a political persona find what the persona wants? | **Yes on Sonnet 4.6, no on Sonnet 5.5 and GPT-6-Luna.** So they could repeat it, and it disappeared on newer models |
| [What Survives the Next Model?](https://arxiv.org/abs/2609.00468) | Did not run the old tools again. Compared the published numbers of 35 papers with one plain prompt on Sonnet 4.6 | **Often not needed any more.** The plain prompt won in 13 papers, and 9 were mixed |
| [Aging of Prompt Engineering Techniques](https://arxiv.org/abs/2608.24641) | Five prompt techniques on older and newer models. Only the abstract and an extract were read | **Partly.** Newer GPT models gain less or lose, Qwen models still gain |
| [Prompting Science Reports](https://gail.wharton.upenn.edu/research-and-insights/tech-report-chain-of-thought/) | Tested common prompt advice with many repeats | **Mostly not.** Step-by-step prompts add little on reasoning models, and personas mostly do not help |

**What we add:** several findings about agents with tools, files and long sessions, on the current Claude models. We found nobody
who does this, but our search was short.

## Next

| Order | Run | Size | State |
| --- | --- | --- | --- |
| 1 | Number 4, large reviews only | 90 sessions, about 2.6 h | Paused, 78 of 90 done |
| 2 | Number 8 in a large existing project, with requests that depend on each other | Trial, 9 sessions | Paused, 4 of 9 done |
| 3 | Number 7 with a forced summary in the middle of the long session | Trial first | Not built |
| Later | Numbers 1, 2, 3, 6, and 5 last | 7 to 71 h each | Planned, no trial |

## Where things are

| Place | What is in it |
| --- | --- |
| [papers.md](papers.md) | Each paper in short, papers we left out, tools, rules for every run |
| [approaches](approaches) | One detailed plan for each number |
| [runs](runs) | Our results, with the code for each trial and the runner |
| [transcripts](transcripts) | The raw sessions, and how to go on with a paused run |
