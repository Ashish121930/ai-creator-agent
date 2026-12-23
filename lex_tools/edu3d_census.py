"""What 3D / curious-education viewers watch right now: recent hits vs. channel size, long videos and Shorts.
  python -m lex_tools.edu3d_census --out edu3d --days 60
"""
import argparse, csv, datetime as dt, os, json, requests
from .channel_analyzer import yt, dur
LONG = ["3d animation documentary", "3d animation explained history", "how it works 3d animation", "3d reconstruction what really happened", "how did people live before",
        "how did ancient people", "what was it like to live in", "hidden history documentary animated", "you won't believe this existed", "forgotten place underground city",
        "how was it built 3d", "inside a medieval castle 3d", "inside titanic 3d", "disaster explained 3d animation", "trapped rescue explained animation", "cave rescue animation",
        "submarine escape story 3d", "why did they build this", "secret tunnel under city", "what happens inside", "deep sea explained 3d", "how did they survive winter without heating",
        "before refrigerators ice trade", "victorian london how people lived", "job that no longer exists", "strange invention history", "engineering mystery solved",
        "ancient engineering explained", "what they don't tell you about", "scientists discovered 2026 explained"]
SHORT = ["3d animation facts", "how it works 3d", "did you know 3d animation history", "weird jobs in history", "why did people in the past", "what happens inside 3d", "zack d films", "hidden secret of place 3d"]
SUG = ["how did people", "how did people before", "why did people", "how did they build", "what is under", "what happened to", "3d animation of", "how did victorians", "why did ships", "what is inside", "how did sailors", "how did ancient", "life before", "what happens to your body when", "why was the", "who invented", "how do they", "is there really"]
def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--out", default="edu3d"); ap.add_argument("--days", type=int, default=60); a = ap.parse_args(); os.makedirs(a.out, exist_ok=True)
    now = dt.datetime.now(dt.timezone.utc); after = (now - dt.timedelta(days=a.days)).strftime("%Y-%m-%dT%H:%M:%SZ"); q_of = {}
    for qs, ds in ((LONG, "medium"), (SHORT, "short"), (LONG[:8], "long")):
        for q in qs:
            try: r = yt("search", part="id", q=q, type="video", publishedAfter=after, order="viewCount", maxResults=50, relevanceLanguage="en", regionCode="US", videoDuration=ds)
            except Exception as e: print("ERR", q, str(e)[:120]); continue
            for it in r.get("items", []): q_of.setdefault(it["id"]["videoId"], q)
    ids = list(q_of); V = []; C = {}
    for i in range(0, len(ids), 50):
        for it in yt("videos", part="snippet,statistics,contentDetails", id=",".join(ids[i:i+50])).get("items", []):
            s = it["snippet"]; st = it["statistics"]; lang = (s.get("defaultAudioLanguage") or s.get("defaultLanguage") or "en")[:2]
            if lang != "en": continue
            V.append(dict(id=it["id"], title=s["title"], ch=s["channelId"], chname=s["channelTitle"], pub=s["publishedAt"][:10], views=int(st.get("viewCount", 0)), likes=int(st.get("likeCount", 0) or 0), comments=int(st.get("commentCount", 0) or 0), dur=dur(it["contentDetails"]["duration"]), q=q_of[it["id"]]))
    cs = sorted({v["ch"] for v in V})
    for i in range(0, len(cs), 50):
        for it in yt("channels", part="snippet,statistics", id=",".join(cs[i:i+50])).get("items", []):
            C[it["id"]] = dict(subs=int(it["statistics"].get("subscriberCount", 0) or 0), nvid=int(it["statistics"].get("videoCount", 0) or 0), created=it["snippet"]["publishedAt"][:10], avg=int(it["statistics"].get("viewCount", 0) or 0)//max(1, int(it["statistics"].get("videoCount", 0) or 1)))
    for v in V: v.update(C.get(v["ch"], dict(subs=0, nvid=0, created="", avg=0))); v["x"] = round(v["views"]/max(v["avg"], 1), 1); v["vps"] = round(v["views"]/max(v["subs"], 1), 1)
    V.sort(key=lambda r: -r["views"])
    w = csv.DictWriter(open(f"{a.out}/videos.csv", "w", newline=""), fieldnames=list(V[0])); w.writeheader(); w.writerows(V)
    sug = {}
    for q in SUG:
        for ds, k in (("yt", "yt:"), ("", "g:")):
            try: sug[k+q] = requests.get("https://suggestqueries.google.com/complete/search", params=dict(client="firefox", hl="en", gl="US", q=q, **({"ds": "yt"} if ds else {})), timeout=15).json()[1]
            except Exception: pass
    json.dump(sug, open(f"{a.out}/suggest.json", "w"), indent=1); print(len(ids), "found;", len(V), "english")
if __name__ == "__main__": main()
