# Lex batch clip maker on Kaggle's free GPU. One model load -> many clips. Jobs are embedded by Control Center.
# Each job: {"name","img_b64","prompt","frames"}. Writes progress.txt + timings.json + <name>.mp4.
import os, time, subprocess, sys, json, base64, io
t0 = time.time(); JOBS = json.loads(base64.b64decode("__JOBS_B64__").decode()) if not "__JOBS_B64__".startswith("__") else []
BUDGET = float("__BUDGET_MIN__" if not "__BUDGET_MIN__".startswith("__") else "60") * 60
log = open("progress.txt", "w")
def P(*a):
    s = f"[{round((time.time()-t0)/60,1)} min] " + " ".join(str(x) for x in a); print(s, flush=True); log.write(s + "\n"); log.flush()
P("start, jobs:", len(JOBS))
subprocess.run([sys.executable, "-m", "pip", "install", "-q", "-U", "diffusers>=0.35", "transformers", "accelerate",
                "sentencepiece", "ftfy", "imageio", "imageio-ffmpeg"], check=True)
import torch
from PIL import Image
from diffusers import WanImageToVideoPipeline, WanTransformer3DModel, AutoencoderKLWan, UniPCMultistepScheduler
from diffusers.utils import export_to_video
P("GPU", torch.cuda.get_device_name(0))
BASE, FAST = "Wan-AI/Wan2.2-TI2V-5B-Diffusers", "FastVideo/FastWan2.2-TI2V-5B-FullAttn-Diffusers"
vae = AutoencoderKLWan.from_pretrained(BASE, subfolder="vae", torch_dtype=torch.float32)
try: tr = WanTransformer3DModel.from_pretrained(FAST, subfolder="transformer", torch_dtype=torch.float16); fast = True
except Exception as e: P("fast weights failed:", str(e)[:200]); tr = None; fast = False
pipe = WanImageToVideoPipeline.from_pretrained(BASE, vae=vae, **({"transformer": tr} if tr is not None else {}), torch_dtype=torch.float16)
pipe.scheduler = UniPCMultistepScheduler.from_config(pipe.scheduler.config, flow_shift=5.0)
pipe.enable_model_cpu_offload()
try: pipe.vae.enable_tiling()
except Exception: pass
P("models ready, fast =", fast)
steps, cfg = (4, 1.0) if fast else (20, 5.0)
neg = "photorealistic, 3D, blurry, distorted face, extra limbs, morphing, flicker, text, watermark, scene change"
res = {}
for j in JOBS:
    if time.time() - t0 > BUDGET: P("time budget reached; remaining jobs skipped"); break
    t2 = time.time()
    try:
        src = Image.open(io.BytesIO(base64.b64decode(j["img_b64"]))).convert("RGB")
        out = None
        for w, h in [(704, 400), (640, 352), (512, 288)]:          # T4 16 GB: drop size until it fits
            try:
                out = pipe(image=src.resize((w, h)), prompt=j["prompt"], negative_prompt=neg, width=w, height=h,
                           num_frames=int(j.get("frames", 49)), num_inference_steps=steps, guidance_scale=cfg,
                           generator=torch.Generator("cpu").manual_seed(3)).frames[0]
                P(j["name"], "fits at", w, "x", h); break
            except torch.OutOfMemoryError:
                P(j["name"], "OOM at", w, "x", h); torch.cuda.empty_cache()
        if out is None: raise RuntimeError("OOM at every size")
        export_to_video(out, j["name"] + ".mp4", fps=24); res[j["name"]] = round(time.time() - t2, 1)
    except Exception as e:
        res[j["name"]] = "ERR " + str(e)[:300]
    P(j["name"], res[j["name"]]); torch.cuda.empty_cache()
json.dump(dict(fast=fast, timings_s=res, total_min=round((time.time() - t0) / 60, 1)), open("timings.json", "w"))
P("done", json.dumps(res))
