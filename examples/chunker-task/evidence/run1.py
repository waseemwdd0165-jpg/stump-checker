import math

def chunk_markdown(text: str, max_tokens: int = 1500) -> list[str]:
    def toks(s): return math.ceil(len(s.split()) * 1.3)
    def is_head(l):
        m = 0
        while m < len(l) and l[m] == '#': m += 1
        return 1 <= m <= 6 and m < len(l) and l[m] == ' '

    lines = text.split('\n')
    units, i, n = [], 0, len(lines)
    while i < n:
        if lines[i].startswith('```'):
            j = i + 1
            while j < n and not lines[j].startswith('```'): j += 1
            e = min(j + 1, n)
            units.append(('code', lines[i:e])); i = e
        elif lines[i].startswith('|'):
            j = i
            while j < n and lines[j].startswith('|'): j += 1
            units.append(('table', lines[i:j])); i = j
        elif is_head(lines[i]):
            j = i + 1
            while j < n and lines[j].strip() == '': j += 1
            units.append(('head', lines[i:j])); i = j
        elif lines[i].strip() == '':
            j = i
            while j < n and lines[j].strip() == '': j += 1
            units.append(('blank', lines[i:j])); i = j
        else:
            j = i
            while (j < n and lines[j].strip() != ''
                   and not lines[j].startswith(('```', '|')) and not is_head(lines[j])):
                j += 1
            units.append(('text', lines[i:j])); i = j

    merged, k = [], 0            # rule 5/8: keep a heading with its following unit
    while k < len(units):
        if units[k][0] == 'head' and k + 1 < len(units):
            units[k + 1] = (units[k + 1][0], units[k][1] + units[k + 1][1])
        else:
            merged.append(units[k])
        k += 1

    chunks, cur = [], []
    for typ, uls in merged:
        if cur and toks('\n'.join(cur + uls)) <= max_tokens:
            cur += uls; continue
        if toks('\n'.join(uls)) <= max_tokens:
            if cur: chunks.append('\n'.join(cur))
            cur = uls[:]; continue
        if typ in ('code', 'table'):                 # rules 3 & 8: atomic oversized block
            if cur: chunks.append('\n'.join(cur))
            chunks.append('\n'.join(uls)); continue
        if cur: chunks.append('\n'.join(cur)); cur = []
        for l in uls:                                # split plain text only between lines
            if toks('\n'.join(cur + [l])) <= max_tokens:
                cur.append(l)
            else:
                if cur: chunks.append('\n'.join(cur))
                cur = [l]
    if cur: chunks.append('\n'.join(cur))
    return chunks

