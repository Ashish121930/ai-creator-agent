# Image batch on Kaggle free GPUs (T4 x2): Z-Image-Turbo (Apache-2.0), one worker per GPU, + Depth-Anything-V2-Small depth maps.
import os, time, subprocess, sys, json, base64
t0 = time.time()
subprocess.run([sys.executable, "-m", "pip", "install", "-q", "-U", "diffusers>=0.33", "transformers", "accelerate",
                "sentencepiece", "protobuf"], check=True)
JOBS = json.loads(base64.b64decode("__JOBS_B64__"))
BUDGET = float("__BUDGET_MIN__") * 60
WORKER = r'''
import os, sys, json, time, torch
from diffusers import ZImagePipeline
jobs = json.load(open(sys.argv[1])); t0 = float(sys.argv[2]); budget = float(sys.argv[3]); gid = sys.argv[4]
M = "Tongyi-MAI/Z-Image-Turbo"
def load(seq):
    p = ZImagePipeline.from_pretrained(M, torch_dtype=torch.bfloat16)
    (p.enable_sequential_cpu_offload if seq else p.enable_model_cpu_offload)(); p.vae.enable_tiling(); return p
seq = False; pipe = load(seq)
print(gid, "ready", round(time.time() - t0), flush=True)
for j in jobs:
    if time.time() - t0 > budget: print("budget hit"); break
    for k in range(j.get("n", 1)):
        nm = j["name"] + (f"_{k}" if j.get("n", 1) > 1 else ""); t2 = time.time()
        kw = dict(prompt=j["prompt"], width=j.get("w", 1024), height=j.get("h", 576), num_inference_steps=j.get("steps", 9), guidance_scale=0.0)
        try:
            img = pipe(**kw, generator=torch.Generator("cpu").manual_seed(j.get("seed", 7) + k)).images[0]
        except torch.OutOfMemoryError:
            del pipe; import gc; gc.collect(); torch.cuda.empty_cache(); seq = True; pipe = load(True); print(gid, "-> sequential", flush=True)
            img = pipe(**kw, generator=torch.Generator("cpu").manual_seed(j.get("seed", 7) + k)).images[0]
        img.save(nm + ".png"); print(gid, nm, round(time.time() - t2, 1), "s", flush=True)
        open(f"progress_{gid}.txt", "a").write(nm + "\n")
'''
open("worker.py", "w").write(WORKER)
import torch
ng = 1  # model offload keeps a full model copy in RAM; two workers overflow Kaggle RAM; print("GPUs:", ng, flush=True)
parts = [JOBS[i::ng] for i in range(ng)]
procs = []
for g in range(ng):
    json.dump(parts[g], open(f"jobs_{g}.json", "w"))
    env = dict(os.environ, CUDA_VISIBLE_DEVICES=str(g))
    procs.append(subprocess.Popen([sys.executable, "worker.py", f"jobs_{g}.json", str(t0), str(BUDGET), str(g)], env=env))
for pr in procs: pr.wait()
done = [j["name"] for j in JOBS if os.path.exists(j["name"] + ".png")]
try:
    from transformers import pipeline
    from PIL import Image
    dp = pipeline("depth-estimation", model="depth-anything/Depth-Anything-V2-Small-hf", device=0)
    for nm in done: dp(Image.open(nm + ".png"))["depth"].save(nm + "_depth.png")
    print("depth done", flush=True)
except Exception as e:
    print("depth failed", e, flush=True)
print("total", round(time.time() - t0), "s, images", len(done))
