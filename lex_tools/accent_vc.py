"""Accent test for Ashish's voice (US-leaning accent, his own timbre). Three variants, same text:
  X: Qwen3-TTS Base clone with x_vector_only_mode=True  (timbre only, accent/prosody from the model)
  D: Qwen3-TTS VoiceDesign US narrator -> base clip
  V: D converted to Ashish's timbre with OpenVoice V2 ToneColorConverter (MIT, runtime only)
  python -m lex_tools.accent_vc --ref voice_in/ashish_ref.wav --out acc
"""
import argparse, os
import numpy as np, soundfile as sf

TEXT = ("Every time you drive, your car is quietly taking notes. How hard you brake. How fast you take corners. "
        "What time you get home at night. And in some cases, that data didn't stay with you. It was sold, and it ended up "
        "in front of the people who set your insurance price. So here's the real question: who's actually riding in your car?")
DESIGN = ("A confident American man in his late twenties, documentary narrator. Deep, full, warm baritone, "
          "General American accent, clear studio recording, steady and engaging.")


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--ref"); ap.add_argument("--out", default="acc"); a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    import torch
    from qwen_tts import Qwen3TTSModel
    torch.set_num_threads(os.cpu_count() or 4)
    reftxt = open(a.ref[:-4] + ".txt").read().strip()
    m = Qwen3TTSModel.from_pretrained("Qwen/Qwen3-TTS-12Hz-1.7B-Base", torch_dtype=torch.float32)
    p = m.create_voice_clone_prompt(ref_audio=a.ref, ref_text=reftxt, x_vector_only_mode=True)
    with torch.inference_mode():
        w, sr = m.generate_voice_clone(text=TEXT, voice_clone_prompt=p, language="english")
    sf.write(f"{a.out}/X_timbre_only.wav", np.asarray(w[0], np.float32), sr); print("X done")
    del m
    d = Qwen3TTSModel.from_pretrained("Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign", torch_dtype=torch.float32)
    with torch.inference_mode():
        w, sr = d.generate_voice_design(text=TEXT, instruct=DESIGN, language="English")
    sf.write(f"{a.out}/D_us_base.wav", np.asarray(w[0], np.float32), sr); print("D done")
    del d
    from huggingface_hub import hf_hub_download
    cfg = hf_hub_download("myshell-ai/OpenVoiceV2", "converter/config.json")
    ck = hf_hub_download("myshell-ai/OpenVoiceV2", "converter/checkpoint.pth")
    from openvoice.api import ToneColorConverter, OpenVoiceBaseClass
    c = ToneColorConverter.__new__(ToneColorConverter)  # upstream passes enable_watermark to base __init__ (bug)
    OpenVoiceBaseClass.__init__(c, cfg, device="cpu")
    c.watermark_model = None; c.version = getattr(c.hps, "_version_", "v1"); c.load_ckpt(ck)
    src = c.extract_se([f"{a.out}/D_us_base.wav"]); tgt = c.extract_se([a.ref])
    for tau in (0.3, 0.5):
        c.convert(audio_src_path=f"{a.out}/D_us_base.wav", src_se=src, tgt_se=tgt,
                  output_path=f"{a.out}/V_us_myvoice_tau{tau}.wav", tau=tau)
    print("V done")


if __name__ == "__main__":
    main()
