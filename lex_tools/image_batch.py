"""Push an image batch to Kaggle (free T4) and fetch results.  python lex_tools/image_batch.py jobs/x/images.json --out out"""
import argparse, base64, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from control_center import push, watch, fetch, ROOT
ap = argparse.ArgumentParser(); ap.add_argument("jobs"); ap.add_argument("--out", default="out")
ap.add_argument("--slug", default="lex-images"); ap.add_argument("--queue-min", type=float, default=10); ap.add_argument("--run-min", type=float, default=80)
a = ap.parse_args()
jobs = json.load(open(a.jobs))
code = open(os.path.join(ROOT, "clip_factory", "kernel_images.py")).read()
code = code.replace("__JOBS_B64__", base64.b64encode(json.dumps(jobs).encode()).decode()).replace("__BUDGET_MIN__", str(a.run_min))
push(a.slug, code)
st = watch(a.slug, a.queue_min, a.run_min + 10)
fetch(a.slug, a.out); print("RESULT:", st); sys.exit(0 if st == "COMPLETE" else 2)
