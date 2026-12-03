"""Free stock images/videos with no API key: Openverse + Wikimedia Commons.

Keeps only licenses that allow commercial use: CC0, Public Domain (PDM),
CC BY (credit needed), CC BY-SA (credit + share-alike). Default = cc0/pdm only.
Optional PIXABAY_API_KEY adds Pixabay images + videos (Pixabay license, no credit).

Usage: python -m lex_tools.stock_fetch "old social security card|calendar december"
Output: stock/ folder + stock/README.md with credits.
"""
import json, os, re, sys, time, urllib.parse, urllib.request

OUT = os.environ.get("STOCK_OUT", "stock")
PER = int(os.environ.get("PER_QUERY", "4"))
LIC = os.environ.get("LICENSE", "cc0")  # cc0 | cc0+by
UA = {"User-Agent": "LexTools/1.0 (github.com/Ashish121930/ai-creator-agent)"}


def get(url, raw=False):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=60) as r:
        d = r.read()
    return d if raw else json.loads(d)


def slug(s):
    return re.sub(r"[^a-z0-9]+", "_", s.lower()).strip("_")[:40]


def openverse(q):
    lt = "cc0,pdm" if LIC == "cc0" else "cc0,pdm,by,by-sa"
    p = {"q": q, "license": lt, "page_size": 8, "mature": "false"}
    res = get("https://api.openverse.org/v1/images/?" + urllib.parse.urlencode(p))["results"]
    for r in res:
        yield {"src": "Openverse", "kind": "image", "url": r["url"], "thumb": r.get("thumbnail"), "title": r.get("title") or "",
               "creator": r.get("creator") or "unknown", "lic": f'{r["license"].upper()} {r.get("license_version") or ""}'.strip(),
               "page": r.get("foreign_landing_url") or "", "w": r.get("width") or 0}


