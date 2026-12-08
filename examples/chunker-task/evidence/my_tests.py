import math, re, sys, importlib, random
HEAD = re.compile(r"#{1,6} ")
def toks(s): return math.ceil(len(s.split()) * 1.3)

def blocks(lines):
    """line spans [i, e) of fenced blocks and tables in the original text"""
    out, i, n = [], 0, len(lines)
    while i < n:
        if lines[i].startswith("```"):
            j = i + 1
            while j < n and not lines[j].startswith("```"): j += 1
            e = min(j + 1, n); out.append((i, e, j < n)); i = e
        elif lines[i].startswith("|"):
            j = i
            while j < n and lines[j].startswith("|"): j += 1
            out.append((i, j, True)); i = j
        else: i += 1
    return out

def check(text, mt, chunks):
    """returns list of (rule, msg, is_gap)"""
    errs = []
    if text == "":
        if chunks != []: errs.append((7, f"returned {chunks!r}", False))
        return errs
    if "\n".join(chunks) != text:
        errs.append((6, f"join gives {'\n'.join(chunks)!r}", False)); return errs
    lines = text.split("\n")
    bl = blocks(lines)
    # chunk line ranges
    rng, s = [], 0
    for c in chunks:
        k = c.count("\n") + 1; rng.append((s, s + k)); s += k
    cuts = {e for _, e in rng[:-1]}
    for (a, e, closed) in bl:
        for c in cuts:
            if a < c < e: errs.append((4, f"cut at line {c} inside block lines {a}-{e}", not closed))
    for idx, c in enumerate(chunks):
        cl = c.split("\n")
        if idx < len(chunks) - 1:
            nb = [l for l in cl if l.strip()]
            if nb and HEAD.match(nb[-1]): errs.append((5, f"chunk {idx} ends with heading: {c!r}", False))
        if toks(c) > mt:
            a, e = rng[idx]
            # strip leading headings / blank lines (rule 8 allowance)
            p = a
            while p < e and (lines[p].strip() == "" or HEAD.match(lines[p])): p += 1
            hasblock = any(ba == p and be == e for ba, be, _ in bl)
            if hasblock: continue
            body = [l for l in lines[p:e]]
            # prompt gap: oversize caused only by one unsplittable line (+ its headings) 
            gap = len(body) == 1
            errs.append((3, f"chunk {idx} has {toks(c)} tokens > {mt}: {c!r}", gap))
    return errs

CASES = [  # (name, text, max_tokens)
 ("r7 empty", "", 10),
 ("r7 empty small max", "", 1),
 ("r6 single newline", "\n", 10),
 ("r6 trailing newline", "a b\n", 10),
 ("r6/r3 text then oversized code", "x\n```\na a a a a a a a\n```", 5),
 ("r6 text, blank, oversized code, text", "x\n\n```\na a a a a a a a\n```\ny", 5),
 ("r6 text then oversized table", "x\n| a a a a a a |", 5),
 ("r3 plain paragraphs over limit", "a b c\nd e f\ng h i\nj k l", 5),
 ("r3 boundary exactly at limit", "a b c d e f g h i j", 13),
 ("r3 boundary one over", "a b c d e f g h i j k", 13),
 ("r4 code not split", "w w\n```\na a\nb b\n```\nz z", 4),
 ("r4 table not split", "w w\n| a |\n| b |\n| c |\nz", 4),
 ("r4 pipe inside code", "```\n| x |\n```\n| y |", 3),
 ("r4 unclosed fence", "a\n```\nb b b\nc c c", 4),
 ("r5 heading blank text", "aaa bbb ccc ddd\n# H\n\n\nbody text", 7),
 ("r5 heading at doc end", "aaa bbb\n# H", 3),
 ("r5 heading chain", "x x x\n# A\n## B\n\ntext", 7),
 ("r5 heading then long paragraph", "intro\n# H\nw w\nw w\nw w", 4),
 ("r5 heading + whitespace-only line", "aaa bbb ccc\n# H\n   \nbody", 5),
 ("r5 not a heading (no space)", "#tag\nx", 1),
 ("r5 seven hashes not heading", "aaa bbb\n####### x\ny", 3),
 ("r8 heading blank oversized code", "intro\n# H\n\n```\na a a a a a a\n```\nafter", 4),
 ("r8 heading oversized table", "intro\n## H\n| a a a a a |\nend", 4),
 ("r8 heading at start oversized code", "# H\n\n```\na a a a a\n```", 3),
 ("gap heading+line oversize", "# H\nw w w", 4),
 ("gap single long line", "a b c d e f", 3),
 ("CRLF", "# H\r\n\r\ntext\r\n", 3),
]

def run(k, fuzz=3000):
    f = importlib.import_module(f"run{k}").chunk_markdown
    print(f"===== run{k}")
    for name, t, mt in CASES:
        try:
            ch = f(t, mt)
        except Exception as e:
            print(f"ERROR {name}: {t!r} mt={mt} -> {type(e).__name__}: {e}"); continue
        errs = check(t, mt, ch)
        tag = "OK  " if not errs else ("GAP " if all(g for *_, g in errs) else "FAIL")
        print(f"{tag} {name}: f({t!r}, {mt}) -> {ch!r}")
        for r, m, g in errs: print(f"      rule {r}{' (gap)' if g else ''}: {m}")
    # fuzz
    rnd = random.Random(1)
    pieces = ["", "", "word", "a b c", "x y", "# H", "## T", "```", "| a |", "| b c |", "   ", "#x"]
    fails = {}
    for _ in range(fuzz):
        t = "\n".join(rnd.choice(pieces) for _ in range(rnd.randint(0, 10)))
        mt = rnd.randint(1, 8)
        try: ch = f(t, mt)
        except Exception as e: fails.setdefault("exc", (t, mt, repr(e))); continue
        for r, m, g in check(t, mt, ch):
            key = (r, g)
            if key not in fails or len(t) < len(fails[key][0]): fails[key] = (t, mt, m)
    print("fuzz shortest failures:")
    for key, v in sorted(fails.items(), key=lambda x: str(x[0])): print("  ", key, v)

for k in sys.argv[1:]: run(k)
