"""Every text passed to tr() (Python) or tr() / .tr() (R) must be in translations.json, in English and Portuguese, with the same
{placeholders}. Run by the build. Usage: python tests/check_translations.py [--list]"""
import ast, json, os, re, sys
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."); P = os.path.join(R, "usvtools/inst/python")
keys = {}
def py(path):
    t = ast.parse(open(path, encoding="utf-8").read()); consts = {}
    for n in ast.walk(t):
        if isinstance(n, ast.Assign) and isinstance(n.targets[0], ast.Name) and isinstance(n.value, (ast.Constant, ast.Tuple)): consts[n.targets[0].id] = n.value
        if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id in ("tr", "tr_en", "UserError") and n.args:
            a = n.args[0]; a = consts.get(a.id, a) if isinstance(a, ast.Name) else a
            if isinstance(a, ast.Constant): keys.setdefault(a.value, os.path.basename(path))
    for c in ast.literal_eval(consts["COLUMNS"]) if "COLUMNS" in consts else (): keys.setdefault(c, "COLUMNS")
    for n in ast.walk(t):                                                # texts listed first and translated in a loop: tr(txt)
        if isinstance(n, ast.For) and isinstance(n.target, ast.Tuple) and n.target.elts[0].__dict__.get("id") == "txt":
            for txt, _ in ast.literal_eval(n.iter): keys.setdefault(txt, os.path.basename(path))
def r(path):
    s = open(path, encoding="utf-8").read(); q = r'"((?:[^"\\]|\\.)*)"'
    for m in re.finditer(r"(?<![\w.])\.?tr\(\s*" + q, s): keys.setdefault(json.loads('"' + m.group(1) + '"'), os.path.basename(path))
    for m in re.finditer(r"nm\(c\(([^)]*)\),\s*c\((.*?\"\s*)\)\),\s*selected", s, re.S):
        for x in re.findall(q, m.group(2)): keys.setdefault(x, os.path.basename(path))
py(os.path.join(P, "usvdetect.py")); py(os.path.join(R, "usv_app/usv_gui.py")); r(os.path.join(R, "usvtools/inst/app/app.R"))
for f in os.listdir(os.path.join(R, "usvtools/R")): r(os.path.join(R, "usvtools/R", f))
for k in ("listo", "convertido", "convertir", "no_se_puede"): keys.setdefault(k, "estado")
if "--list" in sys.argv: print("\n".join(f"{json.dumps(k, ensure_ascii=False)}" for k in keys)); sys.exit()
T = json.load(open(os.path.join(P, "translations.json"), encoding="utf-8")); ph = lambda s: sorted(re.findall(r"\{(\w+)\}", s)); bad = []
for k in keys:
    for l in ("en", "pt"):
        v = T.get(k, {}).get(l)
        if not v: bad.append(f"missing {l}: {k!r} ({keys[k]})")
        elif ph(v) != ph(k): bad.append(f"placeholders differ {l}: {k!r} -> {v!r}")
bad += [f"not used: {k!r}" for k in T if k not in keys]
print("\n".join(bad) if bad else f"translations ok: {len(keys)} texts, es / en / pt"); sys.exit(bool(bad))
