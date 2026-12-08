# stump-checker: a Claude skill that grades AI code answers by running them

When you try to "stump" a model, write evals, or review AI-generated code, you get a prompt with numbered rules and one or more answers. Reading the code and guessing is slow and misses bugs. This skill makes the AI grade each answer rule by rule, **by running the code**, and back every verdict with an input and output a reviewer can reproduce.

## What it does
1. Extracts each run's final code, unchanged.
2. Runs the response's own tests and reports k of n. It spots tests that can't fail, and tests whose expected value is wrong.
3. Writes its own edge cases per rule (empty input, exact boundary, rule collisions, leftover state) and fuzzes, then shrinks failures to one line.
4. Gives Met / Not met per rule per run, with the quoted input and the wrong output.
5. Separates model failures from **prompt gaps** (rules that collide, undefined input formats).
6. Checks the response's own claims against the results.
7. Writes the outcome, the failure types and a short reviewer paragraph.

## Install
- **Claude Code:** copy `stump-checker/` to `~/.claude/skills/` (or `.claude/skills/` in a project).
- **Claude.ai:** zip the `stump-checker/` folder and upload it under Settings → Capabilities → Skills.

## Use
Paste the prompt and the responses and ask: *"Grade these runs against the prompt's rules."* The skill triggers on its own.

## Real example
`examples/chunker-task/` holds a real messy input: a 10-rule Markdown-chunker prompt and two model answers with tests. `report.md` is the skill's actual output, and `evidence/` holds the scripts it wrote and ran.

What it found:
- Run 1 duplicates text and returns `['']` for empty input, and 3 of its own 5 tests fail.
- Run 2 wrote 6 test cases when the prompt asked for 5. I missed this when I graded by hand.

## What changed after testing
I ran the skill on three real tasks, then fixed what it got wrong:
- **Counted asserts instead of test cases.** It now counts scenarios, as the prompt means "N tests".
- **Failed the model for text lost in copy-paste.** Missing parts are now marked "Not in input" and the skill asks for the full response.
- **Blamed the model for its own test artifacts** (an unclosed fence it created). These are now listed as prompt gaps or artifacts.
- **Quoted huge fuzzer inputs.** It now shrinks each failure to the smallest one-line input.
- **Treated a wrong expected value as a code bug.** A broken test is now reported as a broken test.
