"""Same test for every candidate topic: who watched long English videos on it, and did small channels win?
  python -m lex_tools.topic_duel --out duel      (about 60 searches = 6,000 quota units)"""
import argparse, csv, datetime as dt, os, json, re, statistics as st, requests
from .channel_analyzer import yt, dur
T = {
 "castle winter": (["how did people sleep in castles in winter","how medieval castles stayed warm","surviving winter in a medieval castle"], r"(castle|medieval|middle ages|peasant)", r"(winter|cold|freez|warm|heat|sleep|slept|bed|night|snow)"),
 "before fridges": (["how did people keep food cold before refrigerators","ice harvesting history ice trade","how ice was stored before refrigerators"], r"(ice|refrigerat|fridge|food)", r"(before|trade|harvest|history|ancient|preserv|store|without|cold)"),
 "before AC": (["how did people stay cool before air conditioning","how ancient buildings stayed cool without ac","life before air conditioning"], r"(cool|heat|air condition|\bac\b|summer|desert)", r"(before|without|ancient|how|history)"),
 "castle siege": (["how castles defended against sieges","what a medieval siege was really like","how to attack a castle explained"], r"(castle|siege|medieval)", r"(siege|defen|attack|trap|design|fortress)"),
 "castle toilets hygiene": (["how did castle toilets work","medieval hygiene how people used the bathroom","gong farmer medieval sewage"], r"(toilet|bathroom|hygiene|sewage|sewer|poop|bath|gong)", r"."),
 "pyramid inside": (["what is inside the great pyramid 3d","how the pyramids were built 3d","inside great pyramid explained"], r"(pyramid|giza)", r"."),
 "submarine life": (["life inside a submarine ww2 u-boat","inside a nuclear submarine how it works 3d","how did submarine crews live"], r"(submarine|u-boat|uboat)", r"."),
 "titanic inside": (["inside the titanic 3d","titanic boiler room workers","titanic sinking 3d explained"], r"(titanic)", r"."),
 "old sailing ship life": (["life on a 18th century warship","how sailors slept on ships","what life was like on a pirate ship"], r"(ship|sailor|pirate|navy|voyage)", r"(life|sleep|slept|ate|surviv|crew|inside|living|like)"),
 "underground city": (["derinkuyu underground city explained","underground city 3d how people lived","city built under the ground"], r"(underground|derinkuyu|beneath|under)", r"(city|cities|town|people)"),
 "roman engineering": (["how roman baths were heated","how roman aqueducts worked 3d","roman engineering explained"], r"(roman|rome|aqueduct)", r"(engineer|bath|aqueduct|concrete|built|road|heated|work|heating)"),
 "arctic cold survival": (["how inuit survive winter igloo","how do people live in the coldest place on earth","how vikings survived winter"], r"(inuit|igloo|viking|arctic|coldest|siberia|yakut|eskimo)", r"(winter|cold|surviv|live|warm|igloo|freez)"),
 "impossible lighthouse/bridges": (["how lighthouses were built in the ocean","how bridges were built underwater in the past","how old bridge foundations were built 3d"], r"(lighthouse|bridge|caisson)", r"(built|build|construct|how|ocean|sea|underwater)"),
 "medieval night": (["what medieval people did at night","medieval two sleeps history","a night in a medieval town"], r"(medieval|middle ages|sleep|slept)", r"(night|sleep|slept|dark)"),
}
def grab(q, after, order, n=50):
    try: return [i["id"]["videoId"] for i in yt("search", part="id", q=q, type="video", publishedAfter=after, order=order, maxResults=n, relevanceLanguage="en", regionCode="US", videoDuration="medium").get("items", [])] 
    except Exception as e: print("ERR", q, str(e)[:120]); return []
def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--out", default="duel"); a = ap.parse_args(); os.makedirs(a.out, exist_ok=True); now = dt.datetime.now(dt.timezone.utc); d = lambda n: (now-dt.timedelta(days=n)).strftime("%Y-%m-%dT%H:%M:%SZ"); of = {}
    for t, (qs, *_) in T.items():
        for q in qs:
            for v in grab(q, d(365), "relevance"): of.setdefault(v, set()).add(t)
        for v in grab(qs[0], d(90), "viewCount"): of.setdefault(v, set()).add(t)
    ids = list(of); R = []; C = {}
    for i in range(0, len(ids), 50):
        for it in yt("videos", part="snippet,statistics,contentDetails", id=",".join(ids[i:i+50])).get("items", []):
            s = it["snippet"]; lang = (s.get("defaultAudioLanguage") or s.get("defaultLanguage") or "en")[:2]; D = dur(it["contentDetails"].get("duration") or "PT0S")
            if lang != "en" or D < 200: continue
            for t in of[it["id"]]:
                _, r1, r2 = T[t]
                if re.search(r1, s["title"].lower()) and re.search(r2, s["title"].lower()): R.append(dict(topic=t, id=it["id"], title=s["title"], ch=s["channelId"], chname=s["channelTitle"], pub=s["publishedAt"][:10], views=int(it["statistics"].get("viewCount", 0)), dur=D))
    cs = sorted({r["ch"] for r in R})
    for i in range(0, len(cs), 50):
        for it in yt("channels", part="statistics,snippet", id=",".join(cs[i:i+50])).get("items", []): C[it["id"]] = (int(it["statistics"].get("subscriberCount", 0) or 0), it["snippet"]["publishedAt"][:10])
    for r in R: r["subs"], r["born"] = C.get(r["ch"], (0, "")); r["age"] = max(1, (now.date()-dt.date.fromisoformat(r["pub"])).days); r["vpd"] = round(r["views"]/r["age"])
    w = csv.DictWriter(open(f"{a.out}/videos.csv", "w", newline=""), fieldnames=list(R[0])); w.writeheader(); w.writerows(sorted(R, key=lambda r: (r["topic"], -r["views"])))
    sug = {}
    for t, (qs, *_) in T.items():
        for q in qs + [" ".join(qs[0].split()[:4])]:
            try: sug[q] = requests.get("https://suggestqueries.google.com/complete/search", params=dict(client="firefox", hl="en", gl="US", ds="yt", q=q), timeout=15).json()[1]
            except Exception: pass
    json.dump(sug, open(f"{a.out}/suggest.json", "w"), indent=1); L = ["topic | n | median | top10 avg | small ch (<50k subs) n | small median | small 100k+ | 90-day n | 90-day 100k+"]
    for t in T:
        X = [r for r in R if r["topic"] == t]; s = [r for r in X if r["subs"] < 50000]; n90 = [r for r in X if r["age"] <= 90]; top = sorted([r["views"] for r in X], reverse=True)[:10]
        L.append(" | ".join(map(str, [t, len(X), int(st.median([r["views"] for r in X])) if X else 0, sum(top)//max(1, len(top)), len(s), int(st.median([r["views"] for r in s])) if s else 0, sum(r["views"] >= 1e5 for r in s), len(n90), sum(r["views"] >= 1e5 for r in n90)])))
    open(f"{a.out}/summary.txt", "w").write("\n".join(L)); print("\n".join(L))
if __name__ == "__main__": main()
