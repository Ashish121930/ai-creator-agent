"""Quick health check: which Gemini models work on this key (with and without Google Search)."""
import requests
from .gemini import BASE, _key, candidate_models


def main():
    models = candidate_models()
    print(f"{len(models)} text models: {', '.join(models)}")
    for m in models[:12]:
        for search in (False, True):
            body = {"contents": [{"role": "user", "parts": [{"text": "Reply with the single word OK."}]}]}
            if search:
                body["tools"] = [{"google_search": {}}]
            try:
                r = requests.post(BASE + f"models/{m}:generateContent", params={"key": _key()}, json=body, timeout=60)
                msg = "OK" if r.status_code == 200 else r.text.replace("\n", " ")[:140]
                print(f"{m:40s} search={search!s:5s} HTTP {r.status_code} {msg}", flush=True)
            except Exception as e:
                print(f"{m:40s} search={search!s:5s} ERROR {e}", flush=True)


if __name__ == "__main__":
    main()
