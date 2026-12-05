"""Voice Lab: make several narrator candidates and SCORE them objectively (no ears needed).
Candidates (same text):
  L0  baseline: old Lex Qwen voice (30 s from Case #09 voiceover)
  A0  Ashish raw recording
  A1  Ashish recording -> ClearerVoice SE 48K (denoise + dereverb)
  X1  Qwen Base clone, x_vector_only (timbre only, no room copied) from A1
  X2  Qwen Base clone, full mode (ICL) from A1
  U1  Qwen VoiceDesign US deep narrator (pure AI, Lex-like clean)
  U2  Qwen Base clone, full mode, from U1 (how a full video would sound)
Each AI candidate also gets ClearerVoice SR 48K (suffix _sr).
Scores: DNSMOS (P808, SIG, BAK, OVRL; Microsoft, via torchmetrics), reverb decay (ms), bandwidth (kHz).
  python -m lex_tools.voice_lab --dir voice_in --out lab
"""
import argparse, json, os, subprocess
import numpy as np, soundfile as sf

TEXT = ("Every time you drive, your car is quietly taking notes. How hard you brake. How fast you take corners. "
        "What time you get home at night. And in some cases, that data didn't stay with you. It was sold, and it ended up "
        "in front of the people who set your insurance price. So here's the real question: who's actually riding in your car?")
DESIGN = ("An American man in his late twenties, national TV news anchor and documentary narrator. Strong, clear General American "
          "accent. Deep, full, warm baritone, confident and engaging. Dry, close-miked studio recording, no echo, no room, no noise.")


NAMES = ["L0", "A0", "A1", "X1", "X1_sr", "X2", "X2_sr", "U1", "U1_sr", "U2", "U2_sr"]


def load16(p):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", p, "-ac", "1", "-ar", "16000", "/tmp/_s.wav"], check=True)
    a, _ = sf.read("/tmp/_s.wav"); return a.astype(np.float32)


def decay_ms(a, sr=16000):
    hop = int(0.01 * sr); fr = a[: len(a) // hop * hop].reshape(-1, hop)
    e = 10 * np.log10((fr ** 2).mean(1) + 1e-12); out = []
    peak = np.percentile(e, 95)
    i = 0
    while i < len(e) - 100:
        if e[i] > peak - 12 and e[i + 1] < e[i] - 1:
            start = e[i]; j = i
            while j < min(i + 100, len(e) - 1) and e[j] > start - 30: j += 1
            if e[j] <= start - 30 and all(e[k] < start for k in range(i + 1, j)):
                out.append((j - i) * 10); i = j; continue
        i += 1
    return float(np.median(out)) if out else -1, len(out)


def bandwidth_khz(p):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", p, "-ac", "1", "-ar", "48000", "/tmp/_b.wav"], check=True)
    a, _ = sf.read("/tmp/_b.wav"); n = 4096; fr = a[: len(a) // n * n].reshape(-1, n); e = (fr ** 2).mean(1); fr = fr[e > np.percentile(e, 50)]
    sp = 20 * np.log10(np.abs(np.fft.rfft(fr * np.hanning(n), axis=1)).mean(0) + 1e-9); f = np.fft.rfftfreq(n, 1 / 48000)
    ref = sp[(f > 500) & (f < 2000)].mean(); ok = f[sp > ref - 50]
    return round(float(ok.max()) / 1000, 1)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--dir"); ap.add_argument("--out", default="lab"); ap.add_argument("--stage"); a = ap.parse_args()
    o = a.out; os.makedirs(o, exist_ok=True); d = a.dir
    {"se": stage_se, "gen": stage_gen, "sr": stage_sr, "score": stage_score}[a.stage](o, d)


def stage_se(o, d):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{d}/lex_qwen_baseline.wav", f"{o}/L0.wav"], check=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{d}/ashish_raw.wav", f"{o}/A0.wav"], check=True)
    from clearvoice import ClearVoice
    se = ClearVoice(task="speech_enhancement", model_names=["MossFormer2_SE_48K"])
    se.write(se(input_path=f"{o}/A0.wav", online_write=False), output_path=f"{o}/A1.wav"); print("A1")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{o}/A1.wav", "-ac", "1", "-ar", "24000", f"{o}/_ref24.wav"], check=True)


def stage_gen(o, d):
    import torch
    from qwen_tts import Qwen3TTSModel
    torch.set_num_threads(os.cpu_count() or 4)
    reftxt = open(f"{d}/ashish_ref.txt").read().strip()
    m = Qwen3TTSModel.from_pretrained("Qwen/Qwen3-TTS-12Hz-1.7B-Base", torch_dtype=torch.float32)
    for name, xv in (("X1", True), ("X2", False)):
        p = m.create_voice_clone_prompt(ref_audio=f"{o}/_ref24.wav", ref_text=reftxt, x_vector_only_mode=xv)
        with torch.inference_mode():
            w, sr = m.generate_voice_clone(text=TEXT, voice_clone_prompt=p, language="english")
        sf.write(f"{o}/{name}.wav", np.asarray(w[0], np.float32), sr); print(name)
    dm = Qwen3TTSModel.from_pretrained("Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign", torch_dtype=torch.float32)
    with torch.inference_mode():
        w, sr = dm.generate_voice_design(text=TEXT, instruct=DESIGN, language="English")
    sf.write(f"{o}/U1.wav", np.asarray(w[0], np.float32), sr); del dm; print("U1")
    p = m.create_voice_clone_prompt(ref_audio=f"{o}/U1.wav", ref_text=TEXT, x_vector_only_mode=False)
    with torch.inference_mode():
        w, sr = m.generate_voice_clone(text="Two people. Same store. Same cart. Same price on every shelf. One pays cash. One taps a rewards card. "
                                       "And here's the part nobody tells you: the person paying cash just chipped in for the other guy's cash back.",
                                       voice_clone_prompt=p, language="english")
    sf.write(f"{o}/U2.wav", np.asarray(w[0], np.float32), sr); print("U2")


def stage_sr(o, d):
    from clearvoice import ClearVoice
    srm = ClearVoice(task="speech_super_resolution", model_names=["MossFormer2_SR_48K"])
    for n in ("X1", "X2", "U1", "U2"):
        srm.write(srm(input_path=f"{o}/{n}.wav", online_write=False), output_path=f"{o}/{n}_sr.wav")


def stage_score(o, d):
    import torch
    from torchmetrics.functional.audio.dnsmos import deep_noise_suppression_mean_opinion_score as dnsmos
    rows = []
    for n in NAMES:
        x = load16(f"{o}/{n}.wav")
        s = dnsmos(torch.tensor(x), 16000, False).numpy().tolist()
        dms, cnt = decay_ms(x)
        rows.append({"name": n, "p808": round(s[0], 2), "sig": round(s[1], 2), "bak": round(s[2], 2), "ovrl": round(s[3], 2),
                     "decay_ms": dms, "offsets": cnt, "bw_khz": bandwidth_khz(f"{o}/{n}.wav")})
        print(rows[-1])
    json.dump(rows, open(f"{o}/scores.json", "w"), indent=1)


if __name__ == "__main__":
    main()
