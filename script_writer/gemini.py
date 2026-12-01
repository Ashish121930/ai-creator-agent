"""Tiny Gemini API client (REST, free-tier friendly). Only needs `requests`."""
from __future__ import annotations

import json
import os
import re
import time

import requests

BASE = "https://generativelanguage.googleapis.com/v1beta/"
SKIP_WORDS = ("tts", "image", "embedding", "audio", "live", "vision", "aqa", "robotics", "computer-use",
              "nano", "customtools", "gemma", "transcribe")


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
    """Best free-tier text models first. GEMINI_MODEL (repo variable) overrides everything."""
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

    # Free keys: Flash models work; Pro/Omni usually have zero free quota, so they go last.
    def rank(n: str):
        if "flash" in n and "lite" not in n and "omni" not in n:
            tier = 3
        elif "lite" in n:
            tier = 2
        elif "pro" in n:
            tier = 1
        else:
            tier = 0
        stable = 0 if ("preview" in n or "exp" in n) else 1
        return (tier, _version(n), stable)

    return sorted(set(names), key=rank, reverse=True)


class Gemini:
    def __init__(self):
        self.models = candidate_models()
        if not self.models:
            raise GeminiError("No Gemini text models available for this key.")
        self.model = None   # remembered after the first successful call
        self.log: list[str] = []

    def generate(self, prompt: str, system: str = "", json_mode: bool = False,
                 temperature: float = 0.8) -> str:
        body: dict = {
            "contents": [{"role": "user", "parts": [{"text": prompt}]}],
            "generationConfig": {"temperature": temperature},
        }
        if system:
            body["systemInstruction"] = {"parts": [{"text": system}]}
        if json_mode:
            body["generationConfig"]["responseMimeType"] = "application/json"

        order = [self.model] if self.model else []
        order += [m for m in self.models if m != self.model]
        order = order[:8]
        for rnd in range(3):
            for model in order:
                try:
                    r = requests.post(BASE + f"models/{model}:generateContent",
                                      params={"key": _key()}, json=body, timeout=240)
                except requests.RequestException as e:
                    self.log.append(f"{model}: {e}")
                    continue
                if r.status_code != 200:       # 429 no quota / 503 busy / 404 retired -> next model
                    self.log.append(f"{model}: HTTP {r.status_code} {r.text[:160]}")
                    continue
                data = r.json()
                cands = data.get("candidates") or []
                parts = (cands[0].get("content", {}).get("parts", []) if cands else [])
                text = "".join(p.get("text", "") for p in parts if not p.get("thought"))
                if not text.strip():
                    self.log.append(f"{model}: empty reply {json.dumps(data)[:160]}")
                    continue
                if self.model != model:
                    print(f"   using model {model}", flush=True)
                self.model = model
                return text
            print(f"   all models busy or out of quota (round {rnd + 1}/3), waiting 45s", flush=True)
            time.sleep(45)
        raise GeminiError("All Gemini models failed:\n  " +
                          "\n  ".join(x.replace("\n", " ")[:170] for x in self.log[-8:]))


def parse_json(text: str):
    """Pull the first JSON object out of a model reply."""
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
