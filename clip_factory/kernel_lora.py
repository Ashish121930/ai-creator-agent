# Lex Style Lab - Kaggle free GPU: train an SDXL LoRA on our house style ("lexink"), then render test scenes.
# Base model: SDXL 1.0 (CreativeML Open RAIL++-M, commercial use allowed). Dataset: private Kaggle dataset.
import os, sys, time, json, glob, subprocess, shutil
t0 = time.time(); LOG = open("progress.txt", "a")
def log(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); LOG.write(s + "\n"); LOG.flush()
STEPS = int("__STEPS__"); TEST = json.loads('__TESTS__')
subprocess.run([sys.executable, "-m", "pip", "install", "-q", "diffusers==0.34.0", "transformers==4.53.2", "accelerate==1.8.1",
                "peft==0.16.0", "bitsandbytes", "datasets", "sentencepiece"], check=True)
import torch
log("GPU:", torch.cuda.get_device_name(0), "count", torch.cuda.device_count(), "| setup", round(time.time() - t0), "s")
src = glob.glob("/kaggle/input/*/metadata.jsonl")[0]; ds = os.path.dirname(src)
work = "/kaggle/temp/ds"; shutil.copytree(ds, work, dirs_exist_ok=True, ignore=shutil.ignore_patterns("*.txt", "dataset-metadata.json"))
log("images:", len(glob.glob(work + "/*.jpg")))
subprocess.run(["wget", "-q", "-O", "train.py",
                "https://raw.githubusercontent.com/huggingface/diffusers/v0.34.0/examples/dreambooth/train_dreambooth_lora_sdxl.py"], check=True)
cmd = ["accelerate", "launch", "--num_processes", "1", "--mixed_precision", "fp16", "train.py",
       "--pretrained_model_name_or_path", "stabilityai/stable-diffusion-xl-base-1.0",
       "--pretrained_vae_model_name_or_path", "madebyollin/sdxl-vae-fp16-fix",
       "--dataset_name", work, "--image_column", "image", "--caption_column", "text",
       "--instance_prompt", "lexink style", "--resolution", "1024", "--center_crop",
       "--train_batch_size", "1", "--gradient_accumulation_steps", "2", "--gradient_checkpointing",
       "--learning_rate", "1e-4", "--lr_scheduler", "constant", "--lr_warmup_steps", "0",
       "--max_train_steps", str(STEPS), "--rank", "32", "--mixed_precision", "fp16", "--use_8bit_adam",
       "--checkpointing_steps", "100000", "--seed", "7", "--output_dir", "lora_out", "--report_to", "tensorboard"]
t1 = time.time(); log("training", STEPS, "steps ...")
p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
last = 0
for line in p.stdout:
    if "Steps:" in line and time.time() - last > 60: log(line.strip()[-160:]); last = time.time()
    elif "Error" in line or "error" in line[:40]: log(line.strip()[-300:])
p.wait(); log("train exit", p.returncode, "| train time", round((time.time() - t1) / 60, 1), "min")
if p.returncode != 0: raise SystemExit(p.returncode)
shutil.copy("lora_out/pytorch_lora_weights.safetensors", "lexink_v1.safetensors")
# --- test renders ---
from diffusers import StableDiffusionXLPipeline, AutoencoderKL
vae = AutoencoderKL.from_pretrained("madebyollin/sdxl-vae-fp16-fix", torch_dtype=torch.float16)
pipe = StableDiffusionXLPipeline.from_pretrained("stabilityai/stable-diffusion-xl-base-1.0", vae=vae, torch_dtype=torch.float16).to("cuda")
pipe.load_lora_weights(".", weight_name="lexink_v1.safetensors")
NEG = "photo, photorealistic, 3d render, blurry, low quality, text, letters, watermark, logo, signature, deformed hands, extra fingers"
for t in TEST:
    for seed in t.get("seeds", [1, 2]):
        t2 = time.time()
        img = pipe(prompt=t["prompt"], negative_prompt=NEG, width=t.get("w", 832), height=t.get("h", 1216), num_inference_steps=32,
                   guidance_scale=6.5, cross_attention_kwargs={"scale": t.get("lora", 1.0)},
                   generator=torch.Generator("cuda").manual_seed(seed)).images[0]
        img.save(f"{t['name']}_s{seed}.png"); log(t["name"], seed, round(time.time() - t2, 1), "s")
log("TOTAL", round((time.time() - t0) / 60, 1), "min")
