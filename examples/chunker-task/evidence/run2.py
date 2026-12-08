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

