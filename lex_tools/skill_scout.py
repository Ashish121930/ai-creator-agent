"""Skill Scout: search skillsdirectory.com (official API, free key = 100 req/day) for skills
useful to The Detective Lex (video, animation, voice, thumbnails, YouTube research...).
Only METADATA is fetched - no skill is downloaded or installed here. Licences are checked
on GitHub. Output: skill_scout/report.md, skills.csv, raw/*.json
"""
import argparse, csv, json, os, re, time, requests

API = "https://www.skillsdirectory.com/api/v1"
QUERIES = ["video", "remotion", "animation", "motion graphics", "thumbnail", "youtube",
           "voiceover", "text to speech", "audio", "music", "subtitles", "captions", "ffmpeg",
           "image generation", "svg", "lottie", "storyboard", "script writing", "copywriting",
           "seo", "design", "character", "lip sync", "video editing", "data visualization",
           "chart", "research", "finance", "presentation", "social media"]


def get(path, key, **params):
    r = requests.get(f"{API}{path}", params=params, timeout=60,
                     headers={"Authorization": f"Bearer {key}"})
    rem = r.headers.get("X-RateLimit-Remaining")
    return r.status_code, (r.json() if r.headers.get("content-type", "").startswith("application/json") else {"text": r.text[:500]}), rem


def pick(d, *names, default=""):
    for n in names:
        cur = d
        for part in n.split("."):
            cur = cur.get(part) if isinstance(cur, dict) else None
        if cur not in (None, ""):
            return cur
    return default


def gh_repo(item):
    blob = json.dumps(item)
    m = re.search(r"github\.com/([A-Za-z0-9_.-]+)/([A-Za-z0-9_.-]+)", blob)
    if m:
        return f"{m.group(1)}/{m.group(2).removesuffix('.git')}"
    return ""


def gh_license(repo, cache):
    if not repo or repo in cache:
        return cache.get(repo, "")
    tok = os.environ.get("GITHUB_TOKEN", "")
    r = requests.get(f"https://api.github.com/repos/{repo}", timeout=30,
                     headers={"Authorization": f"Bearer {tok}"} if tok else {})
    lic = (r.json().get("license") or {}).get("spdx_id", "NONE") if r.ok else f"HTTP{r.status_code}"
    cache[repo] = lic or "NONE"
    return cache[repo]


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="skill_scout"); ap.add_argument("--max", type=int, default=40)
    ap.add_argument("--queries", default=""); ap.add_argument("--details", type=int, default=50)
    a = ap.parse_args(); key = os.environ["SKILLSDIR_API_KEY"]
    os.makedirs(f"{a.out}/raw", exist_ok=True)
    qs = [q.strip() for q in a.queries.split(",") if q.strip()] or QUERIES
    log = []
    st, cats, rem = get("/categories", key); json.dump(cats, open(f"{a.out}/raw/categories.json", "w"), indent=1)
    log.append(f"categories: HTTP {st}, remaining {rem}")
    seen = {}
    for q in qs[: a.max]:
        st, js, rem = get("/skills", key, q=q, limit=100, sort="stars", securityGrade="A")
        json.dump(js, open(f"{a.out}/raw/{re.sub('[^a-z0-9]+', '_', q)}.json", "w"), indent=1)
        items = js.get("data", []) if isinstance(js, dict) else []
        if isinstance(items, dict):
            items = items.get("skills", []) or items.get("items", [])
        log.append(f"{q}: HTTP {st}, {len(items)} items, total={pick(js, 'pagination.totalCount')}, remaining {rem}")
        print(log[-1], flush=True)
        if st == 429 or (rem is not None and rem.isdigit() and int(rem) <= 2):
            log.append("stopped: daily limit"); break
        for it in items:
            sid = f'{pick(it, "authorName")}/{pick(it, "name")}'.lower()
            if sid in seen:
                seen[sid]["queries"].add(q); continue
            seen[sid] = {"item": it, "queries": {q}}
        time.sleep(0.5)
    def num(x):
        try: return float(x)
        except Exception: return 0.0
    order = sorted(seen, key=lambda k: (len(seen[k]["queries"]), num(seen[k]["item"].get("githubStars"))), reverse=True)
    for k in order[: a.details]:
        slug = seen[k]["item"].get("slug")
        st, dj, rem = get(f"/skills/{slug}", key)
        if st != 200:
            log.append(f"detail {slug}: HTTP {st}"); 
            if st == 429: break
            continue
        d = dj.get("data", dj) if isinstance(dj, dict) else {}
        if isinstance(d, dict):
            content = d.pop("content", "") or ""
            d["contentChars"] = len(content)
            seen[k]["item"].update(d)
            seen[k]["detail"] = True
        if rem is not None and str(rem).isdigit() and int(rem) <= 1:
            log.append("details stopped: daily limit"); break
        time.sleep(0.3)
    if order and seen[order[0]].get("detail"):
        json.dump(seen[order[0]]["item"], open(f"{a.out}/raw/detail_sample.json", "w"), indent=1)
    lic_cache, rows = {}, []
    for sid, v in seen.items():
        it = v["item"]; repo = gh_repo(it)
        rows.append({
            "slug": sid, "name": pick(it, "name", "title"),
            "description": str(pick(it, "description", "summary"))[:220].replace("\n", " "),
            "author": pick(it, "authorName"), "category": pick(it, "category"),
            "detail": "y" if v.get("detail") else "",
            "grade": pick(it, "securityGrade", "security.grade", "grade"),
            "score": pick(it, "securityScore", "security.score", "score"),
            "stars": pick(it, "githubStars", "stars", "github.stars", "author.stars", default=0),
            "verified": pick(it, "verified", default=""),
            "repo": repo, "license": gh_license(repo, lic_cache),
            "queries": "|".join(sorted(v["queries"])),
            "url": f"https://skillsdirectory.com/skills/{sid}",
        })
    rows.sort(key=lambda r: (len(r["queries"].split("|")), num(r["stars"])), reverse=True)
    if rows:
        with open(f"{a.out}/skills.csv", "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    ok_lic = {"MIT", "Apache-2.0", "BSD-2-Clause", "BSD-3-Clause", "ISC", "CC0-1.0", "Unlicense", "MPL-2.0"}
    with open(f"{a.out}/report.md", "w") as f:
        f.write(f"# Skill Scout\n\nUnique grade-A skills found: {len(rows)}\n\n## API log\n")
        f.write("\n".join(f"- {l}" for l in log) + "\n\n## Field sample (first item)\n```json\n")
        f.write(json.dumps(next(iter(seen.values()))["item"], indent=1)[:3000] if seen else "{}")
        f.write("\n```\n\n## Top 150 (permissive licence marked OK)\n\n| # | name | author | grade | author stars | licence | queries | repo |\n|---|---|---|---|---|---|---|---|\n")
        for i, r in enumerate(rows[:150], 1):
            okm = "OK " if r["license"] in ok_lic else ""
            f.write(f"| {i} | {r['name']} | {r['author']} | {r['grade']} | {r['stars']} | {okm}{r['license']} | {r['queries']} | {r['repo']} |\n")
    print(f"done: {len(rows)} unique skills")
