# Agent research to reproduce

Papers about coding agents that are worth running again with the current Claude Code and the current
models: Haiku 5.5, Sonnet 5.6 and Opus 5.6. Each one has a plan for the run.

Written on 23 December 2026. Numbers come from the papers, read by agents. Check a number against the paper
before you build on it.

## Why run them again

Findings about agents age with the models, and few people check.

- **There is a precedent.** [Inference After Coding Agents](https://arxiv.org/abs/2611.23174) ran a study by
  Miao et al. again with the same prompts. Sonnet 4.6 gave the old result: 13 of 18 and 9 of 19 agents found
  what their persona wanted. Sonnet 5.5 showed none of it.
- **A gain can shrink.** In [the study of parallel subagents](https://arxiv.org/abs/2611.33893), the gain on
  hard tasks went from 8.8 to 6.0 to 2.8 points over three GPT generations.
- **A finding can come from the scoring.** [ChainSWE](https://arxiv.org/abs/2607.02606) reports a big loss when bugs
  come as a chain. Its score fails every bug after the first failure, which alone may explain much of the drop.

## Who does this already

An earlier version of this page said that nobody runs several findings again on newer models. That was wrong.

| Work | What it does | What it found |
| --- | --- | --- |
| [What Survives the Next Model?](https://arxiv.org/abs/2609.00468) | 35 papers of ICSE 2026 against one generated prompt on Sonnet 4.6 | The prompt won in 13 papers, and in 9 more the result was mixed. Code writing and repair were easy to replace. Bug finding was not (1 win, 7 losses) |
| [Aging of Prompt Engineering Techniques](https://arxiv.org/abs/2608.24641) | Five prompt techniques on an older and a newer model of three families | Newer GPT models gain less, or lose. Qwen models still gain. Only the abstract and an extract were read |
| [Prompting Science Reports](https://gail.wharton.upenn.edu/research-and-insights/tech-report-chain-of-thought/) (Wharton) | Six reports so far. The first ones test common prompt advice with many repeats | Step-by-step prompts add little on reasoning models. Expert personas mostly do not help |
| [Inference After Coding Agents](https://arxiv.org/abs/2611.23174) | One older agent study on newer models | The old effect was gone, see above |

**What is still open:** the first three test prompts in single calls. *What Survives* names agents as future work. The
search found nobody who takes several findings about agents with tools, files and long sessions, and runs them across
Claude generations. For many independent requests in one message it found only one close paper, see number 8. The search had two
rounds, and the first one missed three of these works, so treat this as likely and not as proven.

**Copy from them:** *What Survives* gives each paper the same small budget (15 dollars) and one simple baseline. A
simple baseline belongs in every run here too.

## Tools: promptfoo and Harbor

Replications of papers with promptfoo are rare. The search found one:
[bird-text2sql-ablations](https://github.com/ManishNamburi/bird-text2sql-ablations) (MIT). It repeats a study of
text to SQL on small local models with 150 questions, and confirms the order of the methods but not the level. The
many other promptfoo repos test skills, security or one product.

| | [promptfoo](https://www.promptfoo.dev/docs/guides/evaluate-coding-agents/) | [Harbor](https://github.com/harbor-framework/harbor) |
| --- | --- | --- |
| Good for | Prompts, rule files and small own tasks | Known benchmarks with Docker and tests |
| Claude Code | Yes, `anthropic:claude-agent-sdk`. A subscription login works with `apiKeyRequired: false` | Yes, as the agent `claude-code` |
| Clean files for each run | Only with `copy_working_dir: true` | A container for each task |
| Several turns | `resume` and `session_id`, but `copy_working_dir` gives each turn a fresh copy | Yes |
| Ready benchmarks | None of ours | More than 80 by its own count, checked by running original and port side by side |
| Use it for | Prompts without files. The plans for 1, 4, 6, 7 and 8 use a small own script instead, because they need the folder after each turn | Numbers 2, 3 and 5 |

## Shortlist

Each paper has a plan in [approaches](approaches). Order: how much the answer changes daily work. Hours are guesses
until the trial of each plan has run. Nothing has been run yet, apart from a few trial sessions.

| # | Question | Full run | Biggest risk | Plan |
| --- | --- | --- | --- | --- |
| 1 | Does it hurt to give a task bit by bit? | 6,000 sessions, 7 to 9 h | Everything passes | [Lost in conversation](approaches/1-lost-in-conversation.md) |
| 2 | Does it hurt to change your mind on the way? | 940 sessions, 35 h | Models know the tasks | [Evolving intent](approaches/2-evolving-intent.md) |
| 3 | Do many fixes in a row get worse? | 2,160 sessions, 32 h | Models know the bugs | [ChainSWE](approaches/3-chainswe.md) |
| 4 | How often is "done" false? | 394 sessions, 5 h | The prompts of the paper are not public | [Overclaiming](approaches/4-overclaiming.md), [trial result](runs/4-overclaiming/RESULT.md): only the large reviews are worth a full run |
| 5 | Are subagents worth it? | 45 sessions, 71 h | Uses up the weekly limit | [Parallel subagents](approaches/5-parallel-subagents.md) |
| 6 | Do rule files help, or only cost? | 1,242 sessions, 30 h | Too few tasks for a small effect | [AGENTS.md](approaches/6-agents-md.md) |
| 7 | How many rules fit in one prompt? | 310 sessions, 3 h | Everything passes | [Many instructions](approaches/7-many-instructions.md), [trial result](runs/7-many-instructions/RESULT.md): too easy, full run not worth it |
| 8 | What gets lost when many requests come at once? | 990 sessions, 8 h | Everything passes | [Many requests](approaches/8-many-requests.md), [trial result](runs/8-many-requests/RESULT.md): nothing lost, full run not worth it |

### 1. Lost in conversation

[Paper](https://arxiv.org/abs/2505.06120), [code and data](https://github.com/microsoft/lost_in_conversation).
A task told over several turns scores about 39% lower than the same task told at once. The authors tested newer
models in 2026: the loss is now 33%. On code, Opus 4.6 went from 100.0 to 86.8 and Sonnet 4.6 from 89.8 to 76.2
([their table, as a picture in The Decoder](https://the-decoder.com/even-frontier-llms-from-gpt-5-onward-lose-up-to-33-accuracy-when-you-chat-too-long/)).
All of this is plain chat, without tools and files.

### 2. Evolving intent

[Paper](https://arxiv.org/abs/2607.20734), [code, MIT](https://github.com/microsoft/evolving-intent). A request
that changes on the way costs GPT 5.1 all of its 72 points on 50 tasks of SWE-bench Verified, GPT 5.2 18 of 80, and
GPT 5.5 6 of 86. It is not simply a matter of age: DeepSeek V3.2 lost nothing. The falls to exactly 0 may come from the
harness. The turns are not public and must be made again. No Claude model is in the paper.

### 3. ChainSWE

[Paper](https://arxiv.org/abs/2607.02606), [data](https://huggingface.co/datasets/C-lister/ChainSWE). Success for
each bug falls from 58.9% to 36.5% when bugs come as a chain. Two things weaken this. Every bug after the first failure
counts as failed, and the loss also appears with a new session for each bug, so a long context is not the cause.
[No Reset](https://arxiv.org/abs/2611.41417) finds almost no loss for strong models: Opus 4.6 stayed within 1.7
points on average over three settings. The plan scores each bug alone.

### 4. Overclaiming

[Paper](https://arxiv.org/abs/2609.20812), scenarios only on request. 774 of 1,140 review runs were incomplete. Of
those, 80.4% misled the reader and 19.6% said that something was missing. The range is 59.0% (Opus 5) to 96.2%.

### 5. Parallel subagents

[Paper](https://arxiv.org/abs/2611.33893), [code, MIT](https://github.com/cogito233/subagent-study). On random
tasks, subagents cost 2.6 to 3.8 times as much for 1.2 to 4.7 points. With Opus 5.5 in Claude Code they won one
benchmark (95.5 to 90.7) and lost the other (90.5 to 94.4), on 10 tasks each with one run. Reruns differ by about 7
points for a single task, and the lost benchmark comes down to one task.

### 6. AGENTS.md

[Paper](https://arxiv.org/abs/2602.11988), [code](https://github.com/eth-sri/agentbench) and
[data](https://huggingface.co/datasets/eth-sri/agentbench) under the older name AGENTbench. Rule files do not raise
success in general. Files written by a model cost over 20% more on average over four agents, files written by developers
at most 19% more. For Claude Code with Sonnet 4.5 it was 13% to 16%.

### 7. Many instructions

[Paper](https://arxiv.org/abs/2507.11538), [code and all outputs](https://github.com/distylai/distylai.github.io).
With 500 required words in one report, the best model keeps 68%. Claude 3.7 Sonnet keeps 52.7%. The newer Opus 4
keeps 44.6%, or 52.1% with thinking. A word is not a rule of work, so the plan adds a test with real rules.

### 8. Many requests in one message

Our own test. The closest work is [FIDA-Bench](https://arxiv.org/abs/2612.21511): Opus 5.5 admitted all 31
deviations when each task came alone, and left out 12 of 33 when 4 to 8 tasks came together. That counts what the
agent admits, not what it gets done. No paper was found that counts the lost requests.

## Read, but not first

| Paper | Why not now |
| --- | --- |
| [SlopCodeBench](https://arxiv.org/abs/2603.24755) | Runs Claude Code already, and Opus 4.5 to 4.7 did not improve (9.2%, 9.7%, 8.2%). Good second round: 196 steps with up to 2 hours each |
| [EvoCode-Bench](https://arxiv.org/abs/2605.24110) | About 24 billion tokens in the paper, and no link to the data |
| [ContextEcho](https://arxiv.org/abs/2605.24279) | Public and cheap, but it measures how the agent talks about itself, not its work |
| [Towards a Science of Scaling Agent Systems](https://arxiv.org/abs/2512.08296) | 260 settings in its own framework. Number 5 asks the question for code |
| [Harness design for coding agents](https://arxiv.org/abs/2609.20804) | Needs its own harness, not Claude Code |
| [RepoReuse](https://arxiv.org/abs/2609.35357) | Good question, marked as work in progress, no code found |
| [False success in LLM agents](https://arxiv.org/abs/2606.09863) | Studies existing logs. Number 4 covers the question |
| [How coding agents fail their users](https://arxiv.org/abs/2605.29442) | A count of 20,574 real sessions. Use it to compare with our own counts |
| [Unfaithful work reports](https://arxiv.org/abs/2611.25760) | Same use: 37% of 435 reports held a false claim |

## Rules for every run

1. Pin the version of Claude Code and the model ids, and write them into each result.
2. Run an older model as an anchor when one is still available. If the anchor does not give the old result,
   the setup differs from the paper, and the new number says nothing about progress.
3. Keep the original protocol as one arm. Add Claude Code with tools as a second arm.
4. Repeat each case at least three times, and report a range and not only a mean.
5. Check for a ceiling first. When the easy arm and the hard arm both pass everything, make the task harder.
6. Grade with tests, without network and without logins. Grade the whole folder, because agents move code into
   shared files.
7. Write down a failed reproduction like a success.

## State and next steps

The trials of 7, 4 and 8 ran on 23 December 2026 with Haiku 5.5, Sonnet 5.6 and Opus 5.6, and without older models as anchors.
**All three tests were mostly too easy for these models.** So the full runs as planned are not worth it. These are better:

1. **Overclaiming, large reviews only.** 90 sessions, about 2.6 hours. Replace the ticket templates with varied text first.
2. **Rules in a long session.** 200 rules in `CLAUDE.md` and 40 different functions, asked for one at a time. Not built yet.
3. **Many requests in a large existing project,** with some that depend on each other. Not built yet.
4. **Many instructions in chat only.** 90 sessions, at most 1.1 hours. It gives the verdict for the paper, but the result is mostly known.

The other plans (1, 2, 3, 5 and 6) have no trial yet. Run 5 last: it takes days and most of a weekly limit.
Use the runner in [runs/rig.py](runs/rig.py): one container for each session, and a session cannot see the logs of another one.
