"""Fetch public-domain archive photos from Wikimedia Commons + Library of Congress.
Usage: python -m lex_tools.archive_fetch --cats "A|B" --q "x|y" --loc "x|y" --out archive --per 8"""
import argparse, json, os, re, time, requests
UA = {"User-Agent": "ai-creator-agent archive_fetch/1.0 (github.com/Ashish121930/ai-creator-agent)"}
API = "https://commons.wikimedia.org/w/api.php"
OK = re.compile(r"(public domain|^pd|cc0|no restrictions|no known)", re.I)

def commons_titles_cat(cat, n):
    r = requests.get(API, params=dict(action="query", list="categorymembers", cmtitle="Category:" + cat, cmtype="file", cmlimit=n, format="json"), headers=UA, timeout=30).json()
    return [m["title"] for m in r.get("query", {}).get("categorymembers", [])]

def commons_titles_q(q, n):
    r = requests.get(API, params=dict(action="query", list="search", srsearch=q + " filetype:bitmap", srnamespace=6, srlimit=n, format="json"), headers=UA, timeout=30).json()
    return [m["title"] for m in r.get("query", {}).get("search", [])]

def commons_info(titles):
    out = []
    for i in range(0, len(titles), 20):
        r = requests.get(API, params=dict(action="query", titles="|".join(titles[i:i+20]), prop="imageinfo", iiprop="url|extmetadata|size", iiurlwidth=2400, format="json"), headers=UA, timeout=30).json()
        for p in r.get("query", {}).get("pages", {}).values():
            ii = (p.get("imageinfo") or [{}])[0]; md = ii.get("extmetadata", {})
            lic = md.get("LicenseShortName", {}).get("value", "")
            out.append(dict(src="commons", title=p.get("title"), url=ii.get("thumburl") or ii.get("url"), page=ii.get("descriptionurl"), license=lic,
                            artist=re.sub("<[^>]+>", "", md.get("Artist", {}).get("value", ""))[:120],
                            date=re.sub("<[^>]+>", "", md.get("DateTimeOriginal", {}).get("value", ""))[:40],
                            desc=re.sub("<[^>]+>", "", md.get("ImageDescription", {}).get("value", ""))[:300], w=ii.get("width"), h=ii.get("height")))
        time.sleep(1)
    return out

def loc(q, n):
    try:
        r = requests.get("https://www.loc.gov/photos/", params={"q": q, "fo": "json", "c": n}, headers=UA, timeout=40).json()
    except Exception as e:
        print("loc fail", q, e); return []
    out = []
    for it in r.get("results", []):
        imgs = it.get("image_url") or []
        if not imgs: continue
        url = imgs[-1].split("#")[0]
        rights = " ".join(it.get("rights", []) if isinstance(it.get("rights"), list) else [str(it.get("rights", ""))])
        out.append(dict(src="loc", title=it.get("title", "")[:200], url=url, page=it.get("id"), license=rights[:200] or "LOC", artist=", ".join(it.get("contributor", [])[:2]) if isinstance(it.get("contributor"), list) else "",
                        date=str(it.get("date", "")), desc=" ".join(it.get("description", []))[:300] if isinstance(it.get("description"), list) else ""))
    return out

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--cats", default=""); ap.add_argument("--q", default=""); ap.add_argument("--loc", default="")
    ap.add_argument("--out", default="archive"); ap.add_argument("--per", type=int, default=8); a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True); items = []
    titles = []
    try:
        for c in [x for x in a.cats.split("|") if x.strip()]: titles += commons_titles_cat(c.strip(), 60); time.sleep(2)
        for q in [x for x in a.q.split("|") if x.strip()]: titles += commons_titles_q(q.strip(), a.per); time.sleep(2)
    except Exception as e: print("commons search fail", e)
    titles = list(dict.fromkeys(titles))
    try: info = commons_info(titles)
    except Exception as e: print("commons fail", e); info = []
    for it in info:
        if OK.search(it["license"] or ""): items.append(it)
        else: print("skip license:", it["license"], it["title"])
    for q in [x for x in a.loc.split("|") if x.strip()]:
        for it in loc(q.strip(), a.per): it["query"] = q; items.append(it)
        time.sleep(1)
    keep = []
    for i, it in enumerate(items):
        if not it.get("url"): continue
        ext = ".jpg" if not it["url"].lower().endswith(".png") else ".png"
        fn = f"{i:03d}_{it['src']}{ext}"
        try:
            b = requests.get(it["url"], headers=UA, timeout=60).content
            if len(b) < 5000: continue
            open(os.path.join(a.out, fn), "wb").write(b); it["file"] = fn; keep.append(it)
        except Exception as e: print("dl fail", e)
        time.sleep(0.5)
    json.dump(keep, open(os.path.join(a.out, "index.json"), "w"), indent=1)
    print("saved", len(keep))
