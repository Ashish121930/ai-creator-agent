#!/usr/bin/env python3
"""Lex Style Lab: train our house-style LoRA on a free Kaggle GPU and render test scenes.
  python lex_tools/style_lab.py DATA_DIR --slug lexink-v1 --steps 1200 --out out
DATA_DIR holds *.jpg + metadata.jsonl (private lex-assets). Uploads it as a PRIVATE Kaggle dataset, pushes the
kernel (clip_factory/kernel_lora.py), watches it (stops if queued too long) and downloads the LoRA + renders."""
import argparse, json, os, subprocess, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from control_center import sh, watch, fetch, USER
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TESTS = [
 {"name": "dealer", "prompt": "lexink style, a car dealership showroom at night, one shiny sedan on a turntable under a gold spotlight, glass walls, balloons, blurred cars behind, bold black ink outlines, cross-hatching, metallic gold highlights"},
 {"name": "coffee", "prompt": "lexink style, a coffee shop counter with a paper coffee cup with steam and a blank gift card on a brass tray, espresso machine and hanging lamps behind, bold black ink outlines, cross-hatching, metallic gold highlights"},
 {"name": "bills", "prompt": "lexink style, a kitchen table at night with a pile of unpaid bills, a credit card, a phone showing a red notification and a cup of coffee under a hanging lamp, bold black ink outlines, cross-hatching, metallic gold highlights"},
 {"name": "aisle", "prompt": "lexink style, a giant warehouse store aisle with towering shelves of boxes, a lone shopping cart in the middle glowing gold under skylight beams, reflective floor, bold black ink outlines, cross-hatching, metallic gold highlights"},
]
def main():
    ap = argparse.ArgumentParser(); ap.add_argument("data"); ap.add_argument("--slug", default="lexink-v1")
    ap.add_argument("--steps", type=int, default=1200); ap.add_argument("--out", default="out")
    ap.add_argument("--queue-min", type=float, default=20); ap.add_argument("--run-min", type=float, default=170)
    a = ap.parse_args()
    meta = {"title": a.slug, "id": f"{USER}/{a.slug}", "licenses": [{"name": "other"}]}
    json.dump(meta, open(os.path.join(a.data, "dataset-metadata.json"), "w"))
    st = sh("kaggle", "datasets", "status", f"{USER}/{a.slug}")
    if "ready" in st.lower(): print(sh("kaggle", "datasets", "version", "-p", a.data, "-m", "update", "--dir-mode", "skip"), flush=True)
    else: print(sh("kaggle", "datasets", "create", "-p", a.data, "--dir-mode", "skip"), flush=True)
    for _ in range(40):
        s = sh("kaggle", "datasets", "status", f"{USER}/{a.slug}"); print("dataset:", s.splitlines()[-1], flush=True)
        if "ready" in s.lower(): break
        time.sleep(15)
    code = open(os.path.join(ROOT, "clip_factory", "kernel_lora.py")).read()
    code = code.replace("__STEPS__", str(a.steps)).replace("__TESTS__", json.dumps(TESTS).replace("'", ""))
    slug = "lex-style-lab"; d = f"/tmp/k_{slug}"; os.makedirs(d, exist_ok=True)
    open(f"{d}/{slug}.py", "w").write(code)
    json.dump({"id": f"{USER}/{slug}", "title": slug, "code_file": f"{slug}.py", "language": "python", "kernel_type": "script",
               "is_private": True, "enable_gpu": True, "enable_internet": True, "dataset_sources": [f"{USER}/{a.slug}"],
               "competition_sources": [], "kernel_sources": []}, open(f"{d}/kernel-metadata.json", "w"))
    out = sh("kaggle", "kernels", "push", "-p", d, "--accelerator", "NvidiaTeslaT4"); print(out, flush=True)
    if "session count" in out.lower():
        # our own stuck test notebook holds a queued GPU slot (it asked for the retired P100); remove it and retry
        print(sh("kaggle", "kernels", "delete", "-y", f"{USER}/lex-gpu-check"), flush=True); time.sleep(20)
        out = sh("kaggle", "kernels", "push", "-p", d, "--accelerator", "NvidiaTeslaT4"); print(out, flush=True)
    if "error" in out.lower(): return 3
    state = watch(slug, a.queue_min, a.run_min, poll=30); print("STATE:", state, flush=True)
    fetch(slug, a.out); return 0 if state == "COMPLETE" else 2
if __name__ == "__main__": sys.exit(main())
