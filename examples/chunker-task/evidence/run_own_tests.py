# Runs a response's own asserts unchanged, statement by statement, so every assert is recorded.
import ast, sys, importlib, math
k = sys.argv[1]
mod = importlib.import_module(f"run{k}")
src = open(f"own_tests{k}.src", encoding="utf-8").read()
tree = ast.parse(src)
ns = {"chunk_markdown": mod.chunk_markdown, "math": math}  # math: test harness import only
n = p = 0
for st in tree.body:
    code = compile(ast.Module([st], []), "<t>", "exec")
    seg = ast.get_source_segment(src, st)
    if isinstance(st, ast.Assert):
        n += 1
        try:
            exec(code, ns); p += 1; print("PASS:", seg.splitlines()[0][:90])
        except AssertionError as e:
            print("FAIL:", seg.splitlines()[0][:90], "| msg:", repr(e.args[0] if e.args else None))
        except Exception as e:
            print("ERROR:", seg.splitlines()[0][:90], "|", type(e).__name__, e)
    else:
        exec(code, ns)
print(f"{p} of {n} pass")
