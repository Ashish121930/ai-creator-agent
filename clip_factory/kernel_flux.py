# Lex Image Factory - Kaggle free GPU test: FLUX.1-schnell (Apache-2.0), 4-bit, 16:9 images.
import os, time, subprocess, sys, json
t0 = time.time()
subprocess.run([sys.executable, "-m", "pip", "install", "-q", "-U", "diffusers>=0.33", "transformers", "accelerate",
                "sentencepiece", "bitsandbytes", "protobuf"], check=True)
import torch
from diffusers import FluxPipeline, FluxTransformer2DModel, BitsAndBytesConfig as DBnB
from transformers import T5EncoderModel, BitsAndBytesConfig as TBnB
print("GPU:", torch.cuda.get_device_name(0), "| setup", round(time.time() - t0), "s", flush=True)
M = "black-forest-labs/FLUX.1-schnell"
t1 = time.time()
tr = FluxTransformer2DModel.from_pretrained(M, subfolder="transformer", torch_dtype=torch.float16,
        quantization_config=DBnB(load_in_4bit=True, bnb_4bit_quant_type="nf4", bnb_4bit_compute_dtype=torch.float16))
te = T5EncoderModel.from_pretrained(M, subfolder="text_encoder_2", torch_dtype=torch.float16,
        quantization_config=TBnB(load_in_8bit=True))
pipe = FluxPipeline.from_pretrained(M, transformer=tr, text_encoder_2=te, torch_dtype=torch.float16)
pipe.enable_model_cpu_offload()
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
    img = pipe(p + ", " + STYLE, width=1344, height=768, num_inference_steps=4, guidance_scale=0.0,
               max_sequence_length=256, generator=torch.Generator("cpu").manual_seed(11)).images[0]
    img.save(name + ".png")
    res[name] = round(time.time() - t2, 1)
    print(name, res[name], "s", flush=True)
json.dump(dict(gpu=torch.cuda.get_device_name(0), timings_s=res, total_s=round(time.time() - t0)), open("timings.json", "w"))
print(open("timings.json").read())
