"""Gemini watches a finished film file (Files API) and lists visible mistakes. python -m lex_tools.film_review --url URL"""
import argparse, os, time, requests
from . import ai
ap = argparse.ArgumentParser(); ap.add_argument("--url"); ap.add_argument("--dur", type=int, default=366); a = ap.parse_args()
K = {"x-goog-api-key": ai._key()}; d = requests.get(a.url, timeout=300).content; print("bytes", len(d))
r = requests.post("https://generativelanguage.googleapis.com/upload/v1beta/files", headers={**K, "X-Goog-Upload-Protocol": "resumable", "X-Goog-Upload-Command": "start", "X-Goog-Upload-Header-Content-Length": str(len(d)), "X-Goog-Upload-Header-Content-Type": "video/mp4"}, json={"file": {"display_name": "film"}}, timeout=60)
f = requests.post(r.headers["X-Goog-Upload-URL"], headers={"X-Goog-Upload-Offset": "0", "X-Goog-Upload-Command": "upload, finalize"}, data=d, timeout=600).json()["file"]
while f["state"] == "PROCESSING": time.sleep(6); f = requests.get(ai.BASE + f["name"], headers=K, timeout=60).json()
print(f["state"])
P = ("You are a strict quality checker for a 3D animated documentary about airplane oxygen masks. Watch AND listen to this part. List only real, visible or audible mistakes, "
     "each with exact time (m:ss in the full film), what is wrong and severity 1-5: flicker or black flashes, objects or hands passing through things, floating objects, broken hands or faces, "
     "frozen or jerky movement, picture that does not match the spoken words, voice hard to hear, music too loud, clicks or cut-off words, wrong or misspelled text. Stylized 3D people are intended. "
     "If a category is fine say so in one line. End with a score out of 10 for picture, movement, sound.")
for s in range(0, a.dur, 61):
    e = min(s + 61, a.dur); b = {"contents": [{"role": "user", "parts": [{"file_data": {"file_uri": f["uri"], "mime_type": "video/mp4"}, "video_metadata": {"start_offset": f"{s}s", "end_offset": f"{e}s", "fps": 4}}, {"text": P + f" This part is {s//60}:{s%60:02d} to {e//60}:{e%60:02d}."}]}], "generationConfig": {"temperature": 0.1}}
    done = False
    for m in ai._client().models[:4]:
        for _ in range(3):
            q = requests.post(ai.BASE + f"models/{m}:generateContent", headers=K, json=b, timeout=600)
            if q.status_code == 429: time.sleep(45); continue
            if q.status_code == 200:
                t = "".join(p.get("text", "") for p in (q.json().get("candidates") or [{}])[0].get("content", {}).get("parts", []) if not p.get("thought"))
                if t.strip(): print(f"=== {s}-{e} [{m}]\n{t}", flush=True); done = True
            else: print(m, q.status_code, q.text[:120])
            break
        if done: break
requests.delete(ai.BASE + f["name"], headers=K, timeout=60)
