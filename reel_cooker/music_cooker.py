# writes music.wav and sfx.wav next to this script (44.1k mono->stereo)
import json, os, numpy as np, wave
D = os.path.dirname(os.path.abspath(__file__)); TL = json.load(open(os.path.join(D, "timeline.json"))); B = TL["starts"] + [TL["ends"][-1]]; TOT = TL["total"] + 1.0
SR = 44100; N = int(TOT * SR); t = np.arange(N) / SR; rng = np.random.default_rng(7)
def save(name, x):
    x = np.clip(x, -1, 1); y = (np.stack([x, x], 1) * 32767).astype(np.int16)
    with wave.open(os.path.join(D, name), "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(y.tobytes())
# music: warm pad (Am-F-C-G, 4 s each) + soft pulse
ch = [[220, 261.63, 329.63], [174.61, 220, 261.63], [261.63, 329.63, 392], [196, 246.94, 293.66]]
m = np.zeros(N)
for i in range(int(TOT // 4) + 1):
    a, b = int(i * 4 * SR), min(N, int((i + 1) * 4 * SR)); tt = t[a:b] - i * 4; env = np.minimum(1, tt / 1.2) * np.minimum(1, (4 - tt) / 1.2)
    for f in ch[i % 4]: m[a:b] += env * (np.sin(2 * np.pi * f * tt) + .4 * np.sin(2 * np.pi * f * 2 * tt + 1)) * .06
    m[a:b] += env * np.sin(2 * np.pi * ch[i % 4][0] / 2 * tt) * .1
beat = (t % .5) < .04; m += beat * np.sin(2 * np.pi * 60 * t) * np.exp(-((t % .5) * 30)) * .25
m *= np.minimum(1, t / 1.5) * np.minimum(1, (TOT - t) / 1.0); save("music.wav", m * .8)
# sfx: whistle bursts (hiss + tone), pops, whoosh on cuts
s = np.zeros(N)
def add(at, sig):
    a = int(at * SR); b = min(N, a + len(sig)); 
    if a < N: s[a:b] += sig[:b - a]
def whistle(dur=.42, vol=.5, f=2700):
    n = int(dur * SR); tt = np.arange(n) / SR; env = np.minimum(1, tt / .04) * np.exp(-tt * 3.0) * np.minimum(1, (dur - tt) / .06)
    hiss = np.convolve(rng.standard_normal(n), np.ones(3) / 3, "same") * .5
    tone = np.sin(2 * np.pi * (f + 80 * np.sin(tt * 40)) * tt) * .5
    return (hiss + tone) * env * vol
def pop(vol=.8):
    n = int(.25 * SR); tt = np.arange(n) / SR; return (np.sin(2 * np.pi * 180 * np.exp(-tt * 18) * tt * 8) * np.exp(-tt * 14) + .4 * rng.standard_normal(n) * np.exp(-tt * 30)) * vol
def whoosh(vol=.3):
    n = int(.5 * SR); tt = np.arange(n) / SR; env = np.sin(np.pi * tt / .5) ** 2; return rng.standard_normal(n) * env * vol * np.linspace(.3, 1, n)
def hissbed(dur, vol):
    n = int(dur * SR); tt = np.arange(n) / SR; return np.convolve(rng.standard_normal(n), np.ones(5) / 5, "same") * vol * np.minimum(1, tt / .5) * np.minimum(1, (dur - tt) / .5)
x = .12
while x < B[1] - .3: add(x, whistle(.32, .42)); x += .55
x = B[6] + .1
while x < TOT - .5: add(x, whistle(.36, .4)); x += .8
add(B[1] + .5, hissbed(B[2] - B[1] - 1, .08)); add(B[2] + 2.0, pop(.7)); add(B[2] + 2.2, pop(.5))
add(B[2] + 2.3, hissbed(B[3] - B[2] - 2.6, .05))
u = 3.1
while B[3] + u < B[4] - .5: add(B[3] + u, whistle(.7, .35, 2300)); u += 2.1
add(B[4] + 2.3, pop(.95)); add(B[4] + 2.35, hissbed(1.9, .18)); add(B[4] + 4.9, pop(.7)); add(B[4] + 4.95, hissbed(2.8, .15))
for i, tt in enumerate((B[4] + 2.45, B[4] + 5.05, B[4] + 8.2)): add(tt, pop(.35))
for c in B[1:7]: add(max(0, c - .25), whoosh(.25))
add(B[5] + 1.0, whistle(.3, .15, 1800)); add(B[5] + 2.6, whistle(.3, .15, 1800)); add(B[5] + 4.2, whistle(.3, .15, 1800))
save("sfx.wav", s * .8)
print("ok")
