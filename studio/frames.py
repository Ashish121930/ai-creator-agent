"""Print frame ranges as a JSON matrix: python studio/frames.py PROJECT CHUNKS [fps]"""
import json, re, sys
proj, n = sys.argv[1], int(sys.argv[2]); fps = int(sys.argv[3]) if len(sys.argv) > 3 else 30
html = open(f'{proj}/index.html').read()
m = re.search(r'DUR\s*=\s*([0-9.]+)', html)
total = int(round(float(m.group(1)) * fps))
if n <= 0:
    n = max(2, min(20, total // 900 + 1))  # ~30 s of video per machine
step = -(-total // n)
print(json.dumps({"include": [{"i": k, "a": k * step, "b": min(total, (k + 1) * step)} for k in range(n) if k * step < total]}))
