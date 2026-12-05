"""US-accent voice in Ashish's timbre, clean output (no converter artifacts):
 1) Qwen VoiceDesign: strong General American narrator reads TEXT  -> D.wav
 2) OpenVoice V2 ToneColorConverter: D -> Ashish timbre            -> V.wav
 3) denoise V (ffmpeg), use it as the reference for Qwen Base clone (full mode copies accent + timbre)
 4) Qwen Base clone reads TEXT + test lines                         -> final_*.wav (clean 24 kHz)
  python -m lex_tools.accent_chain --ref voice_in/ashish_ref.wav --lines jobs/voice_test_lines.json --out acc
"""
import argparse, json, os, subprocess
import numpy as np, soundfile as sf
from .accent_vc import TEXT

DESIGN = ("An American man in his late twenties from the Midwest, national TV news anchor and documentary narrator. "
          "Strong, clear General American accent with crisp American R sounds. Deep, full, warm baritone, confident and engaging. "
          "Clean studio microphone, no background noise.")


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--ref"); ap.add_argument("--lines"); ap.add_argument("--out", default="acc")
    a = ap.parse_args(); os.makedirs(a.out, exist_ok=True)
    import torch
    from qwen_tts import Qwen3TTSModel
    torch.set_num_threads(os.cpu_count() or 4)
    d = Qwen3TTSModel.from_pretrained("Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign", torch_dtype=torch.float32)
    with torch.inference_mode():
        w, sr = d.generate_voice_design(text=TEXT, instruct=DESIGN, language="English")
    sf.write(f"{a.out}/D.wav", np.asarray(w[0], np.float32), sr); del d; print("D done")
    from huggingface_hub import hf_hub_download
    from openvoice.api import ToneColorConverter, OpenVoiceBaseClass
    cfg = hf_hub_download("myshell-ai/OpenVoiceV2", "converter/config.json")
    ck = hf_hub_download("myshell-ai/OpenVoiceV2", "converter/checkpoint.pth")
    c = ToneColorConverter.__new__(ToneColorConverter); OpenVoiceBaseClass.__init__(c, cfg, device="cpu")
    c.watermark_model = None; c.version = getattr(c.hps, "_version_", "v1"); c.load_ckpt(ck)
    c.convert(audio_src_path=f"{a.out}/D.wav", src_se=c.extract_se([f"{a.out}/D.wav"]), tgt_se=c.extract_se([a.ref]),
              output_path=f"{a.out}/V.wav", tau=0.3); print("V done")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{a.out}/V.wav", "-af",
                    "highpass=f=70,afftdn=nr=14:nf=-50,agate=threshold=0.02:ratio=6:attack=3:release=150,loudnorm=I=-16:TP=-1.5",
                    "-ar", "24000", "-ac", "1", f"{a.out}/Vref.wav"], check=True)
    m = Qwen3TTSModel.from_pretrained("Qwen/Qwen3-TTS-12Hz-1.7B-Base", torch_dtype=torch.float32)
    p = m.create_voice_clone_prompt(ref_audio=f"{a.out}/Vref.wav", ref_text=TEXT, x_vector_only_mode=False)
    texts = [TEXT] + [x["text"] for x in json.load(open(a.lines))[:6]]
    parts = []
    for i, t in enumerate(texts):
        with torch.inference_mode():
            w, sr = m.generate_voice_clone(text=t, voice_clone_prompt=p, language="english")
        parts += [np.asarray(w[0], np.float32), np.zeros(int(sr * (0.8 if i == 0 else 0.35)), np.float32)]
        print("line", i)
    sf.write(f"{a.out}/final.wav", np.concatenate(parts), sr)


if __name__ == "__main__":
    main()
