"""Shared AI helper for all Lex tools (free Gemini key, optional Google Search grounding).

Every tool works WITHOUT a key too (it just skips the AI part), so nothing breaks if the
free quota runs out for the day.
"""
from __future__ import annotations

import json
import os
import time

import requests

from script_writer.gemini import BASE, Gemini, GeminiError, parse_json, _key

_G = None


def available() -> bool:
    return bool(os.getenv("GEMINI_API_KEY", "").strip())


def _client():
    global _G
    if _G is None:
        _G = Gemini()
    return _G


def ask(prompt: str, system: str = "", json_mode: bool = False, temperature: float = 0.6):
    """Plain text (or parsed JSON when json_mode). Returns None if AI is unavailable."""
    if not available():
        return None
    try:
        txt = _client().generate(prompt, system=system, json_mode=json_mode, temperature=temperature)
    except GeminiError as e:
        print(f"   AI unavailable: {str(e)[:200]}", flush=True)
        return None
    if json_mode:
        try:
            return parse_json(txt)
        except Exception:
            print("   AI returned non-JSON, ignoring", flush=True)
            return None
    return txt


def ask_with_search(prompt: str, system: str = "", temperature: float = 0.2):
    """Gemini + Google Search grounding. Returns (text, [{'title','url'}]) or (None, [])."""
    if not available():
        return None, []
    try:
        models = _client().models
    except GeminiError as e:
        print(f"   AI unavailable: {e}", flush=True)
        return None, []
    body = {"contents": [{"role": "user", "parts": [{"text": prompt}]}],
            "tools": [{"google_search": {}}],
            "generationConfig": {"temperature": temperature}}
    if system:
        body["systemInstruction"] = {"parts": [{"text": system}]}
    for rnd in range(2):
        for m in models[:6]:
            try:
                r = requests.post(BASE + f"models/{m}:generateContent", params={"key": _key()}, json=body, timeout=180)
            except requests.RequestException:
                continue
            if r.status_code != 200:
                continue
            d = r.json()
            c = (d.get("candidates") or [{}])[0]
            text = "".join(p.get("text", "") for p in c.get("content", {}).get("parts", []) if not p.get("thought"))
            srcs = []
            for ch in (c.get("groundingMetadata") or {}).get("groundingChunks", []) or []:
                w = ch.get("web") or {}
                if w.get("uri"):
                    srcs.append({"title": w.get("title", ""), "url": w["uri"]})
            if text.strip():
                return text, srcs
        time.sleep(30)
    return None, []


def ask_youtube(url: str, prompt: str, temperature: float = 0.3):
    """Gemini watches a PUBLIC YouTube video by URL (official API feature) and answers. None if unavailable."""
    if not available():
        return None
    try:
        models = _client().models
    except GeminiError:
        return None
    body = {"contents": [{"role": "user", "parts": [{"file_data": {"file_uri": url}}, {"text": prompt}]}],
            "generationConfig": {"temperature": temperature}}
    for m in models[:5]:
        try:
            r = requests.post(BASE + f"models/{m}:generateContent", params={"key": _key()}, json=body, timeout=300)
        except requests.RequestException:
            continue
        if r.status_code != 200:
            print(f"   yt {m}: {r.status_code} {r.text[:120]}", flush=True)
            continue
        c = (r.json().get("candidates") or [{}])[0]
        text = "".join(p.get("text", "") for p in c.get("content", {}).get("parts", []) if not p.get("thought"))
        if text.strip():
            return text
    return None


def ask_image(jpeg_bytes: bytes, prompt: str, temperature: float = 0.1):
    """Gemini looks at an image (JPEG/PNG bytes) and answers. None if unavailable."""
    import base64
    if not available():
        return None
    try:
        models = _client().models
    except GeminiError:
        return None
    mime = "image/png" if jpeg_bytes[:4] == b"\x89PNG" else "image/jpeg"
    body = {"contents": [{"role": "user", "parts": [
        {"inline_data": {"mime_type": mime, "data": base64.b64encode(jpeg_bytes).decode()}}, {"text": prompt}]}],
        "generationConfig": {"temperature": temperature}}
    models = sorted(models, key=lambda m: 0 if 'lite' in m else 1)
    for m in models[:2] * 2:  # second pass = retry after a pause (503 overload is common)
        try:
            r = requests.post(BASE + f"models/{m}:generateContent", params={"key": _key()}, json=body, timeout=45)
        except requests.RequestException:
            continue
        if r.status_code in (429, 503):
            time.sleep(6)
        if r.status_code != 200:
            print(f"   img {m}: {r.status_code} {r.text[:160]}", flush=True)
            continue
        c = (r.json().get("candidates") or [{}])[0]
        text = "".join(p.get("text", "") for p in c.get("content", {}).get("parts", []) if not p.get("thought"))
        if text.strip():
            return text
        print(f"   img {m}: empty answer {str(c)[:160]}", flush=True)
    return None


def pace(sec: float = 4.5):
    """Free tier is ~10-15 requests/minute: sleep between calls."""
    time.sleep(sec)


__all__ = ["ask", "ask_image", "ask_with_search", "available", "pace", "parse_json", "json"]
