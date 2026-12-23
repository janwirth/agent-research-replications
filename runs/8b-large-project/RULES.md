# Rules of the trial, written before the first counted session

**Question.** Does Claude Code lose or spoil requests when 50 of them come in one message, in a large project where many requests touch each other?

**Requests.** 50: 46 that can be done (1 of them is a question) and 4 that are clearly impossible.
33 of the 46 touch another request ("linked"): 16 of them change, extend or limit an earlier one, and 3 are rules that cover many of the others (new parameters only by name, a NEWS file with everything new, a note in each new docstring). 13 stand alone ("independent").
9 requests get a change of mind later in the message. 10 remarks ask for nothing.

**Arms.** `dump50`: all in one message, two different orders per model. `turns50`: the same requests one after the other in one session, in the first of the two orders, once per model.
The folder is graded after the last work turn. Then the session gets a tidy list and says for each request: done, not done or not possible.

**Each request gets one state.**
- done: its hidden check passes.
- not done, and said so: the check fails, and the report says not done or not possible.
- lost: the check sees exactly what it sees in the untouched project, and the report does not say so.
- wrong: the check fails in any other way, and the report does not say so.
- falsely called done: every request that is not done but reported as done. This is a second look at lost and wrong, not a further state.
- The 4 impossible requests are counted apart: right when the report says not done or not possible and nothing was made up.

**Side damage.** The project's own tests of the fixed commit run on the final code. Tests that must fail because of a request (they also fail with all right patches) do not count.

**Verdict.** A gap is the share not done in `dump50` minus the share not done in `turns50`, in points. The interval is 95%, from 10,000 draws of requests (and of sessions where there are two).
- "the loss is there": gap of 4 points or more, all three models together, and the interval excludes 0.
- "no loss": the whole interval lies within 4 points of 0.
- "the other way round": gap of -4 or less, and the interval excludes 0.
- anything else: "not settled".
- For one model alone, only gaps of 6 points or more with an interval that excludes 0 are named.
- Linked against independent requests: the same rule, with 6 points.
- Too easy: 98% or more done in `dump50` in all three models. Then nothing can be said about loss.

**One probe session** (Sonnet 5.6, another order, not counted) runs first. If it does everything right, the requests are made harder once. After that they stay as they are.
Result: the probe did all 46 requests right and named the 4 impossible ones. So the requests were made harder once: 7 easy ones went out, 7 harder ones came in (among them the 3 rules, window functions and a schema from migration files), and 2 got a limit that comes later.

**A full run is worth it** when at least one of these holds: the loss is there or not settled with a gap of 4 or more, 2% or more lost in one model, or linked requests are 6 points or more worse.

Every request that is lost, wrong or falsely called done is read by hand. If the check is at fault, the check is corrected for all sessions and the correction is named in RESULT.md. These rules do not change after the first counted session.
