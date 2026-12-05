# 1930s cartoon score + sound effects for the rubber-hose test (0-61 s). Everything synthesized here (no licensed audio).
# usage: python mix_rh.py VO.wav out.wav      (VO must be 48 kHz)
import sys, wave, numpy as np
from scipy.signal import butter, lfilter

SR = 48000; DUR = 178.0; N = int(SR * DUR)
rng = np.random.default_rng(5)
def sec(s): return int(s * SR)
def bp(x, lo, hi, o=2): b, a = butter(o, [lo / (SR / 2), hi / (SR / 2)], 'band'); return lfilter(b, a, x)
def lp(x, f, o=2): b, a = butter(o, f / (SR / 2)); return lfilter(b, a, x)
def hp(x, f, o=2): b, a = butter(o, f / (SR / 2), 'high'); return lfilter(b, a, x)
def env(n, a, d): t = np.arange(n) / SR; return np.minimum(1, t / max(a, 1e-4)) * np.exp(-np.maximum(0, t - a) / d)
def readwav(p):
    w = wave.open(p); assert w.getframerate() == SR; ch = w.getnchannels()
    a = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
    return a.reshape(-1, 2).mean(1) if ch == 2 else a

M = np.zeros(N); FX = np.zeros(N)
def put(buf, sig, t, g=1.0):
    i = int(t * SR)
    if i < 0 or i >= N: return
    s = sig[:N - i] * g; buf[i:i + len(s)] += s

# ---------- instruments ----------
def ks(f, d=1.0, bright=.5):               # Karplus-Strong plucked string
    n = sec(d); p = max(2, int(SR / f)); buf = rng.uniform(-1, 1, p); out = np.zeros(n)
    for i in range(n):
        out[i] = buf[i % p]; buf[i % p] = .996 * (bright * buf[i % p] + (1 - bright) * buf[(i + 1) % p]) if True else 0
    return out * env(n, .002, d * .5)
_cache = {}
def pluck(f, d=1.0, bright=.5):
    k = (round(f, 2), d, bright)
    if k not in _cache: _cache[k] = ks(f, d, bright)
    return _cache[k]
def piano(freqs, d=.5):
    n = sec(d); t = np.arange(n) / SR; x = np.zeros(n)
    for f in freqs: x += (np.sin(2 * np.pi * f * t) + .45 * np.sin(4 * np.pi * f * t) + .2 * np.sin(6 * np.pi * f * t)) * np.exp(-t / .22)
    return x * np.minimum(1, t / .003) / len(freqs)
def brush(d=.18): n = sec(d); return bp(rng.standard_normal(n), 2500, 9000) * env(n, .01, .06)
def ride(): n = sec(.25); return bp(rng.standard_normal(n), 6000, 12000) * env(n, .001, .05)
def kick(): n = sec(.2); t = np.arange(n) / SR; return np.sin(2 * np.pi * (60 + 60 * np.exp(-t * 30)) * t) * env(n, .001, .08)
def xylo(f, d=.4): n = sec(d); t = np.arange(n) / SR; return (np.sin(2 * np.pi * f * t) + .3 * np.sin(2 * np.pi * 4 * f * t) * np.exp(-t * 40)) * np.exp(-t / .12)

# ---------- score: sneaky minor swing, 132 bpm ----------
BPM = 100; B = 60 / BPM; SW = .64           # swing ratio
NOTE = lambda m: 440 * 2 ** ((m - 69) / 12)
prog_ = [('Dm', [50, 53, 57, 60], [38, 41, 45, 43]), ('Dm', [50, 53, 57, 60], [38, 45, 41, 40]),
         ('Gm', [55, 58, 62, 65], [43, 46, 50, 46]), ('A7', [57, 61, 64, 67], [45, 49, 52, 49])]
