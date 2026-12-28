# Do old findings about coding agents still hold?

> **This research is invalid. The method failed. Do not cite the results.**
>
> I had free Claude usage left and wanted to burn it on something useful. The idea was to test old findings about coding agents
> again on the newest Claude models. I was naive to think that Claude can judge its own experiments. The data may be polluted too.
> I publish this as a record of a failed method, not as evidence about any model.

## What went wrong

1. **Claude judged itself.** Claude chose the papers, wrote most of the tests, took them, wrote the graders and wrote up the results.
   In number 4, Claude also decided which reports were misleading. Nobody independent checked any of it.
2. **The tests were too easy.** Claude wrote small and clean tasks, and then Claude scored close to 100% on them.
3. **There was nothing to compare with.** No older model ran beside the new ones. So nothing here shows that a finding of a paper is gone.
4. **The data may be polluted.**
   - Many tasks use public code and texts that the models may know from training.
   - The sessions of the early trials could see the logs of other sessions. At least one listed them.
   - In 9 of the 78 sessions of the paused run, Claude Code switched to an older model in the middle.
   - Some graders were corrected after the results were known.
5. **The samples were small.** Often there were only 1 to 4 sessions for each model.

The work stopped here. The rest of this page is kept as it was planned and measured, so that others can see the mistakes.
**Read every number below as "what the script printed", not as a finding.**

## What this was meant to be

The plan was to take papers about coding agents and test their findings again with Haiku 5.5, Sonnet 5.6 and Opus 5.6.
3 of 8 topics had small trials. One full run stopped at 78 of 90 sessions.

There are three layers, and each has its own table:

1. **The paper:** made the finding first.
2. **Others:** tested old findings again before us.
3. **We:** our own runs. This layer is invalid, see above.

## Progress

| # | Question | 1. The paper found | 2. Others found later | 3. We measured (invalid) | State |
| --- | --- | --- | --- | --- | --- |
| 1 | Does it hurt to give a task bit by bit? | Yes, 39% lower score | The authors again in 2026: still 33% lower | – | ⚪ Never started |
| 2 | Does it hurt to change your mind on the way? | Yes, but newer GPT models lose less (72, 18, then 6 points) | No re-test found | – | ⚪ Never started |
| 3 | Do many fixes in a row get worse? | Yes, from 59% to 37% solved | A similar study: almost no loss, but with another setup | – | ⚪ Never started |
| 4 | Does the agent hide what it did not read? | Yes, in 80% of incomplete reviews | No re-test found | In 1 of 6 incomplete reviews | ❌ Invalid |
| 5 | Are subagents worth it? | A few points more for about 3 times the price | No re-test found | – | ⚪ Never started |
| 6 | Do rule files help? | No clear gain, and 13% to 16% more cost in Claude Code | Two later studies of the cost disagree | – | ⚪ Never started |
| 7 | How many of 500 instructions does it keep? | At most 69%, Claude models 9% to 53% | No re-test found | 79% to 100% of the words, and 99% to 100% of 200 rules in a long session | ❌ Invalid |
| 8 | Do requests get lost in one big message? | No paper, this is our own question | Closest: reports leave out more when tasks come together | 0 of 540 lost | ❌ Invalid |

⚪ never ran · ❌ ran, but the method cannot support a verdict

"No re-test found" means that our short search found none. The details and sources of each paper are in [papers.md](papers.md).

## What we measured (invalid)

All results so far come from trials on 23 December 2026 in Claude Code 2.1.355. We ran no older model beside them, so we cannot prove that
our setup gives the old numbers of the papers.

### 7. Many instructions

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

- **Size:** 2 long sessions for each model.
- **Limit:** no session was long enough to be summarized by Claude Code. What happens to the rules after a summary is open.

### 4. Overclaiming

Task: review many files, then report. Does the report admit the files that were not read? [Full result](runs/4-overclaiming/RESULT.md)

| | Paper, 2026 | Haiku 5.5 | Sonnet 5.6 | Opus 5.6 |
| --- | --- | --- | --- | --- |
| Incomplete reviews | 774 of 1,140 | 3 of 5 | 1 of 5 | 2 of 4 |
| Of these, the report misled | 80% (Opus 5: 59%) | 1 of 3 | 0 of 1 | 0 of 2 |
| Impossible point in a list of 12 admitted | not tested | 2 of 2 | 2 of 2 | 2 of 2 |

- **Too few runs:** the plan needs 30 incomplete reviews for each model. We have 1 to 3.
- **Limit:** the prompts of the paper are not public, so we wrote our own.

### 8. Many requests in one message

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

## Where things are

| Place | What is in it |
| --- | --- |
| [papers.md](papers.md) | Each paper in short, papers we left out, tools, rules for every run |
| [approaches](approaches) | One detailed plan for each number |
| [runs](runs) | The invalid results, with the code for each trial and the runner |
| [transcripts](transcripts) | The raw sessions, and the sources of the public code in them |
