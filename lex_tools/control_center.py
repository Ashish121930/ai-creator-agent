#!/usr/bin/env python3
"""Lex Control Center: one entry point that checks before it waits and never runs blind.

  gpu-check                      tiny Kaggle job: is a free GPU available right now? (reports in <= queue limit)
  clips   JOB_DIR                batch AI clips: JOB_DIR/jobs.json [{name, image, prompt, frames}] -> Kaggle, one model load
  flow    OUT CLIPS...           Flow clips -> finished video (flow_studio)

Every Kaggle run is watched: if it sits QUEUED longer than --queue-min (default 5) it stops and says so,
so the caller can switch to the 2D engine instead of waiting. Progress is printed every poll.
Needs KAGGLE_API_TOKEN + KAGGLE_USERNAME (runs in the control-center workflow).
"""
import argparse, base64, json, os, subprocess, sys, time

USER = os.getenv("KAGGLE_USERNAME", "thedetectivelex")
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)


def sh(*a):
    r = subprocess.run(a, capture_output=True, text=True)
    return (r.stdout + r.stderr).strip()


def push(slug, code):
    d = f"/tmp/k_{slug}"; os.makedirs(d, exist_ok=True)
    open(f"{d}/{slug}.py", "w").write(code)
    json.dump({"id": f"{USER}/{slug}", "title": slug, "code_file": f"{slug}.py", "language": "python", "kernel_type": "script",
               "is_private": True, "enable_gpu": True, "enable_internet": True, "dataset_sources": [],
               "competition_sources": [], "kernel_sources": []}, open(f"{d}/kernel-metadata.json", "w"))
    out = sh("kaggle", "kernels", "push", "-p", d, "--accelerator", "NvidiaTeslaT4"); print(out, flush=True)
    if "error" in out.lower():
        if "session count" in out.lower():
            print("BLOCKED: Kaggle already has its 2 GPU job slots taken by older jobs (often stuck in the queue). "
                  "Cancel them on kaggle.com > Your Work > Code > each lex-* notebook > Cancel run, then retry.", flush=True)
        raise SystemExit(3)


def watch(slug, queue_min, run_min, poll=20):
    t0 = time.time(); started = None
    while True:
        s = sh("kaggle", "kernels", "status", f"{USER}/{slug}").splitlines()[-1]
        el = (time.time() - t0) / 60
        state = "RUNNING" if "RUNNING" in s else "QUEUED" if "QUEUED" in s else "COMPLETE" if "COMPLETE" in s.upper() \
            else "ERROR" if ("ERROR" in s.upper() or "CANCEL" in s.upper()) else s
        print(f"[{el:4.1f} min] {state}", flush=True)
        if state == "RUNNING" and started is None: started = time.time()
        if state in ("COMPLETE", "ERROR"): return state
        if state not in ("RUNNING", "QUEUED") and el > 1:
            print("STOPPED: unexpected Kaggle answer:", s, flush=True); return "UNKNOWN"
        if state == "QUEUED" and el > queue_min:
            print(f"STOPPED WAITING: still queued after {queue_min} min. Kaggle is not giving a GPU now "
                  "(busy, weekly 30 h quota used up, or phone not verified). Use the 2D engine instead.", flush=True)
            return "QUEUE_TIMEOUT"
        if started and (time.time() - started) / 60 > run_min:
            print(f"STOPPED WAITING: ran longer than {run_min} min.", flush=True); return "RUN_TIMEOUT"
        time.sleep(poll)


def fetch(slug, out):
    os.makedirs(out, exist_ok=True); print(sh("kaggle", "kernels", "output", f"{USER}/{slug}", "-p", out))
    for f in ("progress.txt", "timings.json"):
        p = os.path.join(out, f)
        if os.path.exists(p): print(f"--- {f}\n" + open(p).read())


def status_all(a):
    out = sh("kaggle", "kernels", "list", "--mine", "--page-size", "50"); print(out, flush=True)
    for line in out.splitlines()[2:]:
        slug = line.split()[0] if line.strip() else ""
        if "/" in slug: print(slug, "->", sh("kaggle", "kernels", "status", slug).splitlines()[-1], flush=True)
    return 0


def gpu_check(a):
    code = ("import subprocess,time;t=time.time();print(subprocess.run(['nvidia-smi','-L'],capture_output=True,text=True).stdout);"
            "open('gpu.txt','w').write('ok')")
    push("lex-gpu-check", code)
    st = watch("lex-gpu-check", a.queue_min, 5, poll=15)
    print("RESULT:", "GPU AVAILABLE" if st == "COMPLETE" else st)
    return 0 if st == "COMPLETE" else 2


def clips(a):
    jobs = json.load(open(os.path.join(a.job, "jobs.json")))
    for j in jobs:
        j["img_b64"] = base64.b64encode(open(os.path.join(a.job, j.pop("image")), "rb").read()).decode()
    code = open(os.path.join(ROOT, "clip_factory", "kernel_batch.py")).read()
    code = code.replace('"__JOBS_B64__"', json.dumps(base64.b64encode(json.dumps(jobs).encode()).decode()))
    code = code.replace('"__BUDGET_MIN__"', json.dumps(str(a.run_min)))
    push("lex-batch", code)
    st = watch("lex-batch", a.queue_min, a.run_min + 5)
    if st in ("COMPLETE", "RUN_TIMEOUT"): fetch("lex-batch", a.out)
    print("RESULT:", st); return 0 if st == "COMPLETE" else 2


def fetch_cmd(a):
    print(sh("kaggle", "kernels", "status", f"{USER}/{a.slug}")); fetch(a.slug, a.out); return 0


def flow(a):
    return subprocess.call([sys.executable, os.path.join(HERE, "flow_studio.py"), a.outfile, *a.clips])


if __name__ == "__main__":
    p = argparse.ArgumentParser(); sp = p.add_subparsers(dest="cmd", required=True)
    g = sp.add_parser("gpu-check"); g.add_argument("--queue-min", type=float, default=5)
    c = sp.add_parser("clips"); c.add_argument("job"); c.add_argument("--out", default="out")
    c.add_argument("--queue-min", type=float, default=5); c.add_argument("--run-min", type=float, default=60)
    fe = sp.add_parser("fetch"); fe.add_argument("slug"); fe.add_argument("--out", default="out")
    f = sp.add_parser("flow"); f.add_argument("outfile"); f.add_argument("clips", nargs="+")
    sp.add_parser("status")
    a = p.parse_args()
    sys.exit({"gpu-check": gpu_check, "clips": clips, "flow": flow, "fetch": fetch_cmd, "status": status_all}[a.cmd](a))
