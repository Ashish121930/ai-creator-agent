# Lex Image Factory - Kaggle free GPU test: Z-Image-Turbo (Apache-2.0, ungated), 16:9 images.
import os, time, subprocess, sys, json
t0 = time.time()
subprocess.run([sys.executable, "-m", "pip", "install", "-q", "-U", "diffusers>=0.33", "transformers", "accelerate",
                "sentencepiece", "protobuf", "bitsandbytes"], check=True)
import torch
from diffusers import ZImagePipeline, AutoModel, BitsAndBytesConfig
print("GPU:", torch.cuda.get_device_name(0), "| setup", round(time.time() - t0), "s", flush=True)
M = "Tongyi-MAI/Z-Image-Turbo"     # Apache-2.0, not gated
t1 = time.time()
# T4 has 15 GB: transformer in 8-bit (~6 GB) so activations fit
tr = AutoModel.from_pretrained(M, subfolder="transformer", torch_dtype=torch.bfloat16,
                               quantization_config=BitsAndBytesConfig(load_in_8bit=True))
pipe = ZImagePipeline.from_pretrained(M, transformer=tr, torch_dtype=torch.bfloat16)
pipe.enable_model_cpu_offload()
pipe.vae.enable_tiling()
print("model load", round(time.time() - t1), "s", flush=True)
STYLE = ("comic noir graphic novel illustration, bold ink outlines, cel shading, cinematic lighting, rich warm and teal "
         "colors, detailed background, 16:9 film still, no text, no letters, no watermark")
P = {
  "case6_kitchen": "an elderly American widow sitting at a kitchen table at night reading an official government letter, "
                   "a cup of coffee and an open checkbook on the table, rain on the window, warm lamp light",
  "case6_mailbox": "a rural American mailbox at the end of a wet driveway at dawn, an envelope sticking out, rain puddles, "
                   "a small white house in the background",
  "case6_office": "the exterior of a federal government office building with columns on a gray rainy day, people with "
                  "umbrellas waiting in line outside",
}
res = {}
for name, p in P.items():
    t2 = time.time()
    torch.cuda.empty_cache()
    img = pipe(prompt=p + ", " + STYLE, width=1280, height=720, num_inference_steps=9, guidance_scale=0.0,
               generator=torch.Generator("cuda").manual_seed(11)).images[0]
    img.save(name + ".png")
    res[name] = round(time.time() - t2, 1)
    print(name, res[name], "s", flush=True)
json.dump(dict(gpu=torch.cuda.get_device_name(0), timings_s=res, total_s=round(time.time() - t0)), open("timings.json", "w"))
print(open("timings.json").read())
