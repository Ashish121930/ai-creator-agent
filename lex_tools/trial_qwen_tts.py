"""Trial: Qwen3-TTS engines (the main engines inside Voicebox, MIT app / Apache-2.0 models)
for Lex's voice. Runtime use only - nothing from Voicebox is copied here.

Variants:
  design  - Qwen3-TTS 1.7B VoiceDesign: voice described in words + per-line emotion
  clone06 - Qwen3-TTS 0.6B Base: clones Lex's current Kokoro voice from a reference clip
  clone17 - Qwen3-TTS 1.7B Base: same clone, bigger model
Writes one wav per line per variant + a joined comparison wav + timings.json.
"""
import argparse, json, os, time
import numpy as np, soundfile as sf, torch

LINES = [
    ("hook", "Case closed? Not even close. Look at your very first payment.",
     "Speak with dramatic suspense, a short pause after 'Not even close'."),
    ("shock", "That's about thirteen hundred eighty dollars a month, on top of the mortgage.",
     "Sound genuinely surprised and a little alarmed, stressing 'thirteen hundred eighty'."),
    ("cta", "This is evidence, not advice. Subscribe, and tell me which bill Lex should investigate next.",
     "Calm, warm and confident, friendly ending."),
]
DESIGN = ("A confident American male detective in his forties. Warm, slightly gravelly baritone, "
          "clear General American accent, documentary narrator pace, subtle dry humor.")


def gen_design(out, timings):
    from qwen_tts import Qwen3TTSModel
    m = Qwen3TTSModel.from_pretrained("Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign",
                                      torch_dtype=torch.float32, low_cpu_mem_usage=False)
    res = []
    for key, text, emo in LINES:
        t = time.time()
        with torch.inference_mode():
            wavs, sr = m.generate_voice_design(text=text, instruct=f"{DESIGN} {emo}", language="English")
        res.append((key, wavs[0], sr)); timings[f"design_{key}"] = round(time.time() - t, 1)
    del m
    return res


def gen_clone(size, ref_wav, ref_txt, timings):
    from qwen_tts import Qwen3TTSModel
    m = Qwen3TTSModel.from_pretrained(f"Qwen/Qwen3-TTS-12Hz-{size}-Base",
                                      torch_dtype=torch.float32, low_cpu_mem_usage=False)
    prompt = m.create_voice_clone_prompt(ref_audio=ref_wav, ref_text=ref_txt, x_vector_only_mode=False)
    res = []
    for key, text, emo in LINES:
        t = time.time()
        with torch.inference_mode():
            try:
                wavs, sr = m.generate_voice_clone(text=text, voice_clone_prompt=prompt,
                                                  language="english", instruct=emo)
            except TypeError:
                wavs, sr = m.generate_voice_clone(text=text, voice_clone_prompt=prompt, language="english")
        res.append((key, wavs[0], sr)); timings[f"clone{size}_{key}"] = round(time.time() - t, 1)
    del m
    return res


def save(out, name, res):
    parts = []
    for key, w, sr in res:
        w = np.asarray(w, dtype=np.float32)
        sf.write(f"{out}/{name}_{key}.wav", w, sr)
        parts += [w, np.zeros(int(sr * 0.6), np.float32)]
    sf.write(f"{out}/{name}_ALL.wav", np.concatenate(parts), res[0][2])


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--ref", required=True); ap.add_argument("--reftxt", required=True)
    ap.add_argument("--out", default="tts_trial"); ap.add_argument("--variants", default="design clone0.6B clone1.7B")
    a = ap.parse_args(); os.makedirs(a.out, exist_ok=True)
    torch.set_num_threads(os.cpu_count() or 4)
    ref_txt = open(a.reftxt).read().strip(); timings = {}
    for v in a.variants.split():
        t0 = time.time()
        try:
            if v == "design":
                save(a.out, "design", gen_design(a.out, timings))
            elif v.startswith("clone"):
                size = v[5:]
                save(a.out, f"clone{size}", gen_clone(size, a.ref, ref_txt, timings))
            timings[f"{v}_total_s"] = round(time.time() - t0, 1)
        except Exception as e:  # keep going so one failure doesn't kill the trial
            timings[f"{v}_error"] = repr(e)[:400]
        json.dump(timings, open(f"{a.out}/timings.json", "w"), indent=1)
        print(v, json.dumps(timings), flush=True)
