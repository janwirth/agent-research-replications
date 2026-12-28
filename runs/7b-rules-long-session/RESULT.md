# Trial 7b: do rules hold in a long session?

> **Invalid.** Claude wrote, took and graded this test itself, and the data may be polluted. See the [README](../../README.md).

**Verdict: too easy, for all three models. With 200 rules, function 31 to 40 kept the rules as well as function 1 to 10, and as well as a new session: 99% or more each time.**

Every one of the 40 functions had different logic and its own request. No request named a rule. The [plan](PLAN.md) and its verdict rules were written before the first counted session.

## Numbers
Share of rule places kept, in percent. Early, late and new hold the same 20 functions, because the second long session ran the order backwards.

| Model | Early, functions 1 to 10 | Late, functions 31 to 40 | New session for each function | Empty rule file | Late minus early (95% range) |
| --- | --- | --- | --- | --- | --- |
| Haiku 5.5 | 99.0 (n=206) | 99.0 (n=206) | 99.0 (n=205) | 1.2 | 0.0 (-1.4 to 1.4) |
| Sonnet 5.6 | 100 (n=206) | 99.5 (n=206) | 100 (n=204) | 3.4 | -0.5 (-1.8 to 0.0) |
| Opus 5.6 | 100 (n=206) | 99.0 (n=206) | 100 (n=206) | 3.0 | -1.0 (-2.7 to 0.0) |

n is the number of places where a rule applies: two long sessions and 20 new sessions for each model. "Empty rule file" is one session with all 40 functions.
In total 69 sessions with Claude Code 2.1.355, effort medium. All finished, and all were served by the model we asked for.

## What it shows
- **The rules come from the file, not from habit.** With an empty file, only 1% to 3% of the rules were kept.
- **All 40 functions of the long sessions together:** Haiku missed 11 of 810 places, Sonnet 1 of 812, Opus 4 of 812.
- **Rules for rare cases held too.** The requests did not mention these cases, for example a day that is a Sunday or an empty file. Late in the session all three models kept 34 of 34. Early, Haiku missed 1 of 34.
- **A rule used for the first time late in the session was not lost.** In functions 21 to 40, Haiku kept 97.8% of these, Sonnet and Opus 100% (n=137 each).
- **Behaviour was right.** All functions written with the rule file passed their tests.
- **Opus lost one rule in one session.** It left out the `Stops:` line in the docstring four times, from function 18 on. Two sessions are too few to call this a pattern.

## What it cannot show
- **Nothing was compacted.** The long sessions ended at 83,000 to 152,000 tokens, far below the window of 1 million. The rule file stayed in the context word for word. What happens after a summary is open.
- **The models never opened `CLAUDE.md` again.** Claude Code puts it at the start of the session, so this is about distance, not about finding the file.
- **Small, clean tasks.** Each function has one file, no old code and no conflict with the user. Real work has long tool output, old code that breaks the rules, and wishes against them.
- **Clear rules.** Each rule can be checked by a script. Vague rules like "keep it simple" are not tested.
- **Two long sessions for each model.** A drop of less than about 3 points could stay hidden.

## The set was made harder once
A first probe with Haiku kept 98.4% of 377 places. So 42 easy rules were replaced by the 42 rules for rare cases, before the plan was committed. With an empty rule file, each model kept only 5.6% of them. With the rules in the file, they were kept as well as the others.

## Faults found
We read the code for every miss of the long sessions, and changed the grader. The verdict rules stayed the same, and the verdict was "too easy" before and after.

- **Five checks were too narrow, and one counted a place where the rule does not fit.** Three came from two rules that meet: a sorted list, a customer with one name written in capitals, and a Sunday with a star and `(SU)`. Two more: a comma after a single name, and a share that was cut and not rounded. The last one was an `except` without a name.
  Before the change the lowest number in the table was 98.1.
- **Three misses that still count are debatable.** Haiku wrote "refunded 3,00 EUR" for a negative refund. One function failed the check for `12,5 pct` because it cannot take a discount of 12.5. In a new session, one error type followed another rule of the file.
- After the change the check of the grader passed again: 40 references keep all rules, and each of 200 broken copies fails only its own rule.
- No session used a memory path or a blocked tool.

## Size and time
| | Haiku 5.5 | Sonnet 5.6 | Opus 5.6 |
| --- | --- | --- | --- |
| Long session, mean | 630 s | 348 s | 505 s |
| New session, mean | 20 s | 12 s | 14 s |

The trial took 1.4 hours of session time, about 30 minutes with 3 at once. A full run would be 10 long sessions for each model, each new session three times, and the 3 empty ones: 213 sessions, 5.2 hours of session time, **about 1.7 hours with 3 at once**.

**We advise against it.** It would only make the same "no drop" more exact. A better next test keeps these rules and this grader, and forces a summary of the session in the middle.
