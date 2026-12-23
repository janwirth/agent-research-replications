# 5. When are parallel subagents worth it?

Paper: [When Are Parallel Subagents Effective for Coding?](https://arxiv.org/html/2611.33893) (2611.33893v1). [Code, MIT](https://github.com/cogito233/subagent-study), [data](https://huggingface.co/datasets/cogito233/subagent-study-data). Plan written on 23 December 2026. Nothing has been run.

## 1. The finding
**Subagents add a few points at several times the price, and the gain sits in hard tasks.**

| Where in the paper | Single | Multi | Price of Multi |
| --- | --- | --- | --- |
| GPT-5.6 Sol, 30 random ProgramBench tasks (Table 3) | 76.2 | 77.4 | 3.2x |
| GPT-5.6 Sol, 30 random NL2Repo tasks (Table 3) | 67.7 | 70.6 | 3.8x |
| GPT-6.1 Sol, the same ProgramBench tasks (Table 4) | 79.5 | 84.2 | 2.6x |
| **Opus 5.5 in Claude Code, 10 ProgramBench tasks (Table 18)** | 90.7 | 95.5 | 3.1x |
| **Opus 5.5 in Claude Code, 10 NL2Repo tasks (Table 18)** | 94.4 | 90.5 | 1.4x |

The two Claude means hide what happened (section 6 and Appendix F.1):
- **ProgramBench:** the whole gain comes from three hard tasks: delta 63.4 to 80.7 (Multi was cut off after about 2 hours, so this is a lower bound), solar 72.9 to 85.5, lightningcss 76.6 to 95.2. That is 16.2 points on average, at 2.6 to 5.2 times the price. The other seven stay within 2 points, and Single has 97 or more on each of them.
- **NL2Repo:** the whole loss comes from one task, python-pathspec (98.3 to 54.6). The hidden tests import helpers that the agent has to guess. Without it the result is 94.0 to 94.5.

**Exact setup of the Claude part:** Claude Code 2.1.283, effort high, one run per cell, end when the agent says it is done, cap of 4 hours. Single gets only the task text. Multi gets one more sentence after it ([file](https://github.com/cogito233/subagent-study/blob/HEAD/prompts/claude_code/claude-native-subagent-request-v0.1.j2)):

> Delegate independent parts of this task to Claude Code's native subagents when useful; you decide how many to start, how to divide the work, and how to integrate and verify their contributions.

**Not settled:** the paper says "Claude Code's Task subagents" (Table 2) where the file says "native subagents". Neither says how Single was kept from delegating. The raw Claude runs (929 MB) were not downloaded.

## 2. What we ask
**Does Opus 5.6 still gain on big hard tasks when it may use subagents, and is that more than one more session gives?**

| Answer | What changes in daily work |
| --- | --- |
| Gain stays, and beats the same tokens spent on one more session | Ask for subagents on big hard builds |
| Gain stays, but a second session gives as much | Start a fresh session. Use subagents only to save time |
| Gain is gone | Do not ask for subagents to get quality |
| Separate work gets done much faster at the same score (part B) | Use subagents when the parts do not touch each other |

## 3. Arms
**Part A, close to the paper** (one big task that does not split by itself):

1. **Single:** task text only, the Agent tool denied.
2. **Multi:** task text and the sentence above, at most 20 subagents at once.
3. **Again:** the simple baseline, one more session in place of subagents. A new session gets the final files of a Single run and this text: "An earlier attempt is in /previous. Continue from it. Compare it with ./executable on new inputs and fix every difference." It ends by itself, with the same cap of 4 hours. Matching the full price of Multi is not practical: at the rate of Single, delta alone would need about 17 more hours. The paper has a similar arm for Codex, but did not run it on Claude Code (section 6).

**Part B, daily use** (work that splits cleanly): one message asks for four unrelated libraries in four folders. Arms Single and Multi. This is our own test and not a reproduction. The trial adds a third arm, the plain text with the Agent tool allowed, because that is the normal state of Claude Code. If the model starts no subagent there, the arm is dropped.

| Difference from the paper | Why it matters |
| --- | --- |
| Claude Code 2.1.355, not 2.1.283 | Subagents now start in the background by default, and [64 may run at once](https://code.claude.com/docs/en/env-vars). We set 20, the limit that the paper gives for Codex |
| Three chosen tasks, not ten random ones | It tests "is the big gain still there", not "what is the gain on average" |
| Three repeats, not one | One run says little, see section 6 |
| Harbor's port of ProgramBench | The number of active tests is the same (delta 949, lightningcss 2,828), but the handling of hanging tests differs |
| No temperature setting in Claude Code | Same as in the paper. Only repeats show the noise |

## 4. Tasks
**Part A: delta, solar and lightningcss from ProgramBench.** They are the only tasks of the ten with a gap on Opus 5.5. In a [check of the Harbor port](https://huggingface.co/datasets/HuggingFaceSwarms/ProgramBench) the original programs pass 98.9%, 99.9% and 100%. ProgramBench is in Harbor as [adapters/programbench](https://github.com/harbor-framework/harbor/tree/main/adapters/programbench).

**Part B: boltons, deepdiff, deslib and jinja from NL2Repo.** It is public: [specifications and test commands](https://github.com/multimodal-art-projection/NL2RepoBench), and one image with the tests for each library on ghcr.io. It is not in Harbor, and the repo has no license file, so do not publish its files. GPT-5.6 Sol scored 49.9 to 75.2 on these four (Table 20). No Opus number is known.

**Disk (42 GB free):** the images of part A are 1.26, 1.00 and 1.69 GB compressed, those of part B 0.41, 0.53, 0.65 and 0.24 GB. Unpacked this is about 17 GB together (a guess at three times the size). Run one part, delete its images, then run the other. Stop below 15 GB free. All 30 random tasks would need about 45 GB compressed and do not fit at once.

**Do the models know them?** Yes, all seven are well-known open source. Both arms profit alike, so the gap stays readable, but the level says nothing about new code. Agents get no network except the model API, so they cannot download the original.

**Would an own set be better and cheaper?** Cheaper, but not better. In our rig one session wrote 100 small invented functions in 43 to 47 seconds. At that size subagents can only lose. An own set needs hours of work per task and a trusted grader, which is what these benchmarks already have. Four libraries in one message give the clean split for the price of a short script. Build an own set only if part B hits the ceiling and its times say nothing.

## 5. Measure
**Main number, part A:** share of active hidden tests passed at the end, Multi minus Single, mean over the three tasks. No model grades.

| Verdict | Rule (95% range from the spread of repeats inside each task) |
| --- | --- |
| Reproduced | Range above 0, mean gain 10 points or more |
| Weaker | Range above 0, mean gain under 10 |
| Gone | Range includes 0, upper end under 10 |
| Reversed | Range below 0 |
| Open | Anything else. Report it as open |

**Equal cost.** A subscription shows no bill, but every message in the session files has its token counts and its time. So:
- Add up all messages of the main agent and of the files under `subagents/`, each message id once.
- Turn tokens into dollars at list price. This only gives the four kinds of token a common weight. Opus 5.6 costs [4 dollars in, 20 out, 5 for a cache write and 0.20 for a cache read](https://platform.claude.com/docs/en/about-claude/pricing) per million.
- The paper counted cache reads at 0.1 of the input price. The list now says 0.05. Report both, and compare with the paper only on 0.1.
- Compare at two prices: the Multi snapshot that has cost as much as Single, and the one that has cost as much as Single plus Again. A lead of Multi at the second price, with a range above 0, means that subagents beat plain extra work.
- Also note the weekly limit in percent before and after each block. This is the price that we really pay.

**Equal time.** Save the work folder every 10 minutes. Grade the Multi snapshot nearest to the end time of Single. Snapshots without a build score 0, as in the paper.

**Part B:** minutes to the end and list price, Multi divided by Single, and the mean score of the four libraries. "Saves time" means a ratio of 0.67 or less with a score at most 3 points lower.

**Always report** the number of subagents. A Multi run without any stays in the main number, and the text says how many there were.

## 6. Size
**How much a rerun moves:** two Single runs of one task differ by 7.1 points on average, over 30 tasks with GPT-5.6 Sol (Appendix C). For a normal spread this is a standard deviation of 7.1 / 1.13 = 6.3 per run. Three Opus 5.5 runs on delta (4 hours each) scored 58.8, 70.3 and 70.4, a deviation of 6.7, so 6.3 fits Claude too. The real spread has a long tail (the median is 2.6), so these sums are rough.

**Tasks needed to see 5 points** (80% chance, 5% error): tasks = (2 x 6.3² / repeats + v²) / (5 / 2.8)². Here v says how much the true gain differs between tasks. Opus 5.5 showed a spread of 8.1 over ten tasks, noise included, so v is 8 at most.

| v | 1 repeat | 2 repeats | 3 repeats |
| --- | --- | --- | --- |
| 0 (or a claim about these tasks only) | 25 tasks | 13 | 9 |
| 5 | 33 | 21 | 17 |
| 8 | 45 | 33 | 29 |

So 5 points need at least 50 long runs per model. For a claim about tasks in general, more tasks help more than more repeats: 33 tasks once are 66 runs, 17 tasks three times are 102. **We do not chase 5 points.** Three tasks with three repeats show a gap of about 9 points, and the paper's gap there is 16.2.

| Run | Cases x arms x models x repeats | Sessions | Hours, two at a time |
| --- | --- | --- | --- |
| Trial A | delta x 2 x Opus 5.6 x 1 | 2 | 4 |
| Trial B | 1 bundle x 3 x 3 models x 1 | 9 | 8 |
| Full A | 3 x 3 x Opus 5.6 x 3 | 27 | 57 |
| Full B | 1 bundle x 2 x 3 models x 3 | 18 | 14 |
| **Full, A and B** | | **45** | **71** |

- **Hours A:** Opus 5.5 took 4, 3 and 4 hours as Single. Multi counts with the cap of 4 hours, Again too. This is 105 hours of runs, half of that side by side, and 4 for grading.
- **Hours B:** GPT-5.6 Sol needed 26 to 43 minutes for each library, so about 2 hours for four, and 1 hour assumed for Multi.
- **Effect B:** repeats on these four libraries differ by 1 to 3 points (Table 20), so 3 points are visible per model.
- **Weekly limit:** part A is worth about 2,800 dollars at the paper's prices, and the trial pair on delta about 344. So full A uses about 8 times the share of the weekly limit that trial A used. Do this sum before the full run.
- **Anchor:** ask once whether the login still serves `claude-opus-5-5`. If yes, add the three tasks x Single and Multi x 1 (6 sessions, 12 hours). They should show a clear gain. If not, a missing gain may come from the setup, and the text must say so.
- **Not in part A:** Sonnet 5.6 and Haiku 5.5. Each would add 27 sessions, and the paper has no number for them. Add Sonnet if Opus is "reproduced" or "weaker".

## 7. Build
**Harbor**, because ProgramBench, the containers, the closed network and the hidden tests are ready there. promptfoo has none of these. Part B is one Harbor task with its own grading script.

```bash
# in a checkout of harbor (0.31.0); make the three tasks
cd adapters/programbench && uv run programbench-adapter --output-dir ../../datasets/pb3 --download-blobs --overwrite \
  --task-ids dandavison__delta.acd758f paradigmxyz__solar.5190d0e parcel-bundler__lightningcss.aa2ed1e
cd ../.. && uv run harbor run -p datasets/pb3 -a oracle -e docker -y        # grader check, no model
# the login token comes from `claude setup-token`; export CLAUDE_CODE_OAUTH_TOKEN and CLAUDE_FORCE_OAUTH=1 first
COMMON=(-p datasets/pb3 -a claude-code -m anthropic/claude-opus-5-6 --effort high --ak version=2.1.355 -e docker
  -k 3 -n 1 --override-cpus 5 --override-memory-mb 10240 --ae CLAUDE_CODE_PRINT_BG_WAIT_CEILING_MS=0 -y)
uv run harbor run "${COMMON[@]}" --job-name single --ak disallowed_tools=Agent,Task,Workflow
uv run harbor run "${COMMON[@]}" --job-name multi --ak prompt_template_path=multi.j2 --ae CLAUDE_CODE_MAX_CONCURRENT_SUBAGENTS=20
```

Start both jobs together, so that both arms share the machine in the same way. Again runs afterwards, with the old files mounted at /previous. For the trial use `-k 1` and only delta.

- **Checked in the code or docs:** all flags, the options `version`, `disallowed_tools` and `prompt_template_path`, the login by token, the 4 hour limit in the task file, the three task names, and the two variables for subagents.
- **Not checked, nothing was run:** that `api.anthropic.com` alone is enough for a login by token, that Harbor grades a run which hits the 4 hours, that 5 cores are enough, and that the tool names in the deny list are complete.

Files to write: `multi.j2` (the sentence), `again.j2`, `snap.sh` (copies the work folder out of the container every 10 minutes), `cost.py` (tokens to list price, after the [script of the authors](https://github.com/cogito233/subagent-study/blob/HEAD/analysis/replication_claude_code/cost_paper_method.py)), the task folder for part B, and `grade_b.py` (puts each library into its image and runs its tests, each file on its own, without network).

## 8. What can go wrong
| Risk | Check |
| --- | --- |
| **Ceiling:** Opus 5.6 alone passes nearly everything | If the Single trial on delta has 95 or more, stop. "Gone, because one agent is enough" is then the likely answer. Test the other two tasks once |
| **Subagents get cut off** when the main agent ends. This hit four cells of the paper | Wait without limit (set above). Search the log for "Background tasks still running" |
| Single delegates anyway, or Multi does not | Count subagents. Search the commands of Single for `claude -p` |
| Hanging tests: delta opens a pager and waits for a key | Run the original program first. Rerun tests without a result one by one |
| The first build overwrites the original program | Again gets a fresh copy of it. The paper had to rerun four runs for this |
| Limit reached in the middle of a run | Mark the run as broken and repeat it. Never grade it. Start a block only with enough of the limit left |
| Part B: the image holds the original library | Use it only for grading. The agent works in a plain Python image with the dependencies installed |

## 9. Open questions for Jan
1. If the trial shows that part A needs more than one weekly limit, may it run over several weeks? **Default: yes**, one full repeat of all tasks and arms per week, so that each week ends with a usable result.
