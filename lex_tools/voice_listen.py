"""Gemini listens to narration files and reports audible faults. python -m lex_tools.voice_listen OUT a.mp3 b.mp3"""
import base64, os, sys, time, requests
from concurrent.futures import ThreadPoolExecutor
K = os.environ["GEMINI_API_KEY"]; B = "https://generativelanguage.googleapis.com"
P = """Listen to this whole English narration for a YouTube documentary (US audience). Act as a strict audio director. Report ONLY what you actually hear.
1. Scores /10: natural delivery, pacing, clarity, emotion fit, consistency from start to end, first 10 seconds, OVERALL.
2. Audible faults with exact mm:ss and the words: mispronounced word, slur, glitch, robotic or odd stress, rushed line, strange pause, breath or noise, sudden change of tone, volume or voice, cut-off word. Say how bad each is (minor / should redo). If there are none, say none. Never invent faults.
3. The one passage most worth re-recording, if any.
Under 250 words."""


def ask(f):
    d = base64.b64encode(open(f, "rb").read()).decode(); last = ""
    for m in ("gemini-flash-latest", "gemini-flash-lite-latest", "gemini-2.5-flash", "gemini-flash-lite-latest"):
        for _ in range(1):
            try:
                r = requests.post(f"{B}/v1beta/models/{m}:generateContent", headers={"x-goog-api-key": K}, timeout=80,
                    json={"contents": [{"parts": [{"inline_data": {"mime_type": "audio/mp3", "data": d}}, {"text": P}]}]})
            except requests.RequestException as e: last = f"{m} {type(e).__name__}"; continue
            if r.ok:
                try: return f"(model {m})\n" + "".join(p.get("text", "") for p in r.json()["candidates"][0]["content"]["parts"])
                except Exception: last = "empty answer"
            else: last = f"{m} {r.status_code}"
            time.sleep(6)
    return "FAILED " + last


if __name__ == "__main__":
    os.makedirs(os.path.dirname(sys.argv[1]) or ".", exist_ok=True)
    with ThreadPoolExecutor(4) as ex: out = list(ex.map(ask, sys.argv[2:]))
    open(sys.argv[1], "w").write("\n\n".join(f"## {os.path.basename(f)}\n{t}" for f, t in zip(sys.argv[2:], out)))