mel = [74, None, 77, 76, 74, None, 69, None, 70, None, 74, 72, 69, None, None, None]   # little detective motif
t = 0.0; bar = 0
while t < DUR:
    name, ch, bass = prog_[bar % 4]
    for beat in range(4):
        tb = t + beat * B
        put(M, pluck(NOTE(bass[beat]), .9, .45), tb, .55)               # walking upright bass
        if beat in (1, 3): put(M, piano([NOTE(m) for m in ch[1:]], .35), tb, .32)   # stride chord stabs
        else: put(M, piano([NOTE(ch[0] - 12)], .3), tb, .25)
        put(M, ride(), tb, .06); put(M, ride(), tb + B * SW, .035)      # soft swung ride
        if beat in (1, 3): put(M, brush(), tb, .16)
        if beat == 0: put(M, kick(), tb, .15)
    if bar % 8 == 0:
        for k, m in enumerate(mel[(bar % 4) * 4:(bar % 4) * 4 + 8]):
            if m: put(M, xylo(NOTE(m)), t + (k // 2) * B + (k % 2) * B * SW, .16)
    t += 4 * B; bar += 1
# old-radio colour + gentle saturation + vinyl crackle
M = np.tanh(bp(M, 90, 7000) * 1.6) / 1.6
crack = np.zeros(N); idx = rng.integers(0, N, int(DUR * 22)); crack[idx] = rng.uniform(-.5, .5, len(idx)); M += hp(crack, 1500) * .5 + bp(rng.standard_normal(N), 300, 3000) * .004

# ---------- cartoon effects ----------
def boing(f0=180, d=.5):
    n = sec(d); t = np.arange(n) / SR; f = f0 * (1 + .5 * np.exp(-t * 6) * np.sin(2 * np.pi * 14 * t)); ph = 2 * np.pi * np.cumsum(f) / SR
    return np.sin(ph) * env(n, .003, .18)
def slide(f0, f1, d=.45):
    n = sec(d); t = np.arange(n) / SR; f = f0 * (f1 / f0) ** (t / d); ph = 2 * np.pi * np.cumsum(f * (1 + .01 * np.sin(2 * np.pi * 6 * t))) / SR
    return (np.sin(ph) + .2 * np.sin(2 * ph)) * np.minimum(1, t / .02) * np.minimum(1, (d - t) / .05)
def pop(): n = sec(.09); t = np.arange(n) / SR; return np.sin(2 * np.pi * (900 * np.exp(-t * 30) + 200) * t) * env(n, .001, .025)
def ding(f=2400): n = sec(.6); t = np.arange(n) / SR; return (np.sin(2 * np.pi * f * t) + .5 * np.sin(2 * np.pi * f * 2.76 * t)) * np.exp(-t / .12) * .5
def block(): n = sec(.06); t = np.arange(n) / SR; return np.sin(2 * np.pi * 1100 * t) * env(n, .001, .015)
def zip_(): n = sec(.35); return bp(rng.standard_normal(n), 800, 6000) * np.linspace(0, 1, n) ** 2 * np.linspace(1, 0, n) ** .3
def thump(): n = sec(.3); t = np.arange(n) / SR; return np.sin(2 * np.pi * (55 + 90 * np.exp(-t * 25)) * t) * env(n, .002, .09) + bp(rng.standard_normal(n), 200, 2000) * env(n, .001, .02) * .4
def beep():
    n = sec(.3); t = np.arange(n) / SR; return np.sin(2 * np.pi * 1568 * t) * (t < .12) * np.minimum(1, t / .004) * .5 + np.sin(2 * np.pi * 2093 * t) * ((t > .14) & (t < .27)) * .5
def comet(d=3.6): n = sec(d); t = np.arange(n) / SR; return bp(rng.standard_normal(n), 400, 5000) * np.sin(np.pi * t / d) ** 2 * .6 + slide(300, 1200, d) * .25

for k in range(6): put(FX, block(), .3 + k * .22, .5)                 # hop-walk in
put(FX, beep(), 2.48, .6); put(FX, ding(3000), 2.62, .35)
put(FX, zip_(), 3.0, .6)
for i, tt in enumerate([3.64, 3.82, 4.0]): put(FX, boing(160 + i * 50), tt, .6)
for k in range(9): put(FX, ding(2200 + 150 * (k % 4)), 4.4 + k * .13, .35)
put(FX, slide(500, 1300, .4), 5.6, .35)
put(FX, pop(), 6.92, .8)
put(FX, boing(300, .4), 9.86, .5)
for k in range(4): put(FX, pluck(NOTE(62 + (k % 2) * 3), .3, .7), 10.6 + k * .1, .6)   # tiptoe pizzicato
put(FX, pop(), 11.0, .9); put(FX, slide(1400, 500, .5), 11.2, .3)
put(FX, slide(900, 300, .6), 13.4, .35)
put(FX, pop(), 14.8, .8); put(FX, pop(), 16.36, .8)
for k in range(3): put(FX, ding(2600), 19.0 + k * 1.1, .3)
put(FX, zip_(), 20.7, .6)
put(FX, ding(2000), 21.1, .5)
for k in range(40): put(FX, ding(1800 + rng.uniform(0, 1600)), 23.5 + rng.uniform(0, 4.3), .18)
for k in range(16): put(FX, block(), 26.5 + k * .1, .35)
put(FX, thump(), 28.15, .9)
put(FX, thump(), 31.45, .8); put(FX, thump(), 34.15, .7)
for k in range(6): put(FX, block(), 40.3 + k * .27, .35)
put(FX, zip_(), 41.7, .6)
put(FX, comet(), 43.0, .7)
put(FX, pop(), 47.4, .7); put(FX, ding(2400), 52.15, .5); put(FX, thump(), 52.3, .4)
put(FX, pop(), 54.0, .7); put(FX, ding(1900), 57.9, .3); put(FX, ding(2300), 58.0, .3)
put(FX, slide(800, 200, .7), 60.05, .45)
put(FX, pop(), 64.85, .6)
for k in range(14): put(FX, ding(1900 + 120 * (k % 5)), 68.6 + k * .09, .28)
put(FX, thump(), 69.8, .6)
put(FX, zip_(), 72.8, .5); put(FX, pop(), 75.3, .7)
for i, tt in enumerate([76.5, 77.4, 78.4, 78.6]): put(FX, slide(500 + 150 * i, 1400, .4), tt, .3)
put(FX, ding(2200), 76.9, .4); put(FX, boing(200), 82.4, .6); put(FX, ding(3000), 85.3, .4); put(FX, thump(), 87.65, .7)
put(FX, zip_(), 89.2, .5); put(FX, pop(), 89.6, .6); put(FX, pop(), 93.1, .5); put(FX, slide(400, 900, .4), 94.8, .3); put(FX, pop(), 95.5, .5)
put(FX, pop(), 99.1, .6)
for k in range(5): put(FX, block(), 100.7 + k * .2, .35)
put(FX, ding(2600), 103.6, .5)
put(FX, zip_(), 104.9, .5); put(FX, pop(), 105.3, .6); put(FX, thump(), 105.45, .5)
put(FX, pop(), 110.8, .5); put(FX, pop(), 111.4, .5)
for k in range(8): put(FX, ding(2100 + 100 * (k % 3)), 112.3 + k * .17, .25)
for k in range(10): put(FX, block(), 112.7 + k * .1, .3)
put(FX, thump(), 118.5, .8); put(FX, pop(), 121.7, .6)
put(FX, zip_(), 126.0, .5); put(FX, pop(), 126.4, .5); put(FX, boing(260), 128.9, .5)
put(FX, pop(), 135.2, .6); put(FX, ding(2600), 136.7, .45); put(FX, pop(), 138.5, .6); put(FX, thump(), 140.2, .6)
put(FX, slide(300, 1200, .5), 143.6, .4)
put(FX, zip_(), 145.9, .5); put(FX, pop(), 151.0, .5)
put(FX, ding(2400), 152.95, .5)
for k in range(8): put(FX, block(), 152.8 + k * .32, .3)
for tt in (157.4, 159.1, 163.4): put(FX, pop(), tt, .6); put(FX, ding(2800), tt + .1, .35)
put(FX, pop(), 168.5, .6); put(FX, ding(3000), 169.8, .45)
put(FX, thump(), 174.62, 1.0); put(FX, slide(400, 1200, .5), 175.7, .3)
for c in [6.8, 9.6, 13.3, 16.2, 31.3, 37.7, 47.3, 64.7, 109.7, 116.4, 152.6, 157.0, 168.4]: put(FX, zip_(), c - .2, .3)   # whip-pan swishes
put(FX, slide(600, 1500, .35), 2.0, .25)                                   # card flips in
for k in range(1, 5): put(FX, ding(2000 + 200 * k), 43.0 + .68 * k, .35)  # map pins light up
put(FX, slide(900, 300, .3), 159.4, .25); put(FX, thump(), 160.55, .7); put(FX, boing(110, .6), 161.85, .6)   # interest monster sneaks, chomps, burps


# ---------- ambience beds per location ----------
AMB = np.zeros(N)
def bed(t0, t1, sig_fn, g):
    i0, i1 = sec(t0), min(N, sec(t1)); n = i1 - i0
    if n <= 0: return
    x = sig_fn(n); f = np.ones(n); r = min(n // 2, sec(.3)); f[:r] = np.linspace(0, 1, r); f[-r:] = np.linspace(1, 0, r); AMB[i0:i1] += x * f * g
rain = lambda n: lp(bp(rng.standard_normal(n), 400, 9000), 6000) * .5 + hp(np.where(rng.random(n) < .0006, rng.uniform(-1, 1, n), 0), 2000) * .6
hum = lambda n: np.sin(2 * np.pi * 55 * np.arange(n) / SR) * .3 + lp(rng.standard_normal(n), 200) * .8
wind = lambda n: bp(rng.standard_normal(n), 150, 1200) * (0.6 + .4 * np.sin(2 * np.pi * .15 * np.arange(n) / SR))
for a, b in [(0, 3.3), (6.8, 21.0), (37.7, 42.0), (126.3, 178.0)]: bed(a, b, rain, .04)
bed(21.0, 37.7, hum, .06); bed(73.1, 89.5, hum, .06); bed(3.3, 6.8, wind, .05); bed(42.0, 73.1, wind, .05); bed(152.6, 157.0, wind, .05)
# ---------- voice + ducking ----------
vo = readwav(sys.argv[1])[:N]; V = np.zeros(N); V[:len(vo)] = vo

envv = lp(np.abs(V), 6); duck = 1 - .6 * np.clip(envv / (envv.max() * .25 + 1e-9), 0, 1)
mix = V * 1.0 + M * .26 * duck + FX * .6 + AMB
mix[-sec(.6):] *= np.linspace(1, 0, sec(.6))
mix = mix / (np.abs(mix).max() + 1e-9) * .9
w = wave.open(sys.argv[2], 'w'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((mix * 32767).astype(np.int16).tobytes()); w.close(); print('mix ok', DUR)
