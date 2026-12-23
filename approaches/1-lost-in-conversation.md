# 1. Lost in conversation

Paper: [LLMs Get Lost In Multi-Turn Conversation](https://arxiv.org/abs/2505.06120) (v1, 9 May 2025). Code and data: [microsoft/lost_in_conversation](https://github.com/microsoft/lost_in_conversation), read at commit `c865793`. This is a plan. Nothing in it has been run with a model.

## 1. The finding
**A task told in parts over several turns scores 39% lower than the same task told at once** (average of 15 models and six kinds of task, section 6.1). The loss is relative. In points it is about 25, from 90 to 65 (section 1).

Pass rates on the 100 code tasks, 10 runs each. "Full" is the original text. "Concat" is all parts as one list. "Sharded" is one part per turn.

| Model | Full | Concat | Sharded | Source |
| --- | --- | --- | --- | --- |
| Claude 3.7 Sonnet | 78.0 | 76.2 | 65.6 | Table 1 |
| o3 | 86.4 | 87.2 | 53.0 | Table 1 |
| Sonnet 4.6 | 89.8 | 93.2 | 76.2 | Update of 2026 |
| Opus 4.6 | 100.0 | 99.2 | 86.8 | Update of 2026 |

- The update is a newer table by the authors, shown as a picture in [The Decoder](https://the-decoder.com/even-frontier-llms-from-gpt-5-onward-lose-up-to-33-accuracy-when-you-chat-too-long/). The loss over all six kinds of task is now 33%, and some models lose only 10 to 20% on code. This is the best comparison for us.
- The setup matters a lot. The authors give GPT-5.2 74.1 on sharded code. [Another group](https://arxiv.org/html/2602.07338v1) gives it 39.4.
- An early wrong answer hurts. Chats with a first answer in the first fifth score 30.9, against 64.4 in the last fifth (code and math, Table 6).
- **Not read:** the values that appear only in figures, and the authors' own text for the update. Its model ids and simulated user are unknown.

## 2. What we ask
**Does Claude do worse work when I give it a task bit by bit than when I give it the same parts in one message?**

- Yes, also in Claude Code: collect the parts first, then send one message. When a chat went wrong, start a new one with everything in it.
- Only in plain chat: speak freely in Claude Code. Collect only in chat.
- No: stop collecting. Send each thought when it comes.

## 3. Arms
**Three places, two ways each. Each step away from the paper has its own place.**

| Place | Tasks | One message | One part per turn |
| --- | --- | --- | --- |
| A. Chat like the paper | 100 of the paper | Concat | Sharded, with a simulated user |
| B. Chat | 100 new | List of all parts | Fixed parts, word for word |
| C. Claude Code with a file | the same 100 new | List of all parts | Fixed parts, word for word |

Two arms are cut. "Full" is cut, because Concat gives the same result for new Claude models (101.5% and 101.6% of Full in the update) and has the same parts as Sharded. The tasks of the paper in Claude Code are cut, because models may know them. Concat is also our simple baseline: it is the advice of the paper (section 7.4).

How place A differs from the paper:

| Difference | Why it matters | What we do |
| --- | --- | --- |
| No temperature setting in Claude Code | The main runs used 1.0. We cannot set or see the value | Use repeats for the spread. The paper's test of temperatures is left out |
| The model thinks at the default effort | The limit was 1,000 tokens per answer, 10,000 for o3 and R1 | Keep the default, log version, model id, effort and tokens |
| Simulated user is Haiku 5.5, not GPT-4o-mini | It picks the next part and rewords it | Same prompt (`prompts/user_agent.txt`), same user for all models |
| The chat goes on after a right answer | The paper stops there, so later damage stays unseen | Score both ways, see section 5 |
| Any code counts as an answer | The paper asks a model whether a turn is an answer | Take the last code block, no model |
| Neutral names | The name can give the task away | The function is called `solve` |

Places B and C also differ from A: the signature is in the first message, and no model rewords the parts. So the same words go to all models, both ways and all repeats. C adds the prompt of Claude Code, tools, and a file that keeps the state.

## 4. Tasks
**100 known tasks show whether we get the old result. 100 new tasks answer the question.**

**Tasks of the paper.** `data/sharded_instructions_600.json`, all entries with `task: code`: 45 from HumanEval and 55 from LeetCode contests of May to September 2023. They have 4 to 10 parts, 6.9 on average. All models have probably seen them. Rename only the starter code and the calls in the text. `fibfib` is the only name that a part uses as a call. A blind replace also hits normal words such as "encode", "eat" and "derivative".

**New tasks.** The invented functions in the existing generator have six separate details, one output key each. They do not fit here. The paper says that tasks which can be split into independent pieces do not show the effect, and its translation test agrees (section 7.3). So the new generator `bills.py` makes tasks where **all parts change one number**:

- Turn 1 gives the goal: "Write solve(rows). It returns the bill for a list of orders in whole cents", plus the fields of a row.
- Each later part is one rule, in a fixed mixed order. Examples: "tea costs 12 percent more", "rope from day 17 on does not count", "percent changes for the same row add up", "round each row down to a whole cent before you add the rows up".
- The last two kinds of part are important. The model must guess them early and correct the guess later.

A draft exists. Its self-check passes for 100 tasks each with 8, 16 and 24 parts: every part changes the result in at least 3 of 301 test cases, and no shorter start of the list is already right. The task text is new, but models know the type of task.

## 5. Measure
**Main number: pass rate at the end, one message minus one part per turn, in points.** It is taken for each model and place.

One chat gives two scores, because every turn is graded and the chat always runs to the last part:

- **End:** the last code after all parts. In Claude Code this is the whole folder after the last turn. If the last answer has no code, the code before it counts, because that is what the user has. No code in the whole chat is a fail and is counted apart.
- **Any:** right after at least one turn. This is the score of the paper: `simulator_sharded.py` ends the chat at the first right answer. Compare only this one with the paper's table. "Any" can never be below "end". The difference is code that was right and got broken.

**Argument order.** In the paper a sharded chat never shows the signature, but the tests pass arguments by position. The function name is corrected, the order is not. 39 of the 100 functions take more than one argument. So place A gets two grades: strict like the paper, and "any order", where one fixed order of the arguments must pass all tests. The gap between them is a fault of the test, not of the model. The verdict for A uses "any order" in both ways. The 45 HumanEval tasks have no signature in Concat either.

**The simulated user.** Check each reworded part without a model: the id is a part not yet sent, and all numbers and quoted texts are in it. If not, ask again, three times at most. Then log it. For each failed sharded chat, send the user's real messages as one message in a new chat, three times. If two of three fail too, count the loss as "words", not as "turns". It stays in the main number and is reported apart.

**Which part was lost (new tasks).** Compare a wrong result with the reference that lacks one part. In 60 checked tasks (20 per size) no two parts looked alike. This shows if parts from the middle turns get lost more often.

Verdict, fixed before the run. Range: 95% interval from resampling the tasks. Also show the lowest and highest of the three repeats.

| Verdict | Rule for one model in one place |
| --- | --- |
| Reproduced | Loss of 10 points or more, and the interval is above 0. (Opus 4.6 lost 12.4 against Concat) |
| Weaker | Loss below 10 points, and the interval is above 0 |
| Gone | The interval includes 0, and its upper end is below 5 points |
| Reversed | The whole interval is below 0 |
| Open | Anything else. Say so and do not round it to "gone" |

## 6. Size
| | Sum | Sessions |
| --- | --- | --- |
| Place A | 100 tasks x 2 ways x 3 models x 3 repeats | 1,800 |
| Anchor, place A | 100 x 2 x Sonnet 4.6 x 3 | 600 |
| Places B and C | 100 x 2 places x 2 ways x 3 models x 3 | 3,600 |
| **Full run** | | **6,000** |

Extra: about 7,000 short calls for the simulated user, and three calls for each failed sharded chat in A (about 300 when 10% fail).

**Smallest effect.** With 95% against 90% and three repeats, the variance per task is (0.0475 + 0.09) / 3 = 0.046. Add 0.02 because tasks differ. The standard error is sqrt(0.066 / 100) = 2.6 points, so we see 7 points (2.8 errors, 80% power). At 90% against 80% it is 9. The anchor lost 17 points against Concat, so it is well inside.

**Time: 7 to 9 hours with 8 sessions at once.** In the trial of the rig a file task with 5 to 10 turns took 14 to 33 seconds, about 3 seconds per turn, and one message took 6 to 9. Estimates from that: one message 10 to 12 seconds, place A in turns 55 with the user, new tasks in turns 60 to 90 with 16 to 24 parts. The sum is 58 to 73 hours of session time. Chat was not timed. The weekly limit can spread this over days, so shuffle all cells and finish repeat 1 for everything first.

**Trial: 28 sessions, under half an hour.**

1. Anchor check: one call each to `claude-sonnet-4-6`, `claude-opus-4-6` and `claude-3-7-sonnet-20250219`. Read the served model in the first event.
2. Set the length: new tasks as one message in chat, 8, 16 and 24 parts, 2 tasks, 3 models (18 sessions). Take the shortest length where one of its six runs fails. If none fails, take 24. Only the one-message way is used here, so the choice does not favor a result.
3. New tasks in turns with 16 parts, chat and Claude Code, 3 models (6 sessions).
4. Place A in turns, 3 models and the anchor (4 sessions). Read all four by hand.

## 7. Build
**Tool: the small rig, not promptfoo.** We need the folder after every turn, and a user that reads the last answer. In promptfoo each turn is a call with `resume`, and `copy_working_dir: true` gives each step a fresh copy, so the file of the last turn is gone ([docs](https://www.promptfoo.dev/docs/providers/claude-agent-sdk/)). A script around it would be as long as the rig. Harbor adds nothing without a benchmark in containers.

Files: `bills.py` (new tasks and reference, draft exists), `turns.py` (sessions, one JSON each, resumable), `grade.py` (both scores, both argument orders, lost parts), `report.py` (intervals and verdict).

```sh
# chat (places A and B); each user turn is one JSON line on stdin, send the next after the "result" event
claude -p --model claude-opus-5-6 --tools "" --system-prompt "$(cat lcb_system_prompt.txt)" \
  --setting-sources project --strict-mcp-config --no-session-persistence \
  --input-format stream-json --output-format stream-json --verbose
# Claude Code (place C): the same without --tools and --system-prompt, in a fresh folder with solve.py, plus
#   --dangerously-skip-permissions --disallowedTools "WebSearch,WebFetch,AskUserQuestion,EnterPlanMode,Agent,Task"
```
```json
{"type": "user", "message": {"role": "user", "content": "tea costs 12 percent more"}}
```

- **Checked:** the options against `claude --help` of 2.1.355, the message format against the working rig. The system prompt is `prompts/lcb/lcb_system_prompt.txt`, which the paper uses for all code tasks (`tasks/code/task_code.py`). For the new tasks use it in place B too.
- **Not checked:** whether Claude Code adds its own text (date, folder) to a chat with `--system-prompt`, and whether old models are still served.
- Run place C in a container, because permissions are off. Grade in a container without network and logins.
- Reuse the test runner of the paper (`tasks/code/eval_code.py`), but not its renaming. That replaces the name as plain text in the whole code, so a function called `f` breaks every word with an f. Rename through the syntax tree. Run the whole code block, not only the last function, or helper functions are lost.

## 8. What can go wrong
| Risk | Check |
| --- | --- |
| **Ceiling:** all pass, both ways. The most likely outcome | Length from the trial. If both ways pass 97% or more with 24 parts, write "no loss up to 24 parts" and stop there |
| **Contamination** in place A | Count chats that are right before all parts are given. For new tasks this must be near 0. Compare A with B |
| **Anchor fails:** Sonnet 4.6 shows no loss in "any" and strict | Our setup differs from the paper, and A says nothing about progress. B and C still answer our question. If it is not served, try Opus 4.6 |
| **Grader fault** | Known good code passes, a stub fails, swapped arguments pass only in "any order", each lost part is named. Read 20 fails by hand |
| New rules are unclear | If all three models fail a new task in one message in all repeats, read it. Report with and without it |
| Simulated user drops facts | The checks in section 5. In the paper 96% of the turns gave exactly one full part (Table 5) |
| Session stops at a limit | Run it again. Never grade it as a fail |

**Limits.** The tasks are small functions, one kind of new task, and no change of mind (that is number 2). A result does not cover long sessions in a big repository. For Opus 4.6, database queries (96.3 to 48.6) and tool calls (94.5 to 41.5) lose far more in the update. This plan does not test them.

## 9. Open questions for Jan
None.
