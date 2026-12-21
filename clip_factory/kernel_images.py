# Image batch on Kaggle free GPU: Z-Image-Turbo (Apache-2.0) + Depth-Anything-V2-Small depth maps (Apache-2.0).
import os, time, subprocess, sys, json, base64
t0 = time.time()
subprocess.run([sys.executable, "-m", "pip", "install", "-q", "-U", "diffusers>=0.33", "transformers", "accelerate",
                "sentencepiece", "protobuf"], check=True)
import torch
from diffusers import ZImagePipeline
JOBS = json.loads(base64.b64decode("__JOBS_B64__"))
BUDGET = float("__BUDGET_MIN__") * 60
ng = torch.cuda.device_count(); print("GPUs:", ng, flush=True)
mode = "seq"
try:
    if ng >= 2:
        pipe = ZImagePipeline.from_pretrained("Tongyi-MAI/Z-Image-Turbo", torch_dtype=torch.bfloat16, device_map="balanced"); mode = "balanced"
    else: raise RuntimeError("one gpu")
except Exception as e:
    print("balanced failed:", e, flush=True)
    pipe = ZImagePipeline.from_pretrained("Tongyi-MAI/Z-Image-Turbo", torch_dtype=torch.bfloat16)
    pipe.enable_sequential_cpu_offload()
pipe.vae.enable_tiling()
print("mode", mode, "ready in", round(time.time() - t0), "s", flush=True)
done = []
for j in JOBS:
    if time.time() - t0 > BUDGET: print("budget hit"); break
    t2 = time.time()
    for k in range(j.get("n", 1)):
        nm = j["name"] + (f"_{k}" if j.get("n", 1) > 1 else "")
        try:
            img = pipe(prompt=j["prompt"], width=j.get("w", 1280), height=j.get("h", 720), num_inference_steps=j.get("steps", 9),
                       guidance_scale=0.0, generator=torch.Generator("cpu").manual_seed(j.get("seed", 7) + k)).images[0]
        except torch.OutOfMemoryError:
            torch.cuda.empty_cache(); print("OOM -> sequential offload", flush=True)
            pipe = ZImagePipeline.from_pretrained("Tongyi-MAI/Z-Image-Turbo", torch_dtype=torch.bfloat16); pipe.enable_sequential_cpu_offload(); pipe.vae.enable_tiling()
            img = pipe(prompt=j["prompt"], width=j.get("w", 1280), height=j.get("h", 720), num_inference_steps=j.get("steps", 9),
                       guidance_scale=0.0, generator=torch.Generator("cpu").manual_seed(j.get("seed", 7) + k)).images[0]
        img.save(nm + ".png"); done.append(nm)
        print(nm, round(time.time() - t2, 1), "s", flush=True)
    open("progress.txt", "w").write("\n".join(done))
# depth maps for 2.5D parallax
try:
    del pipe; torch.cuda.empty_cache()
    from transformers import pipeline
    from PIL import Image
    dp = pipeline("depth-estimation", model="depth-anything/Depth-Anything-V2-Small-hf", device=0)
    for nm in done:
        d = dp(Image.open(nm + ".png"))["depth"]; d.save(nm + "_depth.png")
    print("depth done", flush=True)
except Exception as e:
    print("depth failed", e, flush=True)
print("total", round(time.time() - t0), "s")
