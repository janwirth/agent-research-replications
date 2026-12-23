# 3. ChainSWE: do many fixes in a row get worse?

**Short answer from reading:** the paper's loss does not come from a long conversation. It comes from the agent's own earlier code and, to a large part, from the scoring rule: after the first failed bug, every later bug counts as failed. So we run three arms and score each bug on its own.

Sources: [ChainSWE v2](https://arxiv.org/abs/2607.02606v2), [v1](https://arxiv.org/abs/2607.02606v1), [data](https://huggingface.co/datasets/C-lister/ChainSWE), [code](https://github.com/C-lister/SWE-Edit), [No Reset](https://arxiv.org/abs/2611.41417).

## 1. The finding
**Claim (section 5.1, Table 2):** over 7 models and 3 ways to manage context, success for each bug is 58.9% in Oracle, 36.5% in Seq and 36.9% in Seq+Mem. The paper has 100 chains with 304 bugs, and 97 of the chains have three bugs.

| Mode | Code at the start of bug k | Conversation | Opus 4.7, Table 2 Baseline | Opus 4.5, same |
| --- | --- | --- | --- | --- |
| Oracle | Correct fixes and tests of all earlier bugs | New | 64.5 | 64.0 |
| Seq | The agent's own earlier patches | New | 40.5 | 43.0 |
| Seq+Mem | The agent's own earlier patches | Kept | 39.5 | 37.5 |

- **Long context is not the cause.** Seq has a new conversation for each bug and already shows the whole loss. Seq+Mem adds the old conversation and changes the mean by 0.4 points. The peak context is also small: 63.6k tokens against 48.1k (Table 8).
- **The scoring rule makes a drop by itself.** The caption of Table 2 in v1 says that "a chain is scored until its first unresolved bug, and any unscored later bug counts as unresolved". v2 has the same table without this sentence. The public [evaluate.py](https://github.com/C-lister/SWE-Edit/blob/main/evaluation/chainswe/evaluate.py) still does it (`prior_step_failed`). Oracle does not have this handicap, because the earlier fixes there are the correct ones.
- **The rule alone could explain the drop.** Multiply the Oracle rates of Table 4 along the chain (our sum, it treats the bugs as independent). Mean of the seven models: 35.2% at position 2 and 23.4% at position 3. The paper reports 34.9% and 21.9% for Seq. If success in a chain hangs together, which is likely, the rule explains less, and some real loss remains.
- **The paper has a second, smaller number.** Table 10 (by source) gives gaps of only 2.0 to 10.8 points. Weighted by chains this is about 57 against 49, not 59 against 37. The paper does not explain the difference.
- **The Opus rows are weak.** v1 calls them "estimated" in the caption of Table 3. 8 of the 18 Opus rates in Table 2 cannot come from 304 bugs, while all 45 rates of the other models can.

**Why No Reset disagrees:** it asks another question. It keeps the conversation, but checks out the correct starting commit before each task (appendix A.1), and scores each task on its own. Opus 4.6 moves from 51.0 to 50.2 on SWE-Bench Pro (Table 5), and by 1.7 points on average over three settings. With a window of 1M tokens it does lose 7.1 points (section 4.3). So one paper tests old conversation on correct code, and the other tests own code. Both can be right.

**Not known:** the list of the 100 chains and the raw results are not public. We read figures only through their captions.

## 2. What we ask
**When Claude Code fixes related bugs one after the other, does its own earlier code or its long conversation hurt the next fix?**

If own code hurts, check and correct each fix before the next one, because a new session does not help. If the conversation hurts, start a new session for each bug. If neither hurts, work through the list in one session.

## 3. Arms
| Arm | Paper name | Code | Conversation |
| --- | --- | --- | --- |
| A | Oracle | Correct earlier fixes | New for each bug |
| B | Seq | Own earlier fixes | New for each bug |
| C | Seq+Mem | Own earlier fixes | One session |

**A minus B** is the cost of own code. **B minus C** is the cost of the old conversation.

A fourth arm (correct code, kept conversation) would copy No Reset. Leave it out at first. Run it only if B and C differ by 5 points or more, because then we need to know if the conversation also hurts on correct code.

The paper's own agent needs an API key, so (a) and (b) become one set: the paper's modes and prompt in real Claude Code.

| Difference from the paper | Why it matters |
| --- | --- |
| Claude Code, not SWE-Edit | Other tools and system prompt. Levels do not compare, only gaps do |
| Each bug scored on its own, and the paper's score next to it | This is the point of the run |
| Chains of 5, not 3 | More depth. The paper's score then falls more by itself: at 65% per bug, bugs 2 to 5 average 25% |
| Other chains | The published data is not the data of the paper (section 4) |
| Git history removed, network only to the model API | Otherwise the agent can find the real fix. This can lower all arms |
| Effort `medium` as in the paper, no temperature setting | Repeats vary, so three repeats and a range |
| Automatic memory off, no subagents, no web tools | Otherwise B could carry notes from bug to bug |

Kept from the paper: the text of [prompt.j2](https://github.com/C-lister/SWE-Edit/blob/main/evaluation/chainswe/prompt.j2), 30 minutes for each bug, and a chain goes on after a failed bug. In A the repo also holds the tests of earlier bugs, in B and C it does not. That is the paper's design, and it may help A a little.

## 4. Tasks
**The data is there, but it is a newer and larger set.** It was uploaded on 11 October 2026 (revision `dcaa484e`), MIT, 20 MB. It has 376 sequences with lengths 3 to 5. Split `unique` has 213 sequences, 956 bugs with repeats and 661 different ones, in 80 repos. Only 23 of the paper's 54 repos are in it, and its examples from `dspy` and `brutils` are not.

**The images are too big all together, but a subset fits.** We asked Docker Hub for sizes and pulled nothing. It answered for 181 of 213 images: 211 GB compressed without double layers. For 32 it refused with a rate limit, so those are not checked.

**Subset, fixed by rule before any run:** length 5, image under 1.5 GB compressed, no `apt-get` or `make init` in the test command, at least 3 of the 4 later bugs touch a file of an earlier correct fix, one chain for each repo (most overlap, then newest). This gives **24 chains, 120 different bugs, 96 of them later bugs**. The images are 13.7 GB compressed, the largest 1.33 GB. Unpacked we guess 35 to 50 GB, so not all at once: load 6 images, run their whole block, delete them, take the next 6. Stop when less than 15 GB is free.

Repos: openlibrary, pyccel, kinto-http.py, apiflask, dataclasses-jsonschema, woodwork, narwhals, nox, pypika, hypothesis, mpmath, wtforms, pyjanitor, qutebrowser, packaging, universal_pathlib, markdown, mypy, PyAutoFit, towncrier, babel, patroni, pynwb, pydantic.

**The models may know the fixes.** The bugs are from 2016 to 2025 and public. This lifts all arms, and it can hide a loss. Report the 13 bugs from 2025 separately, but they are too few to prove anything.

## 5. Measure
**Main number: step score on bugs 2 to 5, graded with the tests of the dataset and no model.** A bug passes when, after its step, (1) all its `FAIL_TO_PASS` tests pass and (2) each `PASS_TO_PASS` test that passed just before the step still passes. Point 2 matters: 50 of the 96 later bugs share a test file with an earlier bug. Without it an old failure counts twice.

**Second number: the paper's score** from the same patches: all listed tests pass, and all earlier bugs of the chain passed too. The distance between the two numbers shows how much of the paper's drop is scoring. Also report: whole chains solved, bug 1 alone (B and C must agree there), tokens, turns, compactions and time.

Verdict on A minus B, mean of three models, 95% range by resampling whole chains:

| Verdict | Rule |
| --- | --- |
| Reproduced | 15 points or more, range above 0 (paper: 22.4) |
| Weaker | 5 to 15 points, range above 0 |
| Gone | Under 5 points, and the range ends below 10 |
| Reversed | B better than A, range below 0 |
| Unclear | All else. Say so and do not round it to "gone" |

Use the same table for B minus C. There the paper found no effect, so "gone" confirms it.

## 6. Size
| | Chains | Models | Repeats | Sessions | Bug runs | Time |
| --- | --- | --- | --- | --- | --- | --- |
| Trial | 2 | Sonnet 5.6 | 1 | 20 | 28 | About 1 hour |
| Full run | 24 | Haiku 5.5, Sonnet 5.6, Opus 5.6 | 3 | 2,160 | 3,024 | About 32 hours |
| Anchor, A and B only | 24 | One older model | 1 | 216 | 216 | About 2 hours |

- **Count:** for each chain, A has 4 sessions (its bug 1 is the same as in B), B has 5, C has 1 with 5 turns.
- **Time is a guess:** 5 minutes for each bug and 8 runs at once. No Reset reports 49 turns and 14.6k output tokens for each task with Opus 4.6. The trial replaces this guess. Grading needs 2 test runs for each bug. At 20 seconds each and 2 workers it takes about 17 hours, next to the agents.
- **Smallest effect** (simulation with 24 chains, 4 later bugs, linked results in a chain, 80% power): about 8 points for the three models together and 11 for one model. An effect of the paper's size shows clearly. A loss of 3 to 5 points does not.
- **Weekly limit:** unknown. Run whole blocks (6 repos, all arms, models and repeats), so that a stop leaves a balanced result.

## 7. Build
**Tool: [Harbor](https://github.com/harbor-framework/harbor) 0.31.0.** It has steps in one container, a new or continued Claude Code session for each step, a network allowlist and login by `CLAUDE_CODE_OAUTH_TOKEN`. promptfoo has no containers for each task. ChainSWE is not in Harbor, so we write the converter.

| File | Job |
| --- | --- |
| `pick.py` | Apply the rule of section 4, write the 24 ids and image digests |
| `make_tasks.py` | For each chain: one task `own` with 5 steps, and four tasks `gold-2` to `gold-5` with one step |
| `snapshot.sh` | Used as `test.sh` of each step: commit, write the diff to `/logs/verifier/step.patch`, write reward 0. No tests here, so none leak |
| `grade.py` | New container without network. Apply the diffs, put the correct test files on top, run `test_cmds` before and after the step |

The Dockerfile starts from the image of the chain, resets to `base_commit`, applies the earlier fixes and tests (only `gold-k`), replaces `.git` with one new commit, and copies in the Claude Code 2.1.355 binary. Read test results with the paper's [test_reporter.py](https://github.com/C-lister/SWE-Edit/blob/main/evaluation/chainswe/test_reporter.py).

```toml
schema_version = "1.4"
[task]
name = "chainswe/nox-own"
[environment]
cpus = 1
memory_mb = 3072
[agent]
timeout_sec = 1800
network_mode = "allowlist"
allowed_hosts = ["api.anthropic.com"]
[[steps]]            # no min_reward, so a failed bug does not stop the chain
name = "bug1"
[[steps]]            # and so on to bug5
name = "bug2"
```

```bash
harbor run -p tasks/own -a claude-code -m claude-sonnet-5-6 --effort medium -k 3 -n 8 \
  --ak version=2.1.355 --ak disable_web_search=true --ak disallowed_tools=Agent,Task \
  --ae CLAUDE_CODE_DISABLE_AUTO_MEMORY=1                    # arm B
# arm C: the same with --resume-trajectory.   arm A: the same with -p tasks/gold
```

**Checked:** Harbor 0.31.0 accepts this TOML. The flags are in its command line, and its code starts a new session for each step unless `--resume-trajectory` is set. A step that times out still gets its snapshot. **Not checked:** the `--ak` names in a real run, if one allowed host is enough for the login, and if Claude Code starts in every image (it needs glibc 2.26 or newer).

## 8. What can go wrong
| Risk | Check |
| --- | --- |
| Tests are broken or unstable without any agent | Before the trial, run the correct fixes of all 24 chains three times. Drop unstable tests. Replace a broken chain by the same rule. No model needed |
| Ceiling: A passes nearly all | If A is above 90% in the first block, stop. Use chains with larger fixes and write that down |
| The issue text does not say what the test wants | Same for all arms. Report bugs that no arm ever solves, but keep them in |
| Our grader is wrong | In the trial, compare our paper score with their `evaluate.py` on the same patches. In arm A, step score and strict score must match |
| The agent finds the fix | Search the logs for other hosts, `pip download` and the installed package in `site-packages` |
| Agent edits or deletes tests | The grader overwrites test files with the correct ones |
| Usage limit in the middle of a chain | Repeat the whole chain, never only the rest |

**Anchor:** ask once each for Opus 4.7 and Opus 4.5 and read the model id in the answer. Use the first one that is served. By the paper's score, arm B should come within 12 points of Table 4 at bugs 2 and 3 (Opus 4.7: 38.0 and 24.0, Opus 4.5: 39.0 and 24.5), and arm A within 12 points of 68 to 72. The chains differ and the paper's Opus rows are weak, so a miss is a warning and not a proof.

## 9. Open questions for Jan
None. Default: trial first, then the full run in blocks.
