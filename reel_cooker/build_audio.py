# Builds master timeline + per-language voice tracks (clips sped up by SP, placed per beat) + scaled word timings.
import json, subprocess, os, wave
import numpy as np
D = os.path.dirname(os.path.abspath(__file__)); SP = 1.10; GAP = 0.18; SR = 44100
def dur(p): return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p], capture_output=True, text=True).stdout)
LEN = []
for i in range(1, 8): LEN.append(max(dur(f"{D}/audio/en{i}.mp3"), dur(f"{D}/audio/hi{i}.mp3")) / SP)
starts = [0.0]
for i in range(7): starts.append(starts[-1] + LEN[i] + GAP)
TOTAL = starts[-1] - GAP + 0.35
json.dump({"starts": starts[:7], "ends": starts[1:] , "total": TOTAL, "sp": SP}, open(f"{D}/timeline.json", "w"))
print("starts", [round(s, 2) for s in starts], "total", round(TOTAL, 2), "frames", int(TOTAL * 24))
for lang, wf in (("en", "en_words.json"), ("hi", "hi_words.json")):
    words = json.load(open(f"{D}/{wf}")); out = np.zeros(int(TOTAL * SR) + SR, dtype=np.float32); W = []
    for i in range(1, 8):
        raw = subprocess.run(["ffmpeg", "-v", "error", "-i", f"{D}/audio/{lang}{i}.mp3", "-filter:a", f"atempo={SP}", "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"], capture_output=True).stdout
        a = np.frombuffer(raw, dtype=np.float32); s0 = int(starts[i - 1] * SR); out[s0:s0 + len(a)] += a[:len(out) - s0]
        for w in words[str(i)]: W.append({"w": w["w"], "s": round(starts[i - 1] + w["s"] / SP, 3), "e": round(starts[i - 1] + w["e"] / SP, 3), "beat": i})
    pk = np.abs(out).max(); out = out / pk * .92 if pk > .92 else out
    with wave.open(f"{D}/vo_{lang}.wav", "wb") as wv:
        wv.setnchannels(1); wv.setsampwidth(2); wv.setframerate(SR); wv.writeframes((out * 32767).astype(np.int16).tobytes())
    json.dump(W, open(f"{D}/words_{lang}.json", "w"), ensure_ascii=False); print(lang, len(W), "words")
