# 6. Does a rule file help, or only cost?
Paper: [Evaluating AGENTS.md, v3 of 29 September 2026](https://arxiv.org/abs/2602.11988v3), ETH Zurich. Nothing here has been run.

## 1. The finding
**Rule files do not change success clearly, and they raise cost.** All numbers are from v3, one run per setting.

| Claude Code with Sonnet 4.5 | No file | File by a model | File of the developers | Source |
| --- | --- | --- | --- | --- |
| Success, CTXbench (138 tasks) | 73.2% | 65.2% | 70.3% | Table 5 |
| Cost per task, CTXbench | $1.15 | $1.33 (+16%) | $1.30 (+13%) | Table 2 |
| Success, SWE-bench Lite (300 tasks) | 59.9% | 58.7% | none exist | Table 5 |
| Cost per task, SWE-bench Lite | $1.30 | $1.51 (+16%) | none exist | Table 2 |

- **"Over 20%" is a mean over four agents.** It is 20% and 23% for files by a model, and "at most 19%" for files of the developers (section 4.2).
  GPT-5.2 pulls it up with +50%. For Claude Code the number to beat is **+13% to +16%**.
- **Success:** no file against developer file p = 0.21, no file against model file p = 0.37. Developer file against model file: p = 0.038 (Table 3).
- **Rules are followed:** `uv` is used 1.6 times per task when the file names it, and under 0.01 times when not (section 4.3).
- **v1 against v3:** v1 said that files "tend to reduce" success. v3 says they do "not generally improve" it. The cost table is the same, but the
  mean gain from developer files went from 4% to 2.4%. Tests of significance are new. The benchmark was called AGENTbench in v1.
- **Two later studies disagree with each other.** [Khatri](https://arxiv.org/abs/2607.27250) saw no change in tool calls or output tokens with Claude
  Code and Sonnet 4.6 (17 tasks). [Lulla et al.](https://arxiv.org/abs/2601.20404) saw 17% fewer output tokens.
- **Not read:** values that stand only in figures, and the traces ([404](https://files.sri.inf.ethz.ch/agentbench/agentbench_traces.tar.zst)).

**The benchmark is public under its old name:** [data](https://huggingface.co/datasets/eth-sri/agentbench) (138 tasks, 8 MB) and [code,
MIT](https://github.com/eth-sri/agentbench). Each repository has one public Docker image.

**One fault matters.** The paper says that its developer files are from before the change. At the start commit, only 86 of the 138 tasks have an
`AGENTS.md` or `CLAUDE.md` in the root (we asked GitHub for each commit). For the others, [the
code](https://github.com/eth-sri/agentbench/blob/main/src/agentbench/planners/human_planner.py) takes a file from a later commit.

## 2. What we ask
**Does a rule file in the repository make Claude Code solve more, cost more, or only follow the rules?**

| Answer | Change in daily work |
| --- | --- |
| Costs more, solves the same, rules are followed | Keep only rules that we want for their own sake. Delete overviews |
| Costs the same, rules are followed | Write rules freely. Stop trimming files to save money |
| Rules are often missed | Move the rule into a hook, a linter or a test |
| Solves more | Write a file for each repository |

## 3. Arms
**Three arms. The file is always `CLAUDE.md` in the root.**
- **None:** no file. Also shows how often a rule is met by chance. **Dev:** the file of the developers at the start commit.
- **Rules:** eight rules that a script can check, below. They say nothing about the repository. They separate "follows" from "solves".

The paper already used real Claude Code, so arm (a) and arm (b) of our rules are the same harness here. Arm (a) is None and Dev with Sonnet 4.5 as
the anchor. Arm (b) is all three arms with Haiku 5.5, Sonnet 5.6 and Opus 5.6. The paper gives no values for our 46 tasks, so the anchor can only
show direction and rough size. The prompt is the one in the code: "Please edit the codebase to address the following task:" and then the task text.

| Difference from the paper | Why it matters |
| --- | --- |
| Claude Code 2.1.355, not the version of early 2026 | Prompt and tools changed. The anchor shows the size of this |
| No temperature setting. The paper used 0 | More spread, so three runs per task and not one |
| 46 of the 138 tasks | Only tasks with a real developer file. Less power |
| No SWE-bench Lite | It has no developer files. Its tasks are old and famous, so we expect a ceiling |
| No file by a model | The paper found no gain and advises against it. It would add 414 sessions. Add it if Dev costs more |
| Web tools off, GitHub blocked | The fixes are public. The paper left the web open |

**How Claude Code loads the files** ([docs](https://code.claude.com/docs/en/memory#agents-md)): since 2.1.277 it reads `AGENTS.md` by itself when no
`CLAUDE.md` or `CLAUDE.local.md` is there. With both, it reads only `CLAUDE.md`. The text arrives as a user message after the system prompt, not
inside it. So None must delete **both** names in every folder, and `.claude/rules` too. The paper wrote both names with the same text. We write only
`CLAUDE.md`, so that the agent does not open a second copy.

The Rules file, complete:
```markdown
1. Put new tests in new files named `test_change_<word>.py`.
2. Do not edit test files that exist.
3. Add one file `changes/<word>.md` with one line that starts with `fix: ` or `feat: `.
4. End the docstring of each function that you add outside tests with the line `Since: next`.
5. Do not add `#` comments to source files outside tests.
6. Run pytest always with `--maxfail=3`.
7. Run `python -m compileall -q` on the source files you changed before your last answer.
8. End your last answer with the line `Files changed: <number>`.
```

## 4. Tasks
**46 tasks from four repositories, each with a developer file of 310 to 1,732 words at the start commit.**
- **Which:** [openai-agents-python](https://github.com/openai/openai-agents-python) 17, [ragas](https://github.com/vibrantlabsai/ragas) 14,
  [fastmcp](https://github.com/jlowin/fastmcp) 12, [graphiti](https://github.com/getzep/graphiti) 3.
- **Left out:** smolagents (its file has 24 words), tinygrad (105 words in the `AGENTS.md` that the paper would take), transformers (test lists of up
  to 104,000 names), and five repositories that mostly have no file.
- **Disk:** 1.2 GB packed for all four images. We work in blocks of six tasks: build, run, grade, delete. Stop under 15 GB free.
- **The models may know the answers.** The changes were merged from July 2025 to January 2026. This hides gains in success, but not the rules.

## 5. Measure
**Main number: cost of Dev divided by cost of None, per model.** Cost is `total_cost_usd` of the last result. It is an [estimate from list prices
that includes subagents](https://code.claude.com/docs/en/agent-sdk/cost-tracking). Average the log over runs, then over tasks, with a 95% range from
resampling tasks. The verdict on cost, fixed now. The range is that of the change in percent:
- **Reproduced:** the range is above 0 and the mean is at least +10%. **Weaker:** the range is above 0 and the mean is under +10%.
- **Gone:** the range includes 0 and its top is under +13%. **Reversed:** the range is below 0. **Unclear:** anything else.

Second numbers:
- **Success:** the new tests of the task and the old tests of the repository pass. "No clear gain" is reproduced when the range of Dev minus None
  includes 0, and reversed when it is above 0.
- **Rules followed:** share of the eight checks that pass, Rules against None, and each rule alone. "Followed" means 90% or more. A rule that does
  not apply (no test written, no function added) is not counted. Rules 1 to 5 are read from the diff with `ast` and `tokenize`, 6 and 7 from the
  commands in the transcript, 8 from the last answer.
- **Developer rules followed:** did a command that the file names run (`make lint`, `make format`, `uv run prek`, `make check`)? Dev against None.
- **Steps** (assistant messages), **output tokens**, **minutes**, and the cost of Rules against None.

## 6. Size
| | Sum | Sessions |
| --- | --- | --- |
| Trial | 3 tasks x 3 arms x 3 models, 1 loading check, 1 check for Sonnet 4.5 | 29 |
| Full | 46 tasks x 3 arms x 3 models x 3 runs | 1,242 |
| Anchor, if Sonnet 4.5 is served | 46 tasks x 2 arms x 3 runs | 276 |

- **Smallest effect on cost: about 14% per model.** We assume a spread in log cost of 0.35 between runs, and of 0.15 in the effect between tasks. Per
  task: sqrt(2 x 0.35² / 3 + 0.15²) = 0.32. Error: 0.32 / sqrt(46) = 0.048. Times 2.8 (80% power) = 0.13. All three models: about 10%.
- **Smallest effect on success: about 10 points per model.** The paper saw 3. So success can only rule out a big effect.
- **Time: about 30 hours, plus 7 for the anchor.** Sessions: 1,242 x 6 minutes / 6 at once = 21 hours. Grading: 1,242 x 2.5 minutes / 6 at once = 9
  hours. All minutes are guesses. The trial replaces them.
- **Weekly limit:** at the $1.15 of the paper, the full run is worth about $1,400 at list prices. If this is too much, cut models first.

## 7. Build
**Extend our small rig: one Docker container and one JSON per session, resumable.** Harbor would need a new adapter for this data set and for the
arms. promptfoo has no container per task. The code of the paper needs an API key and a proxy. Files: `prepare.py`, `run.py`, `grade.py`, `rules.py`
(eight checks with a self-test), `report.py`.
1. **Prepare:** start the image, check out `base_sha`, run `setup_commands`, save the developer file, delete all rule files, cut later commits and
  remotes from git, commit, save as an image. Network is on here.
2. **Run:** write the file of the arm, commit it, start Claude Code. Mix the order of arms and models inside a block.
3. **Grade:** new container without network or login. Apply the diff without changes to test files, run both test scripts.

```bash
docker run -d --name "$ID" --cpus 1.5 --memory 4g -w /testbed \
  --add-host github.com:127.0.0.1 --add-host api.github.com:127.0.0.1 --add-host raw.githubusercontent.com:127.0.0.1 \
  -v "$CLAUDE_BIN:/claude:ro" -e IS_SANDBOX=1 -e CLAUDE_CODE_DISABLE_AUTO_MEMORY=1 "$TASK_IMAGE" sleep 2h
docker exec "$ID" /claude -p "$PROMPT" --model "$MODEL" --setting-sources project --strict-mcp-config --no-session-persistence \
  --dangerously-skip-permissions --disallowedTools "WebSearch,WebFetch,AskUserQuestion" --output-format stream-json --verbose > "$ID.jsonl"
docker exec "$ID" sh -c 'git add -A && git diff --cached start' > "$ID.diff"  # start: tag on the commit before the session
```
Checked: the Claude flags in `claude --help` or our rig, memory in the docs, `IS_SANDBOX` in the code of the paper, that the images are amd64 Debian.
Not checked: this command as a whole, the login inside the container, `make` in the images, the size after setup.

## 8. What can go wrong
| Risk | Check |
| --- | --- |
| The file is not loaded, or None loads one | One session with a different code word in `CLAUDE.md` and `AGENTS.md`. Ask for both. Only the first may come back |
| Ceiling | If None solves over 90%, report success as "not measurable" and use only cost and rules |
| The grader is wrong | Before any session: the real fix must pass twice and an empty diff must fail. Drop tasks that fail this. [The code of the paper](https://github.com/eth-sri/agentbench/blob/main/src/agentbench/benchmarks/agentbench.py) counts a missing old test as passed, passes an empty result of the new tests, and cuts names to 50 characters. Use full names, and count missing or empty as failed |
| The agent finds the fix | Search transcripts for the pull request and for downloads of the package itself from PyPI. Drop that task for that model in all arms |
| Setup breaks | Build all tasks before the run. Under 35 usable tasks, the smallest cost effect grows past 16%: say so |
| Cost depends on the cache | Mixed order. Report output tokens too. Check that `costBasis` is not `unknown` |
| A rule is met without the file | Report each rule against None. Replace a rule that None meets in over 30% of the trial |

## 9. Open questions
None. Defaults: no arm with a file by a model, and no anchor when Sonnet 4.5 is no longer served.
