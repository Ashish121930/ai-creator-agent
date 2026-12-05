"""Lex voiceover with Qwen3-TTS (Apache-2.0 models; the engines inside Voicebox), consistent voice for every line.
Step 1 (ref):   VoiceDesign 1.7B creates ONE reference clip of Lex from a text description.
Step 2 (shard): Base 1.7B clones that reference for every line (same voice all video). Runs in N parallel shards.
Step 3 (merge): joins lines with pauses (longer at section changes), writes vo.wav + segs.json.
  python -m lex_tools.qwen_vo ref   --out vo
  python -m lex_tools.qwen_vo shard --lines jobs/x.json --ref vo/ref.wav --k 0 --n 4 --out vo
  python -m lex_tools.qwen_vo merge --lines jobs/x.json --out vo
"""
import argparse, json, os, sys, time
import numpy as np, soundfile as sf

DESIGN = ("A confident, warm American man in his forties, a friendly detective narrating a documentary. "
          "Medium-deep, clear voice, slightly gravelly, General American accent, steady and engaging, subtle dry humor.")
REF_TEXT = ("Every case starts with a small clue. A receipt, a fee, a number nobody explains. "
            "I follow the money, one step at a time, until the whole story makes sense.")


def ref(out):
    import torch
    from qwen_tts import Qwen3TTSModel
    torch.set_num_threads(os.cpu_count() or 4)
    m = Qwen3TTSModel.from_pretrained("Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign", torch_dtype=torch.float32)
    with torch.inference_mode():
        w, sr = m.generate_voice_design(text=REF_TEXT, instruct=DESIGN, language="English")
    sf.write(f"{out}/ref.wav", np.asarray(w[0], np.float32), sr)
    open(f"{out}/ref.txt", "w").write(REF_TEXT); print("ref done", len(w[0]) / sr, "s")


def shard(lines, refwav, k, n, out):
    import torch
    from qwen_tts import Qwen3TTSModel
    torch.set_num_threads(os.cpu_count() or 4)
    L = [x for x in json.load(open(lines)) if x["i"] % n == k]
    m = Qwen3TTSModel.from_pretrained("Qwen/Qwen3-TTS-12Hz-1.7B-Base", torch_dtype=torch.float32)
    prompt = m.create_voice_clone_prompt(ref_audio=refwav, ref_text=open(os.path.join(os.path.dirname(refwav), "ref.txt")).read().strip(),
                                         x_vector_only_mode=False)
    for x in L:
        t = time.time()
        with torch.inference_mode():
            w, sr = m.generate_voice_clone(text=x["text"], voice_clone_prompt=prompt, language="english")
        sf.write(f"{out}/line_{x['i']:03d}.wav", np.asarray(w[0], np.float32), sr)
        print(x["i"], round(time.time() - t, 1), "s", flush=True)


def merge(lines, out):
    L = json.load(open(lines)); parts, segs, t, prev, sr0 = [], [], 0.0, None, None
    for x in L:
        y, sr = sf.read(f"{out}/line_{x['i']:03d}.wav", dtype="float32"); sr0 = sr0 or sr
        nz = np.where(np.abs(y) > 0.01)[0]
        if len(nz): y = y[max(0, nz[0] - int(0.03 * sr)): nz[-1] + int(0.08 * sr)]
        gap = 0.8 if x["sec"] != prev else 0.32
        parts += [np.zeros(int(gap * sr), np.float32), y]; t += gap
        segs.append({"i": x["i"], "sec": x["sec"], "text": x["text"], "start": round(t, 3), "end": round(t + len(y) / sr, 3)})
        t += len(y) / sr; prev = x["sec"]
    sf.write(f"{out}/vo.wav", np.concatenate(parts + [np.zeros(sr0, np.float32)]), sr0)
    json.dump(segs, open(f"{out}/segs.json", "w"), indent=1); print("merged", round(t / 60, 2), "min")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("mode"); ap.add_argument("--out", default="vo")
    ap.add_argument("--lines"); ap.add_argument("--ref"); ap.add_argument("--k", type=int, default=0); ap.add_argument("--n", type=int, default=1)
    a = ap.parse_args(); os.makedirs(a.out, exist_ok=True)
    {"ref": lambda: ref(a.out), "shard": lambda: shard(a.lines, a.ref, a.k, a.n, a.out), "merge": lambda: merge(a.lines, a.out)}[a.mode]()
