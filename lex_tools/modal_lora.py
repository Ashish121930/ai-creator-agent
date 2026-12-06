"""Lex Style Lab on Modal (serverless GPU, no queue) - backup for Kaggle.
Trains the SDXL house-style LoRA ("lexink style") and renders the same test scenes as style_lab.py.
  DATA_DIR=la/lora/lexink_v1 modal run lex_tools/modal_lora.py --slug lexink-v1 --steps 1000 --gpu L4
Outputs go to Modal Volume "lex-cache" at /out/<slug>/ (lexink_v1.safetensors, *.png, progress.txt).
Base model SDXL 1.0 (OpenRAIL++-M, commercial use allowed). Free Starter credits only; hard timeout keeps cost bounded.
"""
import json, os, sys, glob, time, shutil, subprocess
import modal

DATA = os.environ.get("DATA_DIR", "la/lora/lexink_v1")
GPU = os.environ.get("MODAL_GPU", "L4")
app = modal.App("lex-style-lab")
vol = modal.Volume.from_name("lex-cache", create_if_missing=True)
image = (modal.Image.debian_slim(python_version="3.11").apt_install("wget")
         .pip_install("torch==2.6.0", "torchvision==0.21.0", "diffusers==0.34.0", "transformers==4.53.2", "accelerate==1.8.1",
                      "peft==0.16.0", "bitsandbytes==0.46.0", "datasets", "sentencepiece", "tensorboard", "huggingface_hub[hf_transfer]")
         .env({"HF_HOME": "/cache/hf", "HF_HUB_ENABLE_HF_TRANSFER": "1"}))
if os.path.isdir(DATA):
    image = image.add_local_dir(DATA, "/data", ignore=["*.txt", "dataset-metadata.json"])

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
try:
    from style_lab import TESTS
except Exception:
    TESTS = []


@app.function(image=image, gpu=GPU, volumes={"/cache": vol}, timeout=75 * 60)
def train(slug: str, steps: int, tests: list):
    out = f"/cache/out/{slug}"; os.makedirs(out, exist_ok=True); t0 = time.time()
    LOG = open(f"{out}/progress.txt", "a")
    def log(*a):
        s = " ".join(str(x) for x in a); print(s, flush=True); LOG.write(s + "\n"); LOG.flush()
    import torch
    log("GPU:", torch.cuda.get_device_name(0), "| images:", len(glob.glob("/data/*.jpg")))
    subprocess.run(["wget", "-q", "-O", "/root/train.py",
                    "https://raw.githubusercontent.com/huggingface/diffusers/v0.34.0/examples/dreambooth/train_dreambooth_lora_sdxl.py"], check=True)
    cmd = ["accelerate", "launch", "--num_processes", "1", "--mixed_precision", "fp16", "/root/train.py",
           "--pretrained_model_name_or_path", "stabilityai/stable-diffusion-xl-base-1.0",
           "--pretrained_vae_model_name_or_path", "madebyollin/sdxl-vae-fp16-fix",
           "--dataset_name", "/data", "--image_column", "image", "--caption_column", "text",
           "--instance_prompt", "lexink style", "--resolution", "1024", "--center_crop",
           "--train_batch_size", "1", "--gradient_accumulation_steps", "2", "--gradient_checkpointing",
           "--learning_rate", "1e-4", "--lr_scheduler", "constant", "--lr_warmup_steps", "0",
           "--max_train_steps", str(steps), "--rank", "32", "--mixed_precision", "fp16", "--use_8bit_adam",
           "--checkpointing_steps", "100000", "--seed", "7", "--output_dir", "/root/lora_out", "--report_to", "tensorboard"]
    t1 = time.time(); log("training", steps, "steps ...")
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True); last = 0
    for line in p.stdout:
        if "Steps:" in line and time.time() - last > 60: log(line.strip()[-160:]); last = time.time(); vol.commit()
        elif "Error" in line or "error" in line[:40]: log(line.strip()[-300:])
    p.wait(); log("train exit", p.returncode, "| train", round((time.time() - t1) / 60, 1), "min")
    if p.returncode != 0:
        vol.commit(); raise SystemExit(p.returncode)
    shutil.copy("/root/lora_out/pytorch_lora_weights.safetensors", f"{out}/lexink_v1.safetensors"); vol.commit()
    from diffusers import StableDiffusionXLPipeline, AutoencoderKL
    vae = AutoencoderKL.from_pretrained("madebyollin/sdxl-vae-fp16-fix", torch_dtype=torch.float16)
    pipe = StableDiffusionXLPipeline.from_pretrained("stabilityai/stable-diffusion-xl-base-1.0", vae=vae, torch_dtype=torch.float16).to("cuda")
    pipe.load_lora_weights(out, weight_name="lexink_v1.safetensors")
    NEG = "photo, photorealistic, 3d render, blurry, low quality, text, letters, watermark, logo, signature, deformed hands, extra fingers"
    for t in tests:
        for seed in t.get("seeds", [1, 2]):
            img = pipe(prompt=t["prompt"], negative_prompt=NEG, width=t.get("w", 832), height=t.get("h", 1216), num_inference_steps=30,
                       guidance_scale=6.5, cross_attention_kwargs={"scale": t.get("lora", 1.0)},
                       generator=torch.Generator("cuda").manual_seed(seed)).images[0]
            img.save(f"{out}/{t['name']}_s{seed}.png"); log("render", t["name"], seed)
    log("TOTAL", round((time.time() - t0) / 60, 1), "min"); vol.commit()


@app.local_entrypoint()
def main(slug: str = "lexink-v1", steps: int = 1000):
    train.remote(slug, steps, TESTS)
