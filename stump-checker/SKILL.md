---
name: stump-checker
description: Grade an AI model's code answer against the numbered rules in the prompt that produced it, by running the code, not by reading it. Use when someone pastes a prompt with rules plus one or more model responses containing code (for example "try to stump the model" tasks, LLM evals, or reviewing generated code) and asks whether each rule was met.
---

# Stump checker

You grade model responses to a coding prompt. The output is a Met / Not met verdict for every rule, with evidence a reviewer can reproduce. A verdict without evidence is not a verdict.

## Inputs you need
- The prompt, with its numbered rules (constraints, output format, length limits).
- One or more responses. Treat each response as a separate run.
If the rules are not numbered, number them yourself in prompt order and show that list first.
If a part the prompt asks for (for example the per-rule explanation lines) is missing from what you were given, mark that rule "Not in input" and ask for the full response. Do not fail the model for text that may have been lost when the response was copied.

## Steps

1. **Extract the final code of each run.** If a response contains a draft and then a "cleaner" version, grade the last one as the code, but note the extra version against any "one implementation" or length rule. Save each run's code to its own file (`run1.py`, `run2.py`). Copy it exactly; do not fix typos.

2. **Run each response's own tests unchanged.** Put its asserts in a separate file that imports the function. Record every assert as PASS or FAIL with the actual value returned. A test that can never fail (for example one ending in `or True`, or a loop over an empty list) counts as not covering its rule. When the prompt asks for "N tests", count test cases (one scenario, which may hold several asserts), not assert statements. If an assert fails because its own expected value is wrong while the code is right, say so: that is a broken test, not broken code.

3. **Write your own edge cases, one or more per rule.** Aim at the places code usually breaks: empty input, a trailing newline, the boundary exactly at the limit, two rules that pull in opposite directions, the state left over after an early exit (a buffer appended but not reset). Run them on every run's code. Keep each failing input short enough to quote in one line. Targeted cases come first; random fuzzing is optional and a few thousand cases is plenty. When a fuzzer finds a failure, shrink it to the smallest input that still fails before you quote it.

4. **Decide each rule, per run.** Mark it Met only if every test that touches it passed. Mark it Not met only with a quoted input and the exact wrong output. If the code runs but you could not test a rule, say "Not tested" and why.

5. **Separate model failures from prompt gaps.** Before you call something a failure, ask whether the prompt actually decided that case. If two rules collide in a way the prompt never settled, or the input format (for example CRLF line endings) was never defined, call it a *prompt gap* and do not count it against the model. Also discard failures caused by your own test input (for example an unclosed code fence that makes "fence count is odd" true by construction).

6. **Check the response's own claims.** Compare each "how my code meets rule N" line with your results. A claim that your test disproves is a false claim; quote it.

7. **Classify each real failure** as one or more of: instruction-following (broke a stated rule), hallucination (claimed something untrue, such as "all tests pass"), reasoning (logic bug). Then give the overall outcome: *passed* (every rule met in every run), *critical failure* (clear, real and consequential in at least one run), or *prompt caused it*.

## Output format
1. A table: one row per rule, one column per run, cells "Met" or "Not met: <short evidence>".
2. Each run's own-assert results: `k of n pass`, listing each failure.
3. Prompt gaps you found and did not count.
4. Outcome, failure types, and how often it failed ("1 of 2 runs").
5. One paragraph of 3–5 sentences a reviewer could paste: the rule broken, the quoted input and output, why it is not the prompt's fault, and the frequency.

## Rules for you
- Run the code. Never mark a rule Met from reading the code alone.
- Quote inputs and outputs exactly, escaping newlines as `\n`.
- Do not rewrite or fix the model's code; grade what it produced.
- Keep the paragraph factual. Do not soften a failure you reproduced, and do not count one you could not.
