```python
import math
import re


def chunk_markdown(text: str, max_tokens: int = 1500) -> list[str]:
    def tok(words: int) -> int:
        return math.ceil(words * 1.3)

    if text == "":
        return []
    lines = text.split("\n")
    head = re.compile(r"#{1,6} ")
    segs, i, n = [], 0, len(lines)          # (lines, is_heading, atomic)
    while i < n:
        if lines[i].startswith("```"):       # fenced code block: never split
            j = i + 1
            while j < n and not lines[j].startswith("```"):
                j += 1
            j = min(j + 1, n)
            segs.append((lines[i:j], False, True))
            i = j
        elif lines[i].startswith("|"):      # table: consecutive '|' lines
            j = i
            while j < n and lines[j].startswith("|"):
                j += 1
            segs.append((lines[i:j], False, True))
            i = j
        else:
            segs.append(([lines[i]], bool(head.match(lines[i])), False))
            i += 1
    groups, k = [], 0                       # merge headings with what follows
    while k < len(segs):
        g = list(segs[k][0])
        k += 1
        while True:
            last = next((l for l in reversed(g) if l.strip()), None)
            if last is None or k >= len(segs) or not head.match(last):
                break
            while k < len(segs) and segs[k][0] == [""]:
                g.append("")
                k += 1
            if k >= len(segs):
                break
            g.extend(segs[k][0])
            k += 1
        groups.append(g)
    chunks, cur, curw = [], [], 0            # greedy packing by token budget
    for g in groups:
        w = sum(len(l.split()) for l in g)
        if cur and tok(curw + w) > max_tokens:
            chunks.append("\n".join(cur))
            cur, curw = [], 0
        cur.extend(g)
        curw += w
    if cur:
        chunks.append("\n".join(cur))
    return chunks

```

Tests given by the model:
```python
assert chunk_markdown("") == []
doc = "# H\n\nalpha beta gamma\n\n| a | b |\n| 1 | 2 |\n\n\ntext here"
assert "\n".join(chunk_markdown(doc, 7)) == doc
big = "```\n" + " ".join(["w"] * 100) + "\n```"
assert chunk_markdown(big, 10) == [big]
doc4 = "intro words\n\n```\ncode line one\ncode line two\n```\nafter"
cs4 = chunk_markdown(doc4, 5)
assert "\n".join(cs4) == doc4 and all(c.count("```") % 2 == 0 for c in cs4), cs4
doc5 = "aaa bbb ccc ddd\n\n# H\n\nbody text"
cs5 = chunk_markdown(doc5, 7)
assert cs5[1] == "# H\n\nbody text" and not cs5[0].rstrip().endswith("# H"), cs5
doc8 = "# Title\n\n| a | b |\n| c | d |\n| e | f |"
assert chunk_markdown(doc8, 4) == [doc8], chunk_markdown(doc8, 4)
```

Rule-by-rule notes:

Only math and re from the standard library are imported; no network or third-party code is used.
tok implements exactly math.ceil(len(s.split()) * 1.3), and because str.split() treats \n like any whitespace, word counts are additive per line, so accumulating per-line counts gives the exact count of the joined chunk.
An atomic code/table group that alone exceeds max_tokens is still placed in a (then oversized) chunk of its own, since the if cur and ... guard only flushes when something is already open — it is never split.
Fenced blocks and tables are captured as single atomic segments before packing, so no chunk boundary can ever be inserted inside them.
The merge loop absorbs a heading line, any blank lines after it, and the following content (recursively, if that content is another heading), so only the final chunk can end with a heading or heading-plus-blanks.
The text is split with text.split("\n"), all lines are distributed into chunks unchanged in order, and chunks are joined with "\n", so "\n".join(chunks) == text always holds.
text == "" returns [] immediately.
When a heading is followed by blank lines and then an oversized code block or table, the merge loop has already glued heading + blanks onto that atomic block, producing one oversized chunk and honoring rule 5 over rule 3.
Only one implementation is given; there are no drafts or alternative versions.
The output consists of one function, five assert-based tests covering rules 3–8, and these per-rule explanations.
