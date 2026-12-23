# 2. Evolving intent: does it hurt to change your mind on the way?

Paper: [LLMs Get Lost in Evolving User Intent](https://arxiv.org/abs/2607.20734), version 1, 22 July 2026 (the only version).
Code: [microsoft/evolving-intent](https://github.com/microsoft/evolving-intent), MIT, read at commit `993d6be`.

## 1. The finding
**Most models lose some points when a request changes on the way. The three zeros in the coding test are not a safe finding.**

Table 1, SWE-bench Verified, 50 tasks, share solved in percent. "Single" is one full message. "Evolve" is seven turns.

| Model | Single | Evolve | Points lost |
| --- | --- | --- | --- |
| GPT 5.1 / Grok 4.20 / Mistral Large 3 | 72 / 84 / 56 | 0 / 0 / 0 | 72 / 84 / 56 |
| GPT 5.2 | 80 | 62 | 18 |
| Kimi K2.6 / Kimi K2.5 | 86 / 82 | 72 / 70 | 14 / 12 |
| GPT 5.5 | 86 | 80 | 6 |
| Gemini 3.1 Pro / DeepSeek V3.2 | 86 / 76 | 84 / 76 | 2 / 0 |

One task is 2 points, and the text mentions no repeats. So the 6 points of GPT 5.5 are three tasks. The median of the six models without a zero is 9 points.
In Table 2, GPT 5.1 gets 50 with details given late, 62 with details corrected, and 0 as soon as the task itself switches.

**Why exactly 0? Most likely the harness and the tool budget, not lost intent.** This is our reading of the text and the code. The run logs are not public, so this cannot be proven.

- The authors say it themselves (section 5.1): GPT 5.1 and others "easily exhaust the 100 tool-call budget" and time out. Fewer than 4 of 100 calls in a turn run anything.
- The budget was not equal. Kimi K2.6 and DeepSeek got 200 calls for each turn (section 5). The [published script](https://github.com/microsoft/evolving-intent/blob/main/evaluation/scripts/run_swe.sh) now gives every model 200 in Evolve and 100 in Single. The paper reports no new run of the three zeros with 200.
- The first two requests are a question about the repository and a plan without code. mini-SWE-agent puts the first one inside a `<pr_description>` that demands a fix. A turn ends only through a submit command. A plain text answer is rejected as a format error and uses up a call. So there is no clean way to just answer. This fits GPT 5.1, which drops to 0 exactly when the task switches.
- mini-SWE-agent [stops its container after two hours](https://github.com/SWE-agent/mini-swe-agent/blob/v2.4.5/src/minisweagent/environments/docker.py) by default, and the scaffold does not change that. After that, no patch can be read, and the task counts as failed. A slow model with 700 allowed calls can reach this.
- The budget alone is not the full story. It starts fresh for the last turn, and unfinished edits are still graded. A model that solves 72% with 100 calls should then solve some.
- **Could not read:** per-task results, logs, and the turns themselves. They are not published.

## 2. What we ask
**Does Claude Code solve fewer tasks when the request arrives in pieces, with corrections and a change of task, than when the final request arrives at once?**

| Answer | What changes in daily work |
| --- | --- |
| Yes, clearly | After a change of mind, write the final request again and start a new session |
| Only on Haiku or Sonnet | Do this only there, or use Opus for work that is still open |
| No | Think aloud freely. Correcting in the same session is fine |

## 3. Arms
**(b) is the test. (a) is a small check on the zeros.** Both compare Single and Evolve on the same tasks.

- **(b) Claude Code:** normal system prompt, normal tools, no call limit. Each turn is sent when the turn before has ended.
- **(a) Close to the paper:** Claude Code with only Bash, the task text of mini-SWE-agent around the first turn, its "Hold on — before you finalize" text around each later turn, and 100 steps for each turn. Sonnet 5.6 only.

| Difference from the paper | Why it matters |
| --- | --- |
| No mini-SWE-agent. It needs an API key, we have a login | (a) is only an imitation. It can show a collapse, not repeat a number |
| A plain answer ends a turn | Removes the likely cause of the zeros |
| (b) drops "[USER UPDATE — supersedes any earlier conflicting information]" | The paper tells the model that the new turn wins. Real users do not. This makes (b) harder |
| Turns are made again, by another model | Wording differs from the paper. Compare the drop, not the level |
| No temperature setting | The paper used greedy decoding where it could. So we repeat three times instead |

**Anchor:** no Claude model is in the paper, so no old number can be repeated. Send one short message to Sonnet 4.5 and Opus 4.5. If the login serves one, run it once on all tasks in (b). It then shows the trend between Claude generations, and nothing about our setup.

## 4. Tasks
**The paper's own 50 tasks.** The [list of ids](https://github.com/microsoft/evolving-intent/blob/main/intent_construction/eval_indices/swe_bench_verified_task_ids.json) is public, the turns are not. The repo calls itself a [code-only release](https://github.com/microsoft/evolving-intent/blob/main/TRANSPARENCY.md).

**How turns are made:** a model writes the parts, and rules put them together. GPT 5.1 splits the issue into a goal and details, invents wrong values, one question about the repository and one plan for another feature. Then fixed rules choose the order and add phrases like "Wait, I had that wrong." No model writes the turns during the run.

**We do this once and freeze it:**
1. Run the five stages of [swe_bench_verified.sh](https://github.com/microsoft/evolving-intent/blob/main/intent_construction/scripts/swe_bench_verified.sh) for the 50 tasks, with the model call replaced by `claude -p --tools ""` and Opus 5.6. Stage 3 pairs bugs of one repository, and seaborn has only one task here. Give it a second one as a partner.
2. Render with 7 turns, 2 corrections and 2 task switches. Single gets the same goal and details in one message, as in the paper.
3. Read all 50 by hand. The last state must contain everything in Single, and no wrong value may stay uncorrected. The code can drop empty turns, so store the real number of turns.

**Disk: the 50 images do not fit at once, but one repository at a time does.** Measured from the registry, without a pull:

| Official `swebench/sweb.eval.x86_64.*` images | Download | Unpacked | Needed here (both are kept) |
| --- | --- | --- | --- |
| All 50 | 28.0 GB | 76.5 GB | 104.5 GB |
| Largest group, matplotlib (4 tasks) | 7.0 GB | 16.1 GB | 23.1 GB |

About 42 GB are free. So pull one repository, run all its sessions, grade, delete its images, go on. Stop when less than 12 GB are free. Delete only images by name, never with a general prune, because live apps share the box.
If this is still too much, leave out matplotlib and xarray. The other 42 tasks then need 22.3 GB at most (Django). There is also a [smaller rebuild by Epoch AI](https://github.com/orgs/Epoch-Research/packages) (45.5 GB for all 50), which still does not fit at once.

**The models know these tasks.** OpenAI [stopped reporting this benchmark](https://openai.com/index/why-we-no-longer-evaluate-swe-bench-verified/) because of training on it and faulty tests. A model that remembers the fix can ignore a wrong detail, so this run can hide a drop. See section 8.

## 5. Measure
**Main number: points lost = solved in Single minus solved in Evolve, in arm (b).** Solved means that all tests that must turn green are green and no other listed test breaks. No model grades. Average the repeats of each task first. Then draw tasks at random 10,000 times for a 95% range. Report each model and all three together.

| Verdict | Rule, fixed now |
| --- | --- |
| Reproduced | 9 points or more lost, and the range is above 0. 9 is the paper's median without the zeros |
| Weaker | Less than 9 lost, and the range is above 0 |
| Gone | The range includes 0 and ends below 9 |
| Reversed | The range is below 0 |
| Open | Anything else. Say so, and do not pick a side |

For the zeros: if (a) loses 40 points or more and (b) does not, the harness makes the collapse. If neither does, we only know that Claude does not collapse.
Also store: edits made in the two read-only turns, sessions that end with a question and no edit, summaries of long sessions, time and tokens.

## 6. Size
| | Tasks | Conditions | Models | Repeats | Sessions |
| --- | --- | --- | --- | --- | --- |
| Trial (b), plus one pair of (a) | 4 (sphinx) | 2 | 3 | 1 | 24 + 2 |
| **Full (b)** | 50 | 2 | 3 | 3 | **900** |
| **Full (a)** | 20 | 2 | 1 | 1 | **40** |

An anchor adds 100. The trial tests the setup, not the question.
**Smallest effect:** assume that 15% of the pairs differ by chance. The usual sum for 80% power is 2.8 x √(0.15 / pairs).
- One model, 150 pairs: about 9 points. All three, 450 pairs: about 5 points.
- One model with one repeat, 50 pairs: about 15 points. This is why the paper's 6 points for GPT 5.5 prove little.
- Real differences between tasks make these numbers worse. Take the 15% from the trial and do the sum again.

**Time: about 35 hours for the full run, 1 to 2 for the trial.** The paper's repo gives 5 to 30 minutes for one task. We assume 8 for Single and 18 for Evolve, with grading, so 13 on average. 940 x 13 minutes / 6 at a time = 34 hours. This is a guess until the trial. Six at a time use up to 24 GB. The weekly limit may stop the run, so it must resume.

## 7. Build
**Harbor.** It has the Docker tasks and the graders, and it can do turns: a [multi-step task](https://docs.harborframework.com/tasks/multi-step) keeps the container, and `--resume-trajectory` keeps the session. Its Claude Code agent supports that. promptfoo has no graders for this. The rig sends all turns to one process, but it has no Docker tasks.

Files to write:
- `make_turns.py`: runs the authors' stages through `claude -p`, writes `turns.json`.
- `make_tasks.py`: takes the task folders of Harbor's [swebench adapter](https://github.com/harbor-framework/harbor/tree/main/adapters/swebench) and writes one folder for Single and one for Evolve.
- `run.sh`: one repository after the other: check disk, pull, run, save, delete images by name.
- `score.py`: points lost, ranges, verdict. It checks itself on made-up results.

```toml
# evolve task: one step for each turn, steps/turn-1/instruction.md and so on
multi_step_reward_strategy = "final"
[agent]
network_mode = "allowlist"   # Harbor adds the model host itself
[[steps]]                    # one for each turn
name = "turn-1"              # its tests/test.sh saves `git diff` and writes reward 0
[[steps]]
name = "turn-7"              # only this step holds the real tests
```

```sh
CLAUDE_FORCE_OAUTH=1 harbor run -p tasks/sphinx -a claude-code -m anthropic/claude-sonnet-5-6 \
  --ak version=2.1.355 --ak disallowed_tools=WebSearch,WebFetch,AskUserQuestion,EnterPlanMode \
  --resume-trajectory -k 3 -n 6
```

Arm (a) adds `--ak max_turns=100` and forbids all tools but Bash. Each turn is its own process, so the limit starts fresh each time.
**Checked in Harbor's code and docs (commit `4d8e777`):** steps, resume, the "final" reward, `max_turns`, version, forbidden tools, login token, network modes, and that test files are removed before the next turn.
**Not checked:** the full command, whether a turn that hits the limit lets the next turn start, Claude Code 2.1.355 inside these images, and whether the pinned install works on each start. If it is slow, mount the program read-only with `--mounts`.

## 8. What can go wrong
| Risk | Check |
| --- | --- |
| **Memory hides the effect** | Ask each model, without tools, for the file and the fix from the task id alone. Report the drop also for tasks it does not know. "Gone" then means "gone on known tasks" |
| **Too easy:** Single and Evolve both above 95% | Do not write "gone". Repeat on newer tasks, for example from [SWE-bench-Live](https://huggingface.co/datasets/SWE-bench-Live/SWE-bench-Live) |
| Faulty tests or a broken image | Before any session, the official fix must pass and an empty fix must fail, twice. Drop tasks that do not, in both conditions |
| Single and Evolve do not say the same | The reading in section 4. Read every task that passes in Single and fails in Evolve three times |
| The fix is in the git history of the image | Look for commits after the base commit in the trial. If there are any, remove them in a setup script before turn 1 |
| The agent changed the environment, and the test result with it | Grade the saved diff of each pair that differs again with the official harness in a fresh container |
| Grading has network. Harbor's grader loads its packages then | Leave no login in the container. Run the two `requests` tasks twice, because their tests may use the network |
| Limit or login errors count as failures | Mark them as missing and run them again |

## 9. Open questions for Jan
None. Default: trial first, then the full run if the easy checks hold.
