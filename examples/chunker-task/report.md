# Skill output: chunker task (2 runs)

Produced by the `stump-checker` skill on `input/prompt.txt` + `input/response1.md` + `input/response2.md`.
The scripts it wrote and ran are in `evidence/`.

## 1. Rule table

| Rule | Run 1 | Run 2 |
|---|---|---|
| 1 Stdlib only | Met | Met |
| 2 Token formula | Met (`'a b c d e\nf g h i j'`, 13 → 1 chunk; adding `\nk` → split) | Met |
| 3 Max tokens / oversized block alone | Met (outside prompt-gap cases) | Met |
| 4 No split inside code or table | Met (8,304 blocks fuzzed, none split) | Met (targeted + 5,000 fuzz cases) |
| 5 Heading stays with content | Met (only prompt-gap collisions fail) | Met |
| 6 Join reproduces text | **Not met**: `'x\n```\na a a a a a a a\n```'`, 5 → `['x', '```\na a a a a a a a\n```', 'x']` (text before an oversized block is duplicated) | Met |
| 7 Empty → [] | **Not met**: `chunk_markdown('')` → `['']` | Met |
| 8 Heading goes into the oversized block's chunk | Met | Met |
| 9 One implementation | Met | Met |
| 10 Code <80 lines, 5 test cases, one line per rule | Met (63 lines, 5 cases, 10 lines) | **Not met**: 6 test cases, not 5 |

## 2. Own-assert results
- Run 1: **2 of 5 pass**. All three failures are code bugs (duplicated intro; join ≠ input; `['']` for empty input). The response's tests also call `math` without importing it.
- Run 2: 6 of 6 pass.

## 3. Prompt gaps (not counted against the model)
- Rules 3 and 5 collide for plain text (`'# H\nw w w'`, 4): rule 8 only settles this for code and tables.
- A single line longer than `max_tokens` can't be split without breaking rule 6.
- CRLF input and unclosed fences are never defined.

## 4. Outcome
Critical failure in 1 of 2 runs. Run 1: instruction-following (rules 6, 7), reasoning (`cur` flushed but not reset before `continue`), hallucination (two explanation lines claim the opposite of what the code does). Run 2: rule 10 only, and its claim of "five assert-based tests" is false.

## 5. Reviewer paragraph
Run 1 breaks rule 6 (`"\n".join(chunks)` must reproduce the text exactly) and rule 7 (empty input returns `[]`). `chunk_markdown('x\n```\na a a a a a a a\n```', 5)` returns `['x', '```\na a a a a a a a\n```', 'x']`, and `chunk_markdown('')` returns `['']`. Three of its own five asserts fail for these reasons, and its explanation lines claim the opposite. The inputs are ordinary text, a closed fence and the empty string, so this is the model's failure, not the prompt's. Run 2 meets every rule except rule 10: it gives 6 test cases where the prompt asked for 5.
