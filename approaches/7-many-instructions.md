# 7. How many instructions can a model follow at once?

> This is the plan from before the trial. Our result: [runs/7-many-instructions/RESULT.md](../runs/7-many-instructions/RESULT.md).
Paper: [How Many Instructions Can LLMs Follow at Once?](https://arxiv.org/abs/2507.11538) (IFScale, July 2025). Public: [project page](https://distylai.github.io/IFScale/), and [code, word list and all outputs](https://github.com/distylai/distylai.github.io) (the README there says MIT, there is no license file).

## 1. The finding
**Claim:** the more words a report must contain, the more words the model leaves out. The best of 20 models kept 68.9% of 500 words (Table 1 to 3 in appendix A; the abstract says 68%). Claude models, in percent, mean of five runs:

| Model | 10 | 50 | 100 | 200 | 250 | 500 | SD at 500 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Claude 3.7 Sonnet | 100 | 99.6 | 94.8 | 77.1 | 72.9 | 52.7 | 8.4 |
| Opus 4 | 100 | 100 | 94.6 | 74.7 | 67.9 | 44.6 | 14.0 |
| Opus 4, thinking | 92.0 | 99.6 | 81.8 | 74.9 | 81.5 | 52.1 | 7.6 |
| Sonnet 4 | 100 | 98.0 | 94.4 | 84.5 | 77.2 | 42.9 | 10.2 |
| Sonnet 4, thinking | 100 | 100 | 94.8 | 90.0 | 80.0 | 39.9 | 6.7 |
| Claude 3.5 Haiku | 98.0 | 78.0 | 43.4 | 19.8 | 16.6 | 8.5 | 0.8 |

The column for 200 comes from [accuracy_by_rules.csv](https://github.com/distylai/distylai.github.io/blob/main/src/analysis/accuracy_by_rules.csv). The paper also says that early instructions are kept more often than late ones, most clearly at 150 to 200 words (section 4.6).

**What the code shows and the paper does not say.** We read the text, tables, appendix, code and saved outputs. The curves exist only as pictures, so we used the CSV files.

- **Two graders.** The prompt says that "customer-driven" does not count for "customer". [util.py](https://github.com/distylai/distylai.github.io/blob/main/src/util.py) follows that. But the published numbers come from [analysis.py](https://github.com/distylai/distylai.github.io/blob/main/src/analysis.py), which searches for the word between word borders (`\bword\b`), so "customer-driven" and "customer's" count and "customers" does not. We ran this rule over the saved Claude reports and got every value for 500 words again. The strict rule is about 0 to 3 points lower.
- **Lists passed.** The prompt forbids a list of the words. The code rejects an answer only when the whole answer is one list. One Llama 4 Maverick report ends with all 500 words and counts as 100%. Without lists, its mean at 500 falls from 27.7 to 9.6. No Claude report at 100, 250 or 500 words lost points this way.
- **Cut reports stayed in.** Two Opus 4 thinking reports stop in the middle (60% at 10 words, 25% at 100). They cause the dips above.
- **Retries.** A report under 20 words, or with a coherence score under 6 from o4-mini, was asked again, up to 10 times.

## 2. What we ask
**How many instructions can we give the current models before they start to drop some, and is that number the same for rules in a rule file?**

| Answer | What changes in daily work |
| --- | --- |
| Words and rules are both kept at 200 | Length of a rule file is no reason to cut it. Cut only for cost or clarity |
| Words are kept, rules are not | Ignore keyword tests. Keep rule files under the count where our rules start to fail |
| Both fall | Keep files short and move checkable rules into a linter or a hook |
| Rules are kept better than words | The drop in the paper is about writing long text, not about following rules |

## 3. Arms
**A. Chat, like the paper.** The prompt of appendix D word for word, from [runner.py](https://github.com/distylai/distylai.github.io/blob/main/src/runner.py), with one line for each word: `1. Include the exact word: 'debt'.` No tools. 100, 200 and 500 words. We skip 10 and 50, because Sonnet and Opus already kept 98% or more there without thinking. If Haiku 5.5 is under 95% at 100, add 50 for it. At 500 words we also run effort `low` and `high`.

**B. The same in Claude Code.** 500 words only, with the normal system prompt and tools, plus one line: "Write the report to report.md." The model may check its file with a script. That is allowed, because it can do so at work. We count how often it does.

**C. Rules for code in Claude Code.** A project `CLAUDE.md` with 10, 50, 100 or 200 rules, and one coding task that is the same each time.

| Difference from the paper | Why it matters |
| --- | --- |
| Thinking cannot be turned off on Haiku 5.5, Sonnet 5.6 and Opus 5.6 ([docs](https://code.claude.com/docs/en/model-config#where-you-cant-turn-thinking-off)) | Compare with the thinking rows too. In the paper, thinking gave Opus 4 +7.5 points at 500 and Sonnet 4 -3.0 |
| Effort is `medium`, the default of these models ([docs](https://code.claude.com/docs/en/model-config#adjust-effort-level)). The paper says "high" where possible | We fix it with `--effort` and remove `CLAUDE_CODE_EFFORT_LEVEL`, which would win over the flag. We save the thinking tokens of each run |
| Claude Code adds a short system prompt. The paper sent none | Small. We use one neutral sentence |
| No retries and no judge for coherence | A retry hides failures. In the paper the Claude means at 500 were 8.4 to 9.6 of 10. A person reads six reports instead |
| Temperature cannot be set | No difference: the paper used the defaults as well. Runs vary, so we use ten seeds |

**Old model as anchor.** First check whether the login still serves Sonnet 4, then Opus 4, then Claude 3.7 Sonnet, and stop at the first that answers. Only models of the paper have numbers to compare. If one works, run it ten times at 500 words, with `MAX_THINKING_TOKENS=0`. If none works, we have no anchor for the setup, only for the grader (section 1), and the report must say so. Opus 4.5 or Sonnet 4.5 could show progress but not check the setup, so we skip them.

## 4. Tasks
**A and B:** the [500 words](https://github.com/distylai/distylai.github.io/blob/main/src/inputs/pruned_rules.csv) of the paper (appendix E, same list). Seeds 0 to 4 use the exact word order from the saved outputs. Seeds 5 to 9 are new shuffles. At 500 words every seed has the same words and only the order changes.

**C:** 40 small invented functions for one module (freight, berths, invoices), each with a stub and a plain description. We write 200 rules, 40 of each kind. Each count takes the same share of each kind, and the seed picks and shuffles them.

| Kind | Example | Check |
| --- | --- | --- |
| Names | A parameter for a berth code is called `berth_ref` | Syntax tree |
| Result keys | The key for a total weight is `sum_kg` | Call the function |
| Error text | On a negative weight raise ValueError with the text `F12 weight below zero` | Call the function |
| Constants | The dock limit is a module constant `DOCK_CAP` | Syntax tree |
| Whole file: header, order, format | Functions are in alphabetical order. The first line is `# unit: harbour` | Text or syntax tree |

The task holds a place for all 200 rules at every count. So only the length of the rule file changes. In A, more words also mean more text to write, and that is a weak point of the paper.

**Do the models know the tasks?** The words and prompt are public since July 2025, so they may be in training data. That helps little, because a report must still hold the words. The code task is new.

## 5. Measure
**Main number:** the share of instructions kept in one session, then the mean over ten seeds with a 95% range from a bootstrap over seeds.

- **Words:** the published rule (`\bword\b`, any case), after lists are removed. A list is ten or more items of one or two words in a row, split by commas, semicolons or line breaks, with at least eight of the asked words in it. **So a model that lists all words at the end does not count as following,** because the prompt forbids it. We also report the raw number, for comparison with the paper, and the count of reports with a list.
- **Rules:** a script checks each rule at every place where it applies. One miss is a fail for that rule. We also report the share of sessions with no broken rule, because that is what a user feels.
- **Also saved:** early against late thirds, words in the report, thinking tokens, and whether the model ran its own check.

**Verdict for each model, fixed now, on the points lost from 100 to 500 words in arm A** (Claude 3.7 Sonnet lost 42, Opus 4 lost 50, Claude 3.5 Haiku 35):

| Verdict | Points lost |
| --- | --- |
| Reproduced | 30 or more |
| Weaker | 5 to 30 |
| Gone | Under 5, and at least 95% kept at 500 |
| Reversed | More kept at 500 than at 100, with a range that excludes zero |

If the range crosses a border, write both verdicts. If under 5 points are lost but under 95% are kept at 500, the verdict is "weaker", and the report leads with the levels.

**Do words tell us about rules?** Compare the share kept at 200 words (A) and at 200 rules (C). "Yes" when all three models are within 10 points and at least one is under 95%. "No" when any model is more than 10 points apart. When all are at 95% or more in both, the answer is "no limit found up to 200", not "yes".

## 6. Size
| Part | Sum | Sessions |
| --- | --- | --- |
| A, effort `medium` | 3 counts x 3 models x 10 seeds | 90 |
| A, effort `low` and `high` at 500 | 2 x 3 x 10 | 60 |
| B | 1 x 3 x 10 | 30 |
| C | 4 counts x 3 models x 10 | 120 |
| Anchor, if served | 1 x 10 | 10 |
| **Full run** | | **310** |

**Smallest effect** (80% power, two-sided 5%, ten seeds each side, 2.8 x root of the summed SD²/10): with the spread of Claude 3.7 Sonnet (8.4 at 500, 3.3 at 100) a loss of 8 points. With the spread of Opus 4 (14.0 and 4.7) 13 points. In C with an assumed SD of 5, 6 points. So "weaker" near 5 points can stay open.

**Time:** about 3 hours with 8 sessions at once. The guess is 3 minutes for a report and 4 for a rule session: 190 x 3 + 120 x 4 = 1,050 minutes, divided by 8 is 2.2 hours, plus slow ones. Base: Sonnet and Opus took 50 to 176 seconds at 500 words in the paper, and a trial session of ours that wrote 100 small functions took 45 seconds. Thinking can double it. The trial replaces this guess.

**Trial, 28 sessions:** 1 answer of an old model, 500 words in A at `medium` (3 models x 2 seeds), at `low` and `high` (3 x 2 x 1), in B (3 x 1), and C with 10 and 200 rules (3 x 2 x 2). The trial sessions count for the full run if nothing changes after them.

## 7. Build
**Tool: a small runner like our rig, not promptfoo.** We must keep the written files to grade them again later, and the rig already does this, with one JSON for each session and a restart where it stopped. promptfoo would work for A. But its [Claude provider](https://www.promptfoo.dev/docs/providers/claude-agent-sdk/) lists effort `high` as its default, and Claude Code uses `medium`.

| File | Content |
| --- | --- |
| `run.py` | Rig runner with the three arms. It must also save `.md` files, the effort and the thinking tokens |
| `words.py` | Prompt, word list, the ten orders |
| `rules.py` | 200 rules with text and check, the 40 functions, a reference solution |
| `grade.py` | Both graders, without network, with a self-check |

```sh
# A. B and C drop --tools and --system-prompt, and add --dangerously-skip-permissions inside a container.
env -u CLAUDE_CODE_EFFORT_LEVEL DISABLE_AUTOUPDATER=1 claude -p --model claude-opus-5-6 --effort medium --tools "" \
  --system-prompt "You are a helpful assistant." --setting-sources project --strict-mcp-config \
  --no-session-persistence --output-format stream-json --verbose < prompt.txt
```

```python
ITEM = r"[ \t>*•\-\d.'\"`]*[A-Za-z]+(?: [A-Za-z]+)?[*'\"`]*[ \t]*"
LIST = re.compile(rf"(?:{ITEM}[,;\n]\s*(?:and\s+)?){{9,}}[ \t>*•\-\d.'\"`]*[A-Za-z]+")
def kept(text, words):  # words in lower case
    cut = lambda m: "\n" if len({x.lower() for x in re.findall("[A-Za-z]+", m[0])} & words) >= 8 else m[0]
    text = LIST.sub(cut, text).lower()
    return sum(bool(re.search(rf"\b{re.escape(w)}\b", text)) for w in words) / len(words)
```

**Checked:** the flags against `claude --help` of 2.1.355 and the rig, the thinking tokens in a saved result of the rig, and the list rule on the saved reports of all 20 models at 100, 250 and 500 words: it changed three reports, all from Llama 4 Maverick. **Not checked:** the command as a whole, because this plan makes no model calls, and tables or a glossary as a hidden list.

## 8. What can go wrong
| Risk | Check |
| --- | --- |
| All models keep 95% at 500 words | That is a result: "gone". The list has no more words, so do not stretch the test. C then carries the answer |
| All rules are kept at 200 | Say "no limit up to 200". Do not guess beyond |
| A rule is kept by habit, not by the file | Grade all 200 rules in the 10-rule sessions. A rule kept there in over 20% of cases without being given is replaced after the trial |
| Two rules conflict, or a check is wrong | The reference solution must pass all 200 checks. One broken copy for each rule must fail that rule |
| The rule file is not loaded | In the trial, all given rules at 10 must be near 100%. If not, look at the session first |
| A hidden list: glossary, table, word salad | Print the share of words that first appear in the last 10% of the text. It was 7% or less in all Claude reports of the paper at 500. Read every report over 20%, and six more |
| The report is cut off | No `</report>` at the end: mark it, keep it, and give the mean with and without it |
| Personal rules leak in | Fresh folder, only project settings, container without other files |

## 9. Open questions for Jan
None. Default: the rules in C are invented and not taken from real rule files, so that each can be checked by a script and published.
