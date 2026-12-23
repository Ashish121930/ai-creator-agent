"""What viewers type and ask for: autocomplete expansion + comment requests. python -m lex_tools.audience_ask --ids a,b --out ask"""
import argparse, json, os, re, string, requests
from .channel_analyzer import yt
ap = argparse.ArgumentParser(); ap.add_argument("--ids"); ap.add_argument("--out", default="ask"); a = ap.parse_args(); os.makedirs(a.out, exist_ok=True)
S = ["how did people sleep", "how did people survive", "how did people live before", "how did people bathe", "how did people keep", "how did people cook", "how did people before", "how did medieval", "how did victorians", "how did sailors", "how did soldiers", "how did pioneers", "how did ancient humans", "how did they build", "how did they dig", "how did prisoners", "what was life like", "what was it like", "how were", "why did medieval", "inside a medieval", "inside the titanic", "how did vikings", "how did romans", "how did cowboys", "how did inuit", "how bridges are built", "brooklyn bridge", "underwater construction"]
sug = {}
def g(q):
    try: return requests.get("https://suggestqueries.google.com/complete/search", params=dict(client="firefox", hl="en", gl="US", ds="yt", q=q), timeout=15).json()[1]
    except Exception: return []
for s in S: sug[s] = g(s)
for s in ("how did people ", "how did people survive ", "how did people sleep "):
    for c in string.ascii_lowercase: sug[s + c] = g(s + c)
json.dump(sug, open(f"{a.out}/suggest.json", "w"), indent=1)
R = re.compile(r"(next|please|can you|could you|do (a|one)|video (on|about)|would love|make (a|one)|wonder how|how did|what about)", re.I); out = {}
for v in a.ids.split(","):
    L = []; tok = None
    try:
        for _ in range(4):
            d = yt("commentThreads", part="snippet", videoId=v, order="relevance", maxResults=100, textFormat="plainText", **({"pageToken": tok} if tok else {}))
            for i in d.get("items", []): s = i["snippet"]["topLevelComment"]["snippet"]; L.append((s["likeCount"], s["textDisplay"][:260].replace("\n", " ")))
            tok = d.get("nextPageToken")
            if not tok: break
    except Exception as e: L.append((0, "ERR " + str(e)[:150]))
    out[v] = dict(n=len(L), top=sorted(L, reverse=True)[:14], asks=sorted([x for x in L if R.search(x[1])], reverse=True)[:22])
json.dump(out, open(f"{a.out}/comments.json", "w"), indent=1); print({k: x["n"] for k, x in out.items()})
