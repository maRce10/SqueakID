"""Per-recording predicted vs observed call counts of the installed counters on the test recordings (as the program
runs them: 50 kHz with bedding -> confidence filter; without bedding -> false-positive filter; 22 kHz -> confidence
filter), from the test candidates saved by scripts/detection/v5_verifier.py. Bedding recordings of both sources are
pooled. Output: website/data/count_per_recording.csv, count_metrics.csv"""
import os, json, pickle, numpy as np, pandas as pd
ROOT = os.path.expanduser("~/Dropbox/Projects/SqueakID"); TD = os.path.expanduser("~/Dropbox/Projects/rat_usv_training_data")
V5 = os.path.join(TD, "output/models/verifier_v5"); W = os.path.join(ROOT, "website/data")
rec = pd.read_csv(os.path.join(TD, "data/processed/recordings.csv")); test = rec[rec.split == "test"]
th50 = json.load(open(os.path.join(ROOT, "usvtools/dist/modelos_usv/detector_liviano.json"))); v = th50["verifier"]
th22 = json.load(open(os.path.join(ROOT, "usvtools/dist/modelos_usv/contador_22khz.json")))
def verifier_keep(d):
    z = ((d[v["features"]].values - np.array(v["mean"])) / np.array(v["scale"])) @ np.array(v["coef"]) + v["intercept"]
    return 1 / (1 + np.exp(-z)) >= v["threshold"]
def ccc(x, y): x, y = np.asarray(x, float), np.asarray(y, float); return 2 * np.cov(x, y, bias=True)[0, 1] / (x.var() + y.var() + (x.mean() - y.mean()) ** 2)
rows, mets = [], []
for ct, pk, calls, conf in (("50 kHz", "count50_full", "calls.csv", th50["conf"]), ("22 kHz", "count22_band", "calls_22khz.csv", th22["conf"])):
    c = pickle.load(open(os.path.join(V5, pk + "_cands_test.pkl"), "rb")); obs = pd.read_csv(os.path.join(TD, "data/processed", calls)).groupby("sound.files").size()
    if ct == "22 kHz": test_ = test[test.source != "c3188"]          # no 22-kHz annotations in the C3188 recordings
    else: test_ = test
    for bed, g in test_.groupby("bedding"):
        fl = g["sound.files"].tolist(); d = c[c["sound.files"].isin(fl)].copy()
        variants = {"installed": (d.p_mean >= conf) if (ct == "22 kHz" or bed) else verifier_keep(d)}
        if ct == "50 kHz" and not bed: variants["confidence filter only (before v0.5.0)"] = d.p_mean >= conf
        for vn, keep in variants.items():
            k = d[keep.values if hasattr(keep, "values") else keep]
            pred = k.groupby("sound.files").size().reindex(fl).fillna(0); tp = k[k.tp].groupby("sound.files").size().reindex(fl).fillna(0)
            o = obs.reindex(fl).fillna(0); mins = g.set_index("sound.files").duration_s.reindex(fl) / 60
            cond = "with bedding" if bed else "without bedding"
            if vn == "installed":
                for f in fl: rows.append({"call_type": ct, "condition": cond, "recording": f, "minutes": round(mins[f], 2), "observed": int(o[f]), "predicted": int(pred[f]), "true_positives": int(tp[f])})
            N, P, T = o.sum(), pred.sum(), tp.sum()
            mets.append({"call_type": ct, "condition": cond, "filter": vn, "recordings": len(fl), "annotated_calls": int(N), "detections": int(P),
                         "recall": T / N, "precision": T / P if P else np.nan, "f1": 2 * T / (N + P), "count_r": np.corrcoef(o, pred)[0, 1], "count_ccc": ccc(o, pred)})
pd.DataFrame(rows).to_csv(os.path.join(W, "count_per_recording.csv"), index=False)
M = pd.DataFrame(mets); M.round(4).to_csv(os.path.join(W, "count_metrics.csv"), index=False); pd.set_option("display.width", 200); print(M.round(3).to_string())