def commons(q, video=False):
    ft = "filetype:video" if video else "filetype:bitmap"
    p = {"action": "query", "format": "json", "generator": "search", "gsrnamespace": 6,
         "gsrsearch": f"{q} {ft}", "gsrlimit": 6, "prop": "imageinfo",
         "iiprop": "url|extmetadata|size", "iiurlwidth": 1920}
    pages = get("https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode(p)).get("query", {}).get("pages", {})
    for pg in pages.values():
        ii = (pg.get("imageinfo") or [{}])[0]
        md = ii.get("extmetadata", {})
        lic = md.get("LicenseShortName", {}).get("value", "")
        artist = re.sub("<[^>]+>", "", md.get("Artist", {}).get("value", "unknown"))[:60]
        if video and ii.get("size", 0) > 80_000_000:
            continue
        yield {"src": "Wikimedia", "kind": "video" if video else "image", "thumb": ii.get("thumburl"),
               "url": ii.get("url") if video else (ii.get("thumburl") or ii.get("url")),
               "title": pg.get("title", ""), "creator": artist.strip(), "lic": lic,
               "page": ii.get("descriptionurl", ""), "w": ii.get("width", 0)}


def pixabay(q, key, video=False):
    base = "https://pixabay.com/api/videos/" if video else "https://pixabay.com/api/"
    p = {"key": key, "q": q[:100], "safesearch": "true", "per_page": 10}
    if not video:
        p["image_type"] = "photo"
    for h in get(base + "?" + urllib.parse.urlencode(p)).get("hits", []):
        url = (h["videos"]["large"]["url"] or h["videos"]["medium"]["url"]) if video else h.get("largeImageURL")
        thumb = (h["videos"]["medium"].get("thumbnail") if video else h.get("webformatURL"))
        yield {"src": "Pixabay", "kind": "video" if video else "image", "url": url, "thumb": thumb, "title": h.get("tags", ""),
               "creator": h.get("user", ""), "lic": "Pixabay License", "page": h.get("pageURL", ""), "w": h.get("imageWidth", 0)}


def relevant(data, q, kind):
    """Gemini checks the picture really shows the query. Videos: first frame. True if no key."""
    if os.environ.get("NO_AI_CHECK"):
        return True, ""
    try:
        from lex_tools import ai
    except Exception:
        return True, ""
    if not ai.available():
        return True, ""
    img = data
    if kind == "video":
        import subprocess, tempfile
        with tempfile.NamedTemporaryFile(suffix=".bin") as f:
            f.write(data); f.flush()
            r = subprocess.run(["ffmpeg", "-v", "error", "-ss", "1", "-i", f.name, "-frames:v", "1", "-vf", "scale=768:-2",
                                "-f", "image2", "-c:v", "mjpeg", "-"], capture_output=True)
            img = r.stdout
        if not img:
            return False, "no frame"
    else:
        try:
            from PIL import Image
            import io
            im = Image.open(io.BytesIO(data)).convert("RGB"); im.thumbnail((768, 768))
            b = io.BytesIO(); im.save(b, "JPEG", quality=85); img = b.getvalue()
        except Exception:
            return False, "bad image"
    ans = ai.ask_image(img, f'Does this image clearly and mainly show: "{q}"? Also: any visible brand logo, watermark, or recognizable real person\'s face? '
                            'Reply exactly: MATCH <0-10> | PROBLEM <none|logo|watermark|face|text-heavy>') or ""
    ai.pace(4)
    m = re.search(r"MATCH\s*(\d+)", ans)
    if not m:
        return True, "unchecked"
    score = int(m.group(1))
    prob = (re.search(r"PROBLEM\s*(\w[\w-]*)", ans) or [None, "none"])[1].lower()
    return score >= 6 and prob in ("none", "text-heavy"), f"AI {score}/10 {prob}"


def allowed(lic):
    l = lic.lower().replace("-", " ")
    if "pixabay" in l or "cc0" in l or "public domain" in l or l.startswith("pdm") or l.startswith("pd"):
        return "free"
    if LIC != "cc0" and re.search(r"\bcc by( sa)?\b", l) and "nc" not in l and "nd" not in l:
        return "credit"
    return None


T0 = time.time()
BUDGET = float(os.environ.get("TIME_BUDGET", "600"))  # seconds


def main():
    qs = [q.strip() for q in (sys.argv[1] if len(sys.argv) > 1 else "").split("|") if q.strip()]
    if not qs:
        sys.exit("give queries separated by |")
    pk = os.environ.get("PIXABAY_API_KEY", "").strip()
    os.makedirs(OUT, exist_ok=True)
    rows, credits, n = [], [], 0
    for q in qs:
        cands = []
        for fn in ([lambda: pixabay(q, pk, True), lambda: pixabay(q, pk)] if pk else []) + [
                lambda: commons(q, True), lambda: openverse(q), lambda: commons(q)]:
            try:
                cands += list(fn())
            except Exception as e:
                rows.append(f"| {q} | source error: {str(e)[:60]} | | | |")
        got, seen = 0, set()
        for c in sorted(cands, key=lambda c: c["kind"] != "video"):
            tag = allowed(c["lic"])
            if not tag or not c["url"] or c["url"] in seen or (c["w"] and c["w"] < 1000):
                continue
            ext = os.path.splitext(urllib.parse.urlparse(c["url"]).path)[1].lower() or ".jpg"
            if ext not in (".jpg", ".jpeg", ".png", ".webp", ".mp4", ".webm", ".ogv"):
                continue
            fn = f"{slug(q)}_{got+1}_{c['src'].lower()}{ext}"
            if time.time() - T0 > BUDGET:
                rows.append(f"| {q} | stopped: time budget | | | |"); break
            print(f"  [{q}] checking {c['src']} {c['kind']} …", flush=True)
            try:
                small = get(c["thumb"], raw=True) if c.get("thumb") else None
            except Exception:
                small = None
            if small:
                good, why = relevant(small, q, "image")
            else:
                good, why = True, ""
            if good:
                try:
                    data = get(c["url"], raw=True)
                    if len(data) > 150_000_000:
                        continue
                except Exception:
                    continue
                if not small:
                    good, why = relevant(data, q, c["kind"])
            if not good:
                rows.append(f"| {q} | skipped ({why}) | {c['kind']} | | [{c['src']}]({c['page']}) |")
                continue
            open(os.path.join(OUT, fn), "wb").write(data)
            seen.add(c["url"]); got += 1; n += 1
            rows.append(f"| {q} | {fn} | {c['kind']} | {c['lic']} · {why} | [{c['src']}]({c['page']}) |")
            if tag == "credit":
                credits.append(f'- "{c["title"][:60]}" by {c["creator"]} — {c["lic"]} — {c["page"]}')
            time.sleep(0.5)
            if got >= PER:
                break
        if got == 0:
            rows.append(f"| {q} | nothing usable found | | | |")
    md = ["# Stock pack", f"License filter: **{LIC}**" + (" + Pixabay" if pk else ""), "",
          "| Query | File | Type | License | Source |", "|---|---|---|---|---|", *rows, "",
          "## Credits needed (put in description)", *(credits or ["None needed."]),
          "", "Check every file by eye before use: no logos, no faces of real people without reason."]
    open(os.path.join(OUT, "README.md"), "w").write("\n".join(md))
    print("\n".join(md)); print(f"\n{n} files")
    sys.exit(0 if n else 1)


if __name__ == "__main__":
    main()
