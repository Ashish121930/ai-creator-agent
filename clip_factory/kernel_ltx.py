# Lex AI Clip Factory - Kaggle GPU test (image -> 4-5 s motion clip), free.
# Runs on Kaggle's free GPU. Prints timings so we know how many clips fit in the free 30 GPU-hours/week.
import os, time, subprocess, sys, json, urllib.request
t0 = time.time()
subprocess.run([sys.executable, "-m", "pip", "install", "-q", "-U", "diffusers>=0.33", "transformers", "accelerate",
                "sentencepiece", "imageio", "imageio-ffmpeg"], check=True)
import torch
from diffusers import LTXImageToVideoPipeline
from diffusers.utils import export_to_video, load_image
print("GPU:", torch.cuda.get_device_name(0), "| setup", round(time.time() - t0), "s", flush=True)
IMG = os.environ.get("IMG_URL", "https://raw.githubusercontent.com/Ashish121930/ai-creator-agent/main/clip_factory/test_input.jpg")
img = load_image(IMG).resize((768, 448))
dtype = torch.bfloat16 if torch.cuda.is_bf16_supported() else torch.float16
t1 = time.time()
pipe = LTXImageToVideoPipeline.from_pretrained("Lightricks/LTX-Video", torch_dtype=dtype)
pipe.enable_model_cpu_offload()
pipe.vae.enable_tiling()
print("model load", round(time.time() - t1), "s", flush=True)
prompt = ("Slow cinematic push-in on an old wooden filing cabinet in a dark detective office, warm desk lamp light "
          "flickers softly, dust particles float in the light beam, papers in the open drawer move slightly, "
          "comic noir illustration style, smooth slow camera motion, the scene stays the same, subtle movement only")
neg = "worst quality, inconsistent motion, blurry, jittery, distorted, morphing, new objects, scene change, text, letters, watermark"
res = {}
# T4 has ~15 GB: keep (width x height x frames) modest. Each config is tried; OOM is recorded, not fatal.
for w, h, frames, steps in [(768, 448, 49, 40), (704, 384, 73, 40)]:
    t2 = time.time()
    name = f"ltx_{w}x{h}_{frames}f_{steps}s.mp4"
    try:
        out = pipe(image=img.resize((w, h)), prompt=prompt, negative_prompt=neg, width=w, height=h, num_frames=frames,
                   num_inference_steps=steps, guidance_scale=3.0, generator=torch.Generator("cuda").manual_seed(7)).frames[0]
        export_to_video(out, name, fps=24)
        res[name] = round(time.time() - t2, 1)
    except torch.OutOfMemoryError:
        res[name] = "OOM"
    torch.cuda.empty_cache()
    print(name, res[name], flush=True)
json.dump(dict(gpu=torch.cuda.get_device_name(0), timings_s=res, total_s=round(time.time() - t0)), open("timings.json", "w"))
print(open("timings.json").read())
