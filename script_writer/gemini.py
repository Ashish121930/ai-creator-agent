"""Tiny Gemini API client (REST, free tier friendly). Only needs `requests`."""
from __future__ import annotations

import json
import os
import re
import time

import requests

BASE = "https://generativelanguage.googleapis.com/v1beta/"
SKIP_WORDS = ("tts", "image", "embedding", "audio", "live", "vision", "aqa", "robotics", "computer-use", "nano", "customtools", "gemma")


class GeminiError(Exception):
    pass


def _key() -> str:
    k = os.getenv("GEMINI_API_KEY", "").strip()
    if not k:
        raise GeminiError("GEMINI_API_KEY is missing. Add it in repo Settings -> Secrets -> Actions.")
    return k


def _version(name: str) -> float:
    m = re.search(r"gemini-(\d+(?:\.\d+)?)", name)
    return float(m.group(1)) if m else 0.0


def candidate_models() -> list[str]:
    """Best text models first. GEMINI_MODEL env var overrides everything."""
    forced = os.getenv("GEMINI_MODEL", "").strip()
    if forced:
        return [forced]
    r = requests.get(BASE + "models", params={"key": _key(), "pageSize": 200}, timeout=30)
    if r.status_code != 200:
        raise GeminiError(f"Could not list models (HTTP {r.status_code}): {r.text[:200]}")
    names = []
    for m in r.json().get("models", []):
        name = m.get("name", "").replace("models/", "")
        if "generateContent" not in m.get("supportedGenerationMethods", []):
            continue
        if not name.startswith("gemini-") or any(w in name for w in SKIP_WORDS):
            continue
        names.append(name)

    def rank(n: str):
        tier = 2 if "pro" in n else 1 if "flash" in n and "lite" not in n else 0
        stable = 0 if ("preview" in n or "exp" in n) else 1
        return (tier, _version(n), stable)

    return sorted(set(names), key=rank, reverse=True)


class Gemini:
    def __init__(self):
        self.models = candidate_models()
        if not self.models:
            raise GeminiError("No Gemini text models available for this key.")
        self.model = None  # set after first successful call
        self.log: list[str] = []

    def generate(self, prompt: str, system: str = "", search: bool = False,
                 json_mode: bool = False, temperature: float = 0.8) -> tuple[str, list[dict]]:
        """Returns (text, sources). sources = [{title, uri}] from Google Search grounding."""
        body: dict = {
            "contents": [{"role": "user", "parts": [{"text": prompt}]}],
            "generationConfig": {"temperature": temperature},
        }
        if system:
            body["systemInstruction"] = {"parts": [{"text": system}]}
        if search:
            body["tools"] = [{"google_search": {}}]
        if json_mode:
            body["generationConfig"]["responseMimeType"] = "application/json"

        order = ([self.model] + [m for m in self.models if m != self.model]) if self.model else self.models[:10]
        last = ""
        for model in order:
            for attempt in range(3):
                r = requests.post(BASE + f"models/{model}:generateContent",
                                  params={"key": _key()}, json=body, timeout=240)
                if r.status_code == 200:
                    break
                last = f"{model}: HTTP {r.status_code} {r.text[:300]}"
                if r.status_code in (500, 502, 503, 504) or (r.status_code == 429 and "PerMinute" in r.text):
                    print(f"   {model}: HTTP {r.status_code}, waiting and retrying", flush=True)
                    time.sleep(20 * (attempt + 1))
                    continue
                break  # 400/403/404/daily-quota -> try next model
            if r.status_code != 200:
                self.log.append(last)
                if search and r.status_code == 400 and "search" in r.text.lower():
                    raise GeminiError("SEARCH_UNSUPPORTED: " + last)
                continue
            data = r.json()
            cands = data.get("candidates") or []
            if not cands:
                self.log.append(f"{model}: empty response {json.dumps(data)[:200]}")
                continue
            parts = cands[0].get("content", {}).get("parts", [])
            text = "".join(p.get("text", "") for p in parts if not p.get("thought"))
            sources = []
            for ch in cands[0].get("groundingMetadata", {}).get("groundingChunks", []) or []:
                web = ch.get("web") or {}
                if web.get("uri"):
                    sources.append({"title": web.get("title", ""), "uri": web["uri"]})
            self.model = model
            return text, sources
        raise GeminiError("All Gemini models failed:\n  " + "\n  ".join(l[:160].replace("\n", " ") for l in self.log[-10:]))


def parse_json(text: str):
    """Pull the first JSON object/array out of a model reply."""
    t = text.strip()
    m = re.search(r"```(?:json)?\s*(.+?)```", t, re.S)
    if m:
        t = m.group(1).strip()
    try:
        return json.loads(t)
    except json.JSONDecodeError:
        s, e = t.find("{"), t.rfind("}")
        if s >= 0 and e > s:
            return json.loads(t[s:e + 1])
        raise
