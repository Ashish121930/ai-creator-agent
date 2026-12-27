"""Which YouTube handles are already used? python -m lex_tools.handle_check --ids a,b,c --out chaninfo"""
import argparse, json, os
from .channel_analyzer import yt
ap = argparse.ArgumentParser(); ap.add_argument("--ids"); ap.add_argument("--out", default="handles"); a = ap.parse_args(); os.makedirs(a.out, exist_ok=True); R = {}
for h in a.ids.split(","):
    try:
        c = yt("channels", part="snippet,statistics", forHandle="@" + h).get("items", [])
        R[h] = [c[0]["snippet"]["title"], c[0]["statistics"].get("subscriberCount"), c[0]["statistics"].get("videoCount"), c[0]["snippet"]["description"][:120]] if c else None
    except Exception as e: R[h] = "error " + type(e).__name__
json.dump(R, open(a.out + "/handles.json", "w"), indent=1)
for k, v in R.items(): print(k, v)
