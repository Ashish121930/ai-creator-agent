"""Check which Gemini image models work on this (free) key, and save one test image."""
import base64, requests
from .gemini import BASE, _key

def main():
    r = requests.get(BASE + "models", params={"key": _key(), "pageSize": 200}, timeout=30)
    names = [m["name"].replace("models/", "") for m in r.json().get("models", [])
             if "image" in m["name"] and "generateContent" in m.get("supportedGenerationMethods", [])]
    print("image models:", names, flush=True)
    prompt = ("A tired office worker at a desk at night, glowing phone, papers everywhere, flat 2D illustration, "
              "bold clean outlines, flat colors, dark moody palette with red and yellow accents, 16:9")
    for m in names:
        body = {"contents": [{"parts": [{"text": prompt}]}],
                "generationConfig": {"responseModalities": ["TEXT", "IMAGE"]}}
        try:
            x = requests.post(BASE + f"models/{m}:generateContent", params={"key": _key()}, json=body, timeout=180)
        except Exception as e:
            print(m, "ERROR", e); continue
        if x.status_code != 200:
            print(m, "HTTP", x.status_code, x.text.replace("\n", " ")[:160], flush=True); continue
        for p in x.json()["candidates"][0]["content"]["parts"]:
            if "inlineData" in p:
                open(f"test_image_{m}.png", "wb").write(base64.b64decode(p["inlineData"]["data"]))
                print(m, "OK -> image saved", flush=True); break
        else:
            print(m, "200 but no image", flush=True)

if __name__ == "__main__":
    main()
