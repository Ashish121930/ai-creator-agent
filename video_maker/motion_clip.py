"""
Motion Clip: turn one still scene image into a short moving clip with Wan 2.2 (Apache-2.0),
using free Hugging Face ZeroGPU Spaces. Needs HF_TOKEN (a free "Read" token) for daily GPU quota.

  python -m video_maker.motion_clip --image scene.png --prompt "clouds drift, candle flickers" --out clip.mp4

It tries several public Wan 2.2 Spaces in turn, so one Space being down doesn't stop the run.
"""
from __future__ import annotations

import argparse
import os
import shutil
import sys
import tempfile
import time

from PIL import Image

STYLE = ("2D comic illustration style, bold black outlines, keep the exact same art style and colors, "
         "subtle natural motion, stable camera, no new objects, no text")
NEG = ("photorealistic, 3D render, style change, morphing faces, extra fingers, deformed hands, flicker, "
       "text, watermark, subtitles, blurry, low quality, static frame")

# (space id, function that maps our inputs to that Space's /generate_video arguments)
SPACES = [
    ("zerogpu-aoti/wan2-2-fp8da-aoti-faster",
     lambda img, p, s: dict(input_image=img, prompt=p, steps=6, negative_prompt=NEG, duration_seconds=s,
                            guidance_scale=1, guidance_scale_2=1, seed=42, randomize_seed=False)),
    ("r3gm/wan2-2-fp8da-aoti-preview",
     lambda img, p, s: dict(input_image=img, prompt=p, steps=6, negative_prompt=NEG, duration_seconds=s,
                            guidance_scale=1, guidance_scale_2=1, seed=42, randomize_seed=False)),
    ("KingNish/wan2-2-fast",
     lambda img, p, s: dict(input_image=img, prompt=p, height=512, width=896, negative_prompt=NEG,
                            duration_seconds=s, guidance_scale=1.0, steps=4, seed=42, randomize_seed=False)),
]


def prepare(path: str) -> str:
    """16:9, sides a multiple of 32, as the Wan Spaces expect."""
    im = Image.open(path).convert("RGB")
    w, h = 896, 512
    s = max(w / im.width, h / im.height)
    im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    x, y = (im.width - w) // 2, (im.height - h) // 2
    out = tempfile.mktemp(suffix=".png")
    im.crop((x, y, x + w, y + h)).save(out)
    return out


def make_clip(image: str, prompt: str, out: str, seconds: float = 3.0) -> str:
    from gradio_client import Client, handle_file
    token = os.getenv("HF_TOKEN", "").strip() or None
    img = handle_file(prepare(image))
    full = f"{prompt.strip().rstrip('.')}. {STYLE}"
    errors = []
    for space, args in SPACES:
        for attempt in range(2):
            try:
                print(f"-> {space} (try {attempt + 1})", flush=True)
                c = Client(space, token=token, verbose=False)
                res = c.predict(**args(img, full, seconds), api_name="/generate_video")
                video = res[0] if isinstance(res, (list, tuple)) else res
                if isinstance(video, dict):
                    video = video.get("video") or video.get("path")
                shutil.copy(video, out)
                print(f"OK {out} via {space}", flush=True)
                return out
            except Exception as e:  # space busy, quota, or down: try again, then the next one
                msg = str(e).splitlines()[0][:200]
                errors.append(f"{space}: {msg}")
                print(f"   failed: {msg}", flush=True)
                if "quota" in msg.lower() or "exceeded" in msg.lower():
                    break
                time.sleep(20)
    raise RuntimeError("All Wan 2.2 Spaces failed:\n" + "\n".join(errors))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--image", required=True)
    ap.add_argument("--prompt", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--seconds", type=float, default=3.0)
    a = ap.parse_args()
    try:
        make_clip(a.image, a.prompt, a.out, a.seconds)
    except RuntimeError as e:
        print(e)
        sys.exit(1)


if __name__ == "__main__":
    main()
