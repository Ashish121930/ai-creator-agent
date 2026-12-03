# FAST image->video on Kaggle's free GPU: FastWan2.2-TI2V-5B (Apache-2.0, distilled to ~3-4 steps instead of 30-50).
# One short clip, a hard time budget, and progress lines so a slow run never runs blind.
import os, time, subprocess, sys, json, base64, io
t0 = time.time(); BUDGET = float(os.environ.get("BUDGET_MIN", "25")) * 60
log = open("progress.txt", "w")
def P(*a):
    s = f"[{round((time.time()-t0)/60,1)} min] " + " ".join(str(x) for x in a); print(s, flush=True); log.write(s + "\n"); log.flush()
subprocess.run([sys.executable, "-m", "pip", "install", "-q", "-U", "diffusers>=0.35", "transformers", "accelerate",
                "sentencepiece", "ftfy", "imageio", "imageio-ffmpeg"], check=True)
import torch
from PIL import Image
from diffusers import WanImageToVideoPipeline, WanTransformer3DModel, AutoencoderKLWan, UniPCMultistepScheduler
from diffusers.utils import export_to_video
P("GPU", torch.cuda.get_device_name(0))
IMG_B64 = "__IMG_B64__"
img = Image.open(io.BytesIO(base64.b64decode(IMG_B64))).convert("RGB") if not IMG_B64.startswith("__") else Image.new("RGB", (832, 480), "gray")
BASE, FAST = "Wan-AI/Wan2.2-TI2V-5B-Diffusers", "FastVideo/FastWan2.2-TI2V-5B-FullAttn-Diffusers"
vae = AutoencoderKLWan.from_pretrained(BASE, subfolder="vae", torch_dtype=torch.float32)
try:
    tr = WanTransformer3DModel.from_pretrained(FAST, subfolder="transformer", torch_dtype=torch.float16); fast = True
except Exception as e:
    P("fast weights failed, using base:", str(e)[:200]); tr = None; fast = False
pipe = WanImageToVideoPipeline.from_pretrained(BASE, vae=vae, **({"transformer": tr} if tr is not None else {}), torch_dtype=torch.float16)
pipe.scheduler = UniPCMultistepScheduler.from_config(pipe.scheduler.config, flow_shift=5.0)
pipe.enable_model_cpu_offload()
try: pipe.vae.enable_tiling()
except Exception: pass
P("models ready, fast =", fast)
prompt = os.environ.get("PROMPT", "2D hand-drawn cartoon, thick dark outlines, flat warm colors. The elderly woman in a purple cardigan "
    "walks slowly along the snowy sidewalk toward the mailbox, natural slow steps, light snow falling. Static camera, smooth motion, same style as the image.")
neg = "photorealistic, 3D, blurry, distorted face, extra limbs, morphing, flicker, text, watermark, scene change"
res = {}
plans = [(4, 1.0)] if fast else [(20, 5.0)]
for steps, cfg in plans:
    if time.time() - t0 > BUDGET: P("time budget reached, stopping"); break
    t2 = time.time(); name = f"fastwan_{steps}steps.mp4"
    try:
        out = pipe(image=img.resize((832, 480)), prompt=prompt, negative_prompt=neg, width=832, height=480, num_frames=49,
                   num_inference_steps=steps, guidance_scale=cfg, generator=torch.Generator("cpu").manual_seed(3)).frames[0]
        export_to_video(out, name, fps=24); res[name] = round(time.time() - t2, 1)
    except Exception as e:
        res[name] = "ERR " + str(e)[:300]
    P(name, res[name])
json.dump(dict(fast=fast, timings_s=res, total_min=round((time.time() - t0) / 60, 1)), open("timings.json", "w"))
P("done", open("timings.json").read())
