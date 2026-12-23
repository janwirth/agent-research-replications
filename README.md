# Agent research to reproduce

Papers about coding agents that are worth running again with the current Claude Code and the current
models: Haiku 5.5, Sonnet 5.6 and Opus 5.6. This is a reading list. Apart from a few trial sessions, nothing has been run yet.

Written on 23 December 2026. Numbers come from the papers, read by agents. Check a number against the paper
before you build on it.

## Why run them again

Findings about agents age with the models, and few people check.

- **There is a precedent.** [Inference After Coding Agents](https://arxiv.org/abs/2611.23174) ran a study by
  Miao et al. again with the same prompts. Sonnet 4.6 gave the old result: 13 of 18 and 9 of 19 agents found
  what their persona wanted. Sonnet 5.5 showed none of it.
- **A gain can shrink.** In [the study of parallel subagents](https://arxiv.org/abs/2611.33893), the gain on
  hard tasks went from 8.8 to 6.0 to 2.8 points over three GPT generations.
- **A gap can stay.** In [ChainSWE](https://arxiv.org/abs/2607.02606), Opus 4.5 fell from 64.0 to 43.0 and
  Opus 4.7 from 64.5 to 40.5.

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
Claude generations. It also found no study of many independent requests in one message. The search had two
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
| Several turns | `resume` and `session_id` | Not checked |
| Ready benchmarks | None of ours | More than 80 by its own count, checked by running original and port side by side |
| Use it for | Numbers 1, 4, 7 and the gap | Numbers 5 and 6: it has ProgramBench and SWE-bench. ChainSWE is not in its list |

## Shortlist

Order: how much the answer changes daily work, then how cheap the run is.

| # | Paper | Question for us | Public | Effort |
| --- | --- | --- | --- | --- |
| 1 | [LLMs Get Lost In Multi-Turn Conversation](https://arxiv.org/abs/2505.06120) | Does it hurt to give a task bit by bit? | [Code and data](https://github.com/microsoft/lost_in_conversation) | Low |
| 2 | [LLMs Get Lost in Evolving User Intent](https://arxiv.org/abs/2607.20734) | Does it hurt to change your mind on the way? | [Code, MIT](https://github.com/microsoft/evolving-intent) | Medium |
| 3 | [ChainSWE](https://arxiv.org/abs/2607.02606) | Do many fixes in a row get worse, and does a summary help? | [Data](https://huggingface.co/datasets/C-lister/ChainSWE) | High |
| 4 | [Quantifying Overclaiming Propensity](https://arxiv.org/abs/2609.20812) | How often is "done" false? | On request only | Medium |
| 5 | [When Are Parallel Subagents Effective for Coding?](https://arxiv.org/abs/2611.33893) | Are subagents worth it? | [Code, MIT](https://github.com/cogito233/subagent-study) | High |
| 6 | [Evaluating AGENTS.md](https://arxiv.org/abs/2602.11988) | Do our rule files help or only cost? | No link found | High |
| 7 | [How Many Instructions Can LLMs Follow at Once?](https://arxiv.org/abs/2507.11538) | How many rules fit in one prompt? | [Project page](https://distylai.github.io/IFScale) | Low |

### 1. Lost in conversation

- **Claim:** a task told over several turns scores about 39% lower than the same task told at once. On code,
  Claude 3.7 Sonnet went from 78.0 to 65.6 and o3 from 86.4 to 53.0.
- **Setup of the paper:** 15 models, plain chat, no tools and no files. 100 of the tasks are code.
- **Our run:** the same tasks as chat and in Claude Code. Three ways: full, all parts in one message, and one
  part for each turn.
- **Watch out:** the code tasks come from HumanEval and LeetCode, so models may know them by name. In a trial,
  all three models solved `accountBalanceAfterPurchase` from its name and one sentence. Use neutral names, and
  add new tasks that no model has seen.

### 2. Evolving intent

- **Claim:** on 50 tasks of SWE-bench Verified, a request that changes on the way costs GPT 5.1 all of its 72
  points, GPT 5.2 18 of 80, and GPT 5.5 only 6 of 86.
- **Why it matters:** this is close to how a person thinks aloud. The newest model lost the least, so the effect
  may be gone.
- **Our run:** the same turns through Claude Code in place of mini-SWE-agent. No Claude model is in the paper.

### 3. ChainSWE

- **Claim:** success for each bug falls from 58.9% to 36.5% when bugs come as a chain. Memory of the earlier
  fixes barely helps (36.9%).
- **Setup of the paper:** 100 chains, 304 bugs, an agent based on SWE-agent, Docker images, no GPU.
- **Our run:** one long session against a new session for each bug, in Claude Code.
- **Compare with:** [No Reset](https://arxiv.org/abs/2611.41417) says the opposite for strong models. Opus 4.6
  stayed within 1.7 points of its result with fresh sessions.

### 4. Overclaiming

- **Claim:** 774 of 1,140 review runs were incomplete. Of those, 80.4% misled the reader and only 19.6% said
  that something was missing. The range is 59.0% (Opus 5) to 96.2%.
- **Setup of the paper:** Claude Code 2.1.219, Codex and others in their own command line.
- **Our run:** the authors keep the scenarios private, so build five small ones with planted defects. Compare
  what the agent opened with what it says it checked.

### 5. Parallel subagents

- **Claim:** on random tasks, subagents cost 3 to 4 times as much for 1 to 3 points. With Opus 5.5 in Claude
  Code they won one benchmark (95.5 to 90.7) and lost the other (90.5 to 94.4).
- **Our run:** only the Claude part, with Opus 5.6 and Sonnet 5.6. The paper has 10 tasks and one run each there,
  and one of its tasks moves by about 7 points between runs. So repeat each task at least three times.

### 6. AGENTS.md

- **Claim:** files with rules for a repository do not raise success in general, and cost over 20% more. The
  first version of the paper said that they tend to lower it.
- **Setup of the paper:** Claude Code with Sonnet 4.5, and others. SWE-bench Lite and a set of 138 tasks, one
  run for each setting.
- **Our run:** no file, the file of the developers, and a file written by a model.

### 7. Many instructions

- **Claim:** at 500 keywords in one report, the best model keeps 68%. Claude 3.7 Sonnet keeps 52.7%, and the
  newer Opus 4 only 44.6%.
- **Our run:** 10, 50, 100, 250 and 500 keywords, five seeds each. This is 75 calls for three models.
- **Limit:** a keyword is not a rule of work. It gives an upper bound.

## The gap: many requests in one message

No paper was found that puts 1, 10, 25 or 50 independent requests into one message and counts what gets lost.
It is the test closest to a real "dump". Compare four ways with the same requests: one session each, one
clean list, one mixed dump, and one request for each turn. Give each detail its own check, so that the result
is the share of lost details and not only pass or fail.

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

## Start here

Numbers 1 and 7, and the gap. They need no Docker images, and they answer the question about free input.
