"""Studio-style voice enhancement with ClearerVoice-Studio (Apache-2.0, runtime only):
MossFormer2_SE_48K (speech enhancement / denoise) then MossFormer2_SR_48K (bandwidth super-resolution to 48 kHz).
  python -m lex_tools.voice_enhance --inp voice_in/x.wav --out enh
"""
import argparse, os, shutil


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--inp"); ap.add_argument("--out", default="enh"); a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    from clearvoice import ClearVoice
    se = ClearVoice(task="speech_enhancement", model_names=["MossFormer2_SE_48K"])
    o = se(input_path=a.inp, online_write=False); se.write(o, output_path=f"{a.out}/se.wav"); print("SE done")
    sr = ClearVoice(task="speech_super_resolution", model_names=["MossFormer2_SR_48K"])
    o = sr(input_path=f"{a.out}/se.wav", online_write=False); sr.write(o, output_path=f"{a.out}/se_sr.wav"); print("SR done")
    o = sr(input_path=a.inp, online_write=False); sr.write(o, output_path=f"{a.out}/sr_only.wav"); print("SR-only done")


if __name__ == "__main__":
    main()
