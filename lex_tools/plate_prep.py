"""Prepare AI image plates for 2.5D: resize, depth map (Depth Anything V2 Small, Apache-2.0), and cutouts (rembg, MIT)
for character/prop images on white backgrounds.  python -m lex_tools.plate_prep --inp plates --out prepped
"""
import argparse, os
from PIL import Image
import numpy as np


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--inp"); ap.add_argument("--out"); a = ap.parse_args(); os.makedirs(a.out, exist_ok=True)
    from transformers import pipeline
    depth = pipeline("depth-estimation", model="depth-anything/Depth-Anything-V2-Small-hf", device=-1)
    from rembg import remove, new_session
    sess = new_session("isnet-general-use")
    for f in sorted(os.listdir(a.inp)):
        if not f.endswith(".png"): continue
        name = f[:-4]; im = Image.open(os.path.join(a.inp, f)).convert("RGB")
        if name.startswith("B"):
            im2 = im.resize((1920, int(1920 * im.height / im.width)), Image.LANCZOS); im2.save(os.path.join(a.out, name + ".jpg"), quality=92)
            d = depth(im.resize((1024, int(1024 * im.height / im.width))))["depth"]
            arr = np.asarray(d).astype(np.float32); arr = (arr - arr.min()) / (arr.max() - arr.min() + 1e-6)
            Image.fromarray((arr * 255).astype(np.uint8)).resize((960, int(960 * im.height / im.width)), Image.BICUBIC).save(os.path.join(a.out, name + "_d.png"))
            print("plate", name)
        else:
            cut = remove(im, session=sess)
            bb = cut.getbbox(); cut = cut.crop(bb); cut.thumbnail((1400, 1400)); cut.save(os.path.join(a.out, name + ".png"))
            print("cutout", name, cut.size)


if __name__ == "__main__":
    main()
