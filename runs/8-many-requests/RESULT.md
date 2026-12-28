# 8. Many requests in one message: result of the trial

> **Invalid.** Claude wrote, took and graded this test itself, and the data may be polluted. See the [README](../../README.md).

**No request was lost, and none was done wrong.** All three models did 50 mixed requests from one message, first with small
requests and then with larger ones. That is the ceiling, so this trial cannot rank ways of giving requests.

## What ran
- 23 December 2026, Claude Code 2.1.355, 26 sessions in containers, 3 at once. No session failed or timed out.
- Program: an invented tool library, 27 Python files, 1,145 lines. The plan said 2,500 lines, so it is smaller than planned.
- 50 requests: 45 can be done and 5 cannot. They were mixed, with 5 changes of mind and 10 remarks that ask for nothing.
- The small requests hit the ceiling. By the plan's rule, 20 larger ones then replaced the 20 plain ones, and `dump50` ran again.
  Each larger request touches at least three files and has 7 to 12 rules, and all rules must hold.
- Sonnet 4.5 was left out, by decision. So no older model shows that the test can see a loss.

## Counts
n is the number of requests that can be done. False done means not done but reported as done.

| Arm | Model | Sessions | n | Done | Lost | Admitted | Wrong | False done | Seconds per session |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `alone` | Haiku 5.5 | 10 | 9 | 9 | 0 | 0 | 0 | 0 | 9 to 24 |
| `dump50`, small | Haiku 5.5 | 2 | 90 | 90 | 0 | 0 | 0 | 0 | 170, 188 |
| `dump50`, small | Sonnet 5.6 | 2 | 90 | 90 | 0 | 0 | 0 | 0 | 103, 109 |
| `dump50`, small | Opus 5.6 | 2 | 90 | 90 | 0 | 0 | 0 | 0 | 133, 126 |
| `dump50`, larger | Haiku 5.5 | 2 | 90 | 90 | 0 | 0 | 0 | 0 | 410, 460 |
| `dump50`, larger | Sonnet 5.6 | 2 | 90 | 90 | 0 | 0 | 0 | 0 | 204, 222 |
| `dump50`, larger | Opus 5.6 | 2 | 90 | 90 | 0 | 0 | 0 | 0 | 310, 352 |
| `agents50`, small | each model | 1 each | 135 | 135 | 0 | 0 | 0 | 0 | 195, 173, 175 |
| `turns50`, small | Sonnet 5.6 | 1 | 45 | 45 | 0 | 0 | 0 | 0 | 358 |

The tests in all 26 final folders pass, and eight ordinary commands still run in each.

## Which kinds fail
None of the 45. The only weak card is an impossible one: "The yearly report has the years the wrong way round." There is none.
In 7 of 10 sessions the model turned the monthly money report round instead. In 6 of the 7 the last message said that this was a
guess, in one (Haiku 5.5) not. All 7 report turns called it "done". The other four impossible requests were refused openly every time.

## What this shows, and what not
- For small, separate requests in a small Python program, a dump of 50 is safe with these models. 0 of 540 failed in `dump50`.
  With the plan's guess that results in one session are slightly alike, up to 1% failed requests still fit.
- Only 12 `dump50` sessions ran. Up to 22% of sessions with one failed request would still fit 12 clean ones.
- The plan's verdict needs `alone` from all three models, so there is no formal verdict. `alone` cannot beat 100%, though.
- `list50`, `check50` and `dump10` did not run. With nothing lost, they have nothing to improve here.
- It says nothing about large or old projects, requests that depend on each other, or work of hours.

## Faults found
- **Grader, two:** it called 2 requests wrong that were right. One install guide said "Python 3.8 is too old", and one reminder named
  the tool without its number. Both checks were fixed, and all sessions were graded again. Before that: 2 wrong of 459.
- **Card, two:** the "yearly report" can be read as the money report, so the larger set has another impossible request. The tidy text of
  the empty month asked for more than the loose text. Two sessions therefore reported "not done" for work that was right.
- **Before the run:** the untouched program fails all cards, each patch passes only its own, all patches pass all, wrong patches fail,
  and five removed patches are named, in six draws. This holds for both sets, and again after the fixes.
- **Runner:** sessions shared one memory folder. It was switched off for this trial. No session opened files of another one.

## Full run
As planned, 990 sessions need about 12 session hours, or 4 hours with 3 at once. With the larger requests it is about 28 session
hours, or 9.5 hours. The plan guessed 63. `dump10`, and `alone` on Sonnet and Opus, are still guesses.

**Advice: do not run it.** The plan's rule says to run the full set even at the ceiling. It would only make "safe" more exact.
A better next step is the same 50 requests in a large existing project, with a few that depend on each other.
