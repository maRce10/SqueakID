"""Running time of each analysis of the installed program (usvdetect engine), on the first 5 minutes of a 250-kHz
test recording: model loading and analysis time, on the processor with 4 threads (typical office / lab computer)
and with all threads, and on the graphics card. Output: website/data/runtime.csv"""
import os, sys, time, platform, subprocess, json, pandas as pd
ROOT = os.path.expanduser("~/Dropbox/Projects/SqueakID"); TD = os.path.expanduser("~/Dropbox/Projects/rat_usv_training_data")
M = os.path.join(ROOT, "usvtools/dist/modelos_usv"); OUT = os.path.join(ROOT, "website/data/runtime.csv")
PATH = os.path.join(TD, "data/raw/audio/c3188/742-B5-A30_0019.flac"); SEC = 300
JOBS = [("Count 50-kHz calls", "call", "50", None), ("Count 22-kHz calls", "call", "22", None),
        ("Classify 50-kHz calls", "full", None, 1)]
if len(sys.argv) > 1:                                    # child: one job, one setting (fresh process -> thread count applies)
    job, dev, thr = int(sys.argv[1]), sys.argv[2], int(sys.argv[3])
    sys.path.insert(0, os.path.join(ROOT, "usvtools/inst/python")); import torch; import usvdetect as u
    if thr: torch.set_num_threads(thr)
    name, kind, ct, n = JOBS[job]; t = time.time()
    d = u.CallDetector(M, dev, thr or None, ct) if kind == "call" else u.Detector(M, n, dev, thr or None)
    t_load = time.time() - t; d.process(PATH, max_seconds=10)              # warm-up
    t = time.time(); c, _ = d.process(PATH, max_seconds=SEC); t_run = time.time() - t
    print(json.dumps({"analysis": name, "load_s": t_load, "run_s": t_run, "calls": 0 if c is None else len(c)})); sys.exit()
cpu = subprocess.run("lscpu | grep 'Model name'", shell=True, capture_output=True, text=True).stdout.split(":")[-1].strip()
import torch; gpu = torch.cuda.get_device_name(0) if torch.cuda.is_available() else None
rows = []
for dev, thr, label in (("cpu", 4, "Processor, 4 threads"), ("cpu", 0, f"Processor, all {os.cpu_count()} threads"), ("cuda", 0, "Graphics card")):
    if dev == "cuda" and not gpu: continue
    for j in range(len(JOBS)):
        r = subprocess.run([sys.executable, __file__, str(j), dev, str(thr)], capture_output=True, text=True)
        d = json.loads(r.stdout.strip().splitlines()[-1]); d.update({"hardware": label, "cpu": cpu, "gpu": gpu if dev == "cuda" else "", "audio_minutes": SEC / 60})
        d["minutes_per_hour_of_audio"] = d["run_s"] / (SEC / 60)               # seconds per minute = minutes per hour
        rows.append(d); print(label, d["analysis"], round(d["load_s"], 1), round(d["run_s"], 1), flush=True)
pd.DataFrame(rows).round(2).to_csv(OUT, index=False)
