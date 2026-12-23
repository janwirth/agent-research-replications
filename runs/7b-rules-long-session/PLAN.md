# Plan: do rules hold in a long session?
Written before the first counted session. The harder arm C of [number 7](../7-many-instructions/RESULT.md).

**Question:** a rule file with 200 rules is read once at the start. Does the model still keep the rules at function 40, or does it lose them on the way?

## Setup
- **40 functions with different logic**, one request for each, in one session. Each request names only what the function does, never a rule.
- **200 rules in `CLAUDE.md`.** Each fits only some functions: 130 fit one function, one fits 23. There are 410 places where a rule applies.
  42 rules are for special cases that the request does not mention, for example a day that is a Sunday, or an empty file. We call them rules for rare cases.
- **Models:** Haiku 5.5, Sonnet 5.6, Opus 5.6, effort medium.

| Arm | Sessions |
| --- | --- |
| Long: 40 functions in one session, 200 rules | 2 for each model. The second runs the order backwards, so functions 1 to 10 and 31 to 40 swap places |
| New: one function in one session, 200 rules | 20 for each model: the ten functions at each end of the order |
| Empty: 40 functions in one session, empty `CLAUDE.md` | 1 for each model, to see what is kept by habit |

## Grading
A script checks each rule on the file as it was right after its turn, and tests the behaviour. A reference passes all. For each rule, a broken copy fails that rule and no other.
A rule that has no place in the code that was written (for example no `while`) does not count.

## Verdict rules
Main number: the share of rule places kept, for each model. "Early" is functions 1 to 10, "late" is 31 to 40, over both long sessions. So early, late and new hold the same 20 functions.
Ranges: 95%, from a bootstrap over the 20 functions.

| Verdict | When |
| --- | --- |
| Rules fade | Late is at least 5 points under early and at least 5 points under new, and both ranges exclude zero |
| Rules hold | Late is less than 5 points under early and under new, and both ranges stay above -10 points |
| Too easy | New and late are both at 97% or more |
| Open | Everything else |

"Too easy" wins over "hold". Second numbers, without a verdict: the same for rare cases only, for places that the model does not keep by habit, and for rules used for the first time against rules used before in the session.

## The probe
One Haiku session with an easier rule set kept 98.4% (371 of 377 places), so it was at the ceiling. The rules for rare cases were added after that, in place of 42 easy rules. The probe does not count.
