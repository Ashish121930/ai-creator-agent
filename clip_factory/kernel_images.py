# Image batch on Kaggle free GPU: Z-Image-Turbo (Apache-2.0). Jobs embedded by lex_tools/image_batch.py.
import os, time, subprocess, sys, json, base64
t0 = time.time()
subprocess.run([sys.executable, "-m", "pip", "install", "-q", "-U", "diffusers>=0.33", "transformers", "accelerate",
                "sentencepiece", "protobuf"], check=True)
import torch
from diffusers import ZImagePipeline
JOBS = json.loads(base64.b64decode("__JOBS_B64__"))
BUDGET = float("__BUDGET_MIN__") * 60
pipe = ZImagePipeline.from_pretrained("Tongyi-MAI/Z-Image-Turbo", torch_dtype=torch.bfloat16)
try:
    pipe.enable_model_cpu_offload()
except Exception:
    pipe.enable_sequential_cpu_offload()
pipe.vae.enable_tiling()
print("GPU:", torch.cuda.get_device_name(0), "ready in", round(time.time() - t0), "s", flush=True)
done = []
for j in JOBS:
    if time.time() - t0 > BUDGET: print("budget hit"); break
    t2 = time.time(); torch.cuda.empty_cache()
    for k in range(j.get("n", 1)):
        img = pipe(prompt=j["prompt"], width=j.get("w", 1280), height=j.get("h", 720), num_inference_steps=j.get("steps", 9),
                   guidance_scale=0.0, generator=torch.Generator("cuda").manual_seed(j.get("seed", 7) + k)).images[0]
        nm = j["name"] + (f"_{k}" if j.get("n", 1) > 1 else "")
        img.save(nm + ".png"); done.append(nm)
        print(nm, round(time.time() - t2, 1), "s", flush=True)
    open("progress.txt", "w").write("\n".join(done))
print("total", round(time.time() - t0), "s")
