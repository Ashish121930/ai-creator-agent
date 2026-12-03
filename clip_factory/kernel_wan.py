# Wan 2.2 TI2V-5B image->video test on Kaggle's free GPU (open-source, Apache-2.0). Prints timings.
import os, time, subprocess, sys, json, base64, io
t0 = time.time()
subprocess.run([sys.executable, "-m", "pip", "install", "-q", "-U", "diffusers>=0.35", "transformers", "accelerate",
                "sentencepiece", "ftfy", "imageio", "imageio-ffmpeg"], check=True)
import torch
from PIL import Image
from diffusers import WanImageToVideoPipeline, AutoencoderKLWan
from diffusers.utils import export_to_video
print("GPUs:", [torch.cuda.get_device_name(i) for i in range(torch.cuda.device_count())], "| setup", round(time.time() - t0), "s", flush=True)
IMG_B64 = "__IMG_B64__"
img = Image.open(io.BytesIO(base64.b64decode(IMG_B64))).convert("RGB") if not IMG_B64.startswith("__") else Image.new("RGB", (832, 480), "gray")
MID = "Wan-AI/Wan2.2-TI2V-5B-Diffusers"
t1 = time.time()
vae = AutoencoderKLWan.from_pretrained(MID, subfolder="vae", torch_dtype=torch.float32)
pipe = WanImageToVideoPipeline.from_pretrained(MID, vae=vae, torch_dtype=torch.float16)
pipe.enable_model_cpu_offload()
try: pipe.vae.enable_tiling()
except Exception as e: print("no vae tiling", e)
print("model load", round(time.time() - t1), "s", flush=True)
prompt = os.environ.get("PROMPT", "2D hand-drawn cartoon, thick dark outlines, flat warm colors. The elderly woman in a purple cardigan "
    "walks slowly along the snowy sidewalk toward the mailbox, natural slow steps, light snow falling, bare branches sway. "
    "Static camera, smooth consistent motion, same characters and style as the image.")
neg = "photorealistic, 3D, blurry, distorted face, extra limbs, morphing, flicker, text, watermark, scene change, low quality"
res = {}
for w, h, frames, steps in [(832, 480, 49, 30), (832, 480, 81, 30)]:
    t2 = time.time(); name = f"wan_{w}x{h}_{frames}f.mp4"
    try:
        out = pipe(image=img.resize((w, h)), prompt=prompt, negative_prompt=neg, width=w, height=h, num_frames=frames,
                   num_inference_steps=steps, guidance_scale=5.0, generator=torch.Generator("cpu").manual_seed(3)).frames[0]
        export_to_video(out, name, fps=24); res[name] = round(time.time() - t2, 1)
    except torch.OutOfMemoryError:
        res[name] = "OOM"
    except Exception as e:
        res[name] = "ERR " + str(e)[:300]
    torch.cuda.empty_cache(); print(name, res[name], flush=True)
json.dump(dict(timings_s=res, total_s=round(time.time() - t0)), open("timings.json", "w"))
print(open("timings.json").read())
