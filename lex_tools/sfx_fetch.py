"""Freesound SFX fetcher for The Detective Lex.

Searches Freesound for each query, keeps CC0 sounds by default (no credit
needed, commercial OK), downloads the HQ mp3 preview and writes a credits
list. Set LICENSE=cc0+by to also allow CC-BY (credit line required).

Usage:  FREESOUND_API_KEY=... python -m lex_tools.sfx_fetch "stamp slam|paper whoosh"
Output: sfx/ folder (audio goes to the workflow artifact, not the repo).
"""
import json, os, re, sys, time, urllib.parse, urllib.request

API = "https://freesound.org/apiv2/search/text/"
OUT = os.environ.get("SFX_OUT", "sfx")
PER = int(os.environ.get("PER_QUERY", "3"))
MAXDUR = float(os.environ.get("MAX_SEC", "12"))
LIC = os.environ.get("LICENSE", "cc0")

DEFAULT = ("stamp slam|paper whoosh|typewriter ding|camera shutter|"
           "cash register|coins drop|heartbeat low|tension riser|"
           "deep boom impact|page flip|pen scribble|swoosh transition")


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "lex-tools/1.0"})
    with urllib.request.urlopen(req, timeout=40) as r:
        return r.read()


def ok_license(lic):
    lic = lic.lower()
    if "publicdomain/zero" in lic:
        return "CC0"
    if LIC == "cc0+by" and re.search(r"/licenses/by/", lic):
        return "CC-BY"
    return None


def search(key, q):
    filt = f"duration:[0.2 TO {MAXDUR}]"
    if LIC == "cc0":
        filt += ' license:"Creative Commons 0"'
    params = {
        "query": q, "filter": filt, "sort": "score", "page_size": 15,
        "fields": "id,name,username,license,duration,previews,avg_rating,num_downloads,url",
        "token": key,
    }
    return json.loads(get(API + "?" + urllib.parse.urlencode(params)))["results"]


def main():
    key = os.environ.get("FREESOUND_API_KEY", "").strip()
    if not key:
        sys.exit("FREESOUND_API_KEY missing")
    queries = [q.strip() for q in (sys.argv[1] if len(sys.argv) > 1 and sys.argv[1].strip() else DEFAULT).split("|") if q.strip()]
    os.makedirs(OUT, exist_ok=True)
    rows, credits, seen = [], [], set()
    for q in queries:
        try:
            res = search(key, q)
        except Exception as e:
            rows.append(f"| {q} | ERROR {e} | | | |")
            continue
        got = 0
        for s in res:
            tag = ok_license(s["license"])
            if not tag or s["id"] in seen:
                continue
            slug = re.sub(r"[^a-z0-9]+", "_", q.lower()).strip("_")
            fn = f"{slug}_{got+1}_{s['id']}.mp3"
            try:
                data = get(s["previews"]["preview-hq-mp3"])
            except Exception:
                continue
            open(os.path.join(OUT, fn), "wb").write(data)
            seen.add(s["id"])
            got += 1
            rows.append(f"| {q} | {fn} | {s['duration']:.1f}s | {tag} | {s.get('avg_rating',0):.1f} |")
            if tag != "CC0":
                credits.append(f'- "{s["name"]}" by {s["username"]} — {s["url"]} — CC BY')
            if got >= PER:
                break
            time.sleep(0.3)
        if got == 0:
            rows.append(f"| {q} | (no {LIC} result) | | | |")
    md = ["# SFX pack", f"License filter: **{LIC}**  ·  max {MAXDUR}s  ·  {PER}/query", "",
          "| Query | File | Length | License | Rating |", "|---|---|---|---|---|", *rows, ""]
    md += ["## Credits needed (put in description)", *(credits or ["None — all CC0."])]
    open(os.path.join(OUT, "README.md"), "w").write("\n".join(md))
    n = len([f for f in os.listdir(OUT) if f.endswith(".mp3")])
    print("\n".join(md))
    print(f"\nDownloaded {n} sounds")
    if n == 0:
        sys.exit(1)


if __name__ == "__main__":
    main()
