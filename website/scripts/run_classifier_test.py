"""Run the installed classifier (accurate: 4 model sets, and fast: 1) on the 18 C3188 test recordings (GPU) and
save the per-recording subtype counts next to the manual ones -> website/data/classify_counts.csv"""
import os, sys, pandas as pd
ROOT = os.path.expanduser("~/Dropbox/Projects/SqueakID"); TD = os.path.expanduser("~/Dropbox/Projects/rat_usv_training_data")
sys.path.insert(0, os.path.join(ROOT, "usvtools/inst/python")); import usvdetect as u
M = os.path.join(ROOT, "usvtools/dist/modelos_usv"); W = os.path.join(ROOT, "website/data")
rec = pd.read_csv(os.path.join(TD, "data/processed/recordings.csv")); cal = pd.read_csv(os.path.join(TD, "data/processed/calls.csv"))
fl = sorted(rec["sound.files"][(rec.source == "c3188") & (rec.split == "test")])
paths = [os.path.join(TD, "data/raw/audio/c3188", f) for f in fl]
inv = {v: k for k, v in u.LAB_ES.items()}; rows = []
for mode, n in (("accurate", None), ("fast", 1)):
    o = os.path.expanduser(f"~/perch_work/website_classify_{mode}")
    if not os.path.exists(os.path.join(o, "all_calls.csv")): u.run(paths, o, M, classify=True, n_models=n, device="cuda")
    a = pd.read_csv(os.path.join(o, "all_calls.csv")); print(a.columns.tolist()[:8])
    fcol = [c for c in a.columns if c in ("archivo", "sound.files", "file")][0]; scol = [c for c in a.columns if c in ("subtipo", "subtype")][0]
    a["subtype"] = a[scol].map(lambda s: u.LAB_ES.get(s, s))
    for (f, s), n_ in a.groupby([fcol, "subtype"]).size().items(): rows.append({"recording": f, "subtype": s, "n": n_, "source": f"predicted_{mode}"})
t = cal[cal["sound.files"].isin(fl)]
for (f, s), n_ in t.groupby(["sound.files", "subtype"]).size().items(): rows.append({"recording": f, "subtype": s, "n": n_, "source": "observed"})
pd.DataFrame(rows).to_csv(os.path.join(W, "classify_counts.csv"), index=False)
print(pd.DataFrame(rows).groupby(["source", "subtype"]).n.sum().unstack(0))
