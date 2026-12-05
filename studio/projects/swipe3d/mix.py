# Sound design + score for "Every Time You Tap Your Card" — everything synthesized in code (no licensed audio),
# every effect keyed to the same timeline as main.js. usage: python mix.py VO.wav out_mix.wav
import sys, wave, numpy as np
from scipy.signal import butter, lfilter

SR = 48000
DUR = 178.0
N = int(SR * DUR)
rng = np.random.default_rng(11)


def readwav(p):
    w = wave.open(p); sr = w.getframerate(); ch = w.getnchannels()
    a = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
    if ch == 2: a = a.reshape(-1, 2).mean(1)
    assert sr == SR, sr
    return a


def bp(x, lo, hi, o=2):
    b, a = butter(o, [lo / (SR / 2), hi / (SR / 2)], 'band'); return lfilter(b, a, x)


def lp(x, f, o=2):
    b, a = butter(o, f / (SR / 2)); return lfilter(b, a, x)


L = np.zeros(N); R = np.zeros(N)


def put(sig, t, g=1.0, pan=0.0):
    i = int(t * SR)
    if i >= N or i < 0: return
    s = sig[: N - i] * g
    L[i:i + len(s)] += s * np.cos((pan + 1) * np.pi / 4) * 1.414
    R[i:i + len(s)] += s * np.sin((pan + 1) * np.pi / 4) * 1.414


def env(n, a, d):
    t = np.arange(n) / SR; return np.minimum(1, t / max(a, 1e-4)) * np.exp(-np.maximum(0, t - a) / d)


def sec(s): return int(s * SR)


# ---------- effects ----------
def click():
    n = sec(.05); x = rng.standard_normal(n) * env(n, .0005, .006); x = bp(x, 1500, 7000)
    t = np.arange(n) / SR; x += np.sin(2 * np.pi * 2400 * t) * env(n, .0005, .01) * .4; return x


def beep():
    n = sec(.32); t = np.arange(n) / SR; e = np.minimum(1, t / .005) * np.where(t < .12, 1, np.exp(-(t - .12) / .03))
    x = (np.sin(2 * np.pi * 1568 * t) + .4 * np.sin(2 * np.pi * 3136 * t)) * e
    t2 = t - .14; e2 = (t2 > 0) * np.minimum(1, np.maximum(t2, 0) / .005) * np.where(t2 < .12, 1, np.exp(-np.maximum(t2 - .12, 0) / .03))
    x += (np.sin(2 * np.pi * 2093 * t) + .4 * np.sin(2 * np.pi * 4186 * t)) * e2
    return x * .35


def whoosh(d=.55, lo=300, hi=4000):
    n = sec(d); t = np.arange(n) / SR; x = rng.standard_normal(n)
    e = np.sin(np.pi * np.clip(t / d, 0, 1)) ** 2
    y = np.zeros(n)
    for k in range(6):   # sweeping band
        a, b = int(k * n / 6), int((k + 1) * n / 6); f = lo + (hi - lo) * np.sin(np.pi * (k + .5) / 6)
        y[a:b] = bp(x, max(80, f * .6), min(20000, f * 1.6))[a:b]
    return lp(y * e, 9000) * .9


def coin(f0=2100):
    n = sec(.9); t = np.arange(n) / SR; x = np.zeros(n)
    for f, a, d in [(f0, 1, .35), (f0 * 1.62, .6, .25), (f0 * 2.45, .4, .18), (f0 * 3.1, .25, .12)]:
        x += a * np.sin(2 * np.pi * f * t + rng.random() * 6) * env(n, .001, d)
    return x * .22


def thump(f=55, d=.6, g=1.0):
    n = sec(d + .3); t = np.arange(n) / SR; fr = f * (1 + 1.5 * np.exp(-t / .03))
    x = np.sin(2 * np.pi * np.cumsum(fr) / SR) * env(n, .002, d * .45)
    x += lp(rng.standard_normal(n), 900) * env(n, .001, .05) * .5
    return x * g


def bell(f=880):
    n = sec(1.8); t = np.arange(n) / SR
    x = sum(a * np.sin(2 * np.pi * f * m * t) * env(n, .003, d) for m, a, d in [(1, 1, .9), (2.01, .35, .5), (3.03, .15, .3)])
    return x * .25


def tick():
    n = sec(.03); x = rng.standard_normal(n) * env(n, .0003, .004); return bp(x, 2500, 9000) * .5


def swish(d=.4):
    n = sec(d); x = rng.standard_normal(n); e = np.sin(np.pi * np.arange(n) / n) ** 1.5
    return bp(x, 1200, 7000) * e * .35


def riser(d):
    n = sec(d); t = np.arange(n) / SR; x = rng.standard_normal(n)
    return bp(x, 400, 5000) * (t / d) ** 2 * .25


# ---------- cue sheet (seconds; same timeline as main.js) ----------
CUTS = [3.3, 6.8, 21.0, 41.8, 72.8, 74.8, 89.3, 104.9, 109.3, 116.2, 126.0, 146.0, 152.6, 157.0]
for c in CUTS: put(whoosh(.6), c - .3, .55, rng.uniform(-.4, .4))
put(whoosh(.9, 200, 2500), .1, .35)                     # open
put(swish(.5), 1.6, .5, .3)                              # card moves in
put(click(), 2.42, .9); put(beep(), 2.62, .8, .2)        # tap + approved
put(thump(70, .4, .45), 3.64)                            # "three"
put(coin(2300), 10.15, .9, .5); [put(coin(1800 + 200 * i), 4.3 + i * .18, .35, rng.uniform(-.6, .6)) for i in range(6)]; put(whoosh(.5, 800, 6000), 10.3, .3, .6)   # 12 cents leaves
put(swish(.45), 16.6, .55, -.5)                          # cash bill lifts
for k in range(34): put(tick(), 26.4 + k * .058, .5 + .5 * k / 34)          # counter
put(thump(48, .9, .9), 28.3)                             # $198B lands
put(click(), 31.4, .4)                                   # source chip
put(riser(1.6), 39.4, .9); put(whoosh(.7, 300, 5000), 40.6, .6)            # dive into the swipe
for tt, f in [(42.2, 880), (47.6, 988), (55.0, 1175), (65.8, 784)]: put(bell(f), tt, .9)
for a, b in [(42.3, 47.5), (52.9, 55.0), (63.9, 65.8), (70.6, 72.4)]: put(riser(b - a), a, .55)
put(thump(60, .5, .5), 60.9); put(thump(50, .8, .8), 69.84)                # 0.1% / INTERCHANGE
put(thump(40, 1.2, .9), 75.0); put(swish(1.0) * 1.5, 74.9, .7)             # vault door
for k in range(12): put(coin(1800 + rng.random() * 900), 76.4 + k * .22, .55, rng.uniform(-.6, .6))
put(click(), 82.0, .5); put(click(), 82.6, .5)
put(thump(55, .7, .8), 87.8)                             # up to 4%
put(swish(.35), 95.6, .6); put(thump(90, .25, .4), 96.0)                   # sliver pops
for tt in (99.1, 100.7, 101.9): put(swish(.3), tt, .45)
put(coin(2500), 103.5, .9, .5)                           # only credit gets cash back
put(swish(.7), 105.4, .7)                                # folder opens
put(click(), 109.6, .4); put(click(), 110.1, .4)
for k in range(5): put(coin(2000 + k * 120), 112.3 + k * .42, .35)
put(thump(65, .5, 1.0), 116.5); put(click(), 116.55, .8)                   # stamp
put(swish(.5), 128.8, .4); put(swish(.5), 129.2, .4)
put(riser(1.3), 134.9, .5); put(riser(1.4), 138.2, .5)                     # receipts print
put(thump(60, .6, .8), 143.96)                           # 9x
for tt in (153.15, 157.35, 163.15): put(swish(.18) * 1.2, tt, .7); put(tick(), tt + .2, 1.2)
put(thump(120, .25, .5), 169.8); put(click(), 169.8, .6)                   # subscribe pop
put(thump(55, .7, 1.1), 174.6); put(click(), 174.62, 1.0)                  # CASE CLOSED

# ---------- score: slow minor pulse, 84 bpm, synthesized ----------
BPM = 84; beat = 60 / BPM
chords = [[57, 60, 64], [53, 57, 60], [48, 52, 55], [55, 59, 62]]            # Am F C G
mt = lambda m: 440 * 2 ** ((m - 69) / 12)
music = np.zeros(N)
bar = beat * 4; nb = int(DUR / bar) + 1
for b in range(nb):
    ch = chords[b % 4]; t0 = b * bar
    n = sec(bar + 1.5); t = np.arange(n) / SR
    pad = sum(np.sin(2 * np.pi * mt(m) * t * (1 + dt)) for m in ch for dt in (-.003, .003)) / 6
    pad *= np.minimum(1, t / .8) * np.exp(-np.maximum(0, t - bar) / .6)
    pad = lp(pad, 1400)
    sub = np.sin(2 * np.pi * mt(ch[0] - 24) * t) * env(n, .02, 1.6) * .5
    i = int(t0 * SR); seg = (pad * .5 + sub)[: max(0, N - i)]; music[i:i + len(seg)] += seg
    for k in range(8):                                    # soft plucked arpeggio
        m = ch[k % 3] + (12 if k >= 4 else 0) + 12; nn = sec(.6); tt = np.arange(nn) / SR
        pl = np.sin(2 * np.pi * mt(m) * tt) * env(nn, .003, .18) * .12
        j = int((t0 + k * beat / 2) * SR); s2 = pl[: max(0, N - j)]; music[j:j + len(s2)] += s2
music = lp(music, 5000)

vo = readwav(sys.argv[1])
VO = np.zeros(N); VO[: min(N, len(vo))] = vo[:N]
# sidechain: duck music under the voice
envv = np.abs(VO); k = sec(.25); envv = np.convolve(envv, np.ones(k) / k, 'same'); envv = envv / (envv.max() + 1e-9)
duck = 1 - .65 * np.clip(envv * 4, 0, 1)
fade = np.ones(N); fi = sec(2.0); fade[:fi] = np.linspace(0, 1, fi); fo = sec(3.0); fade[-fo:] = np.linspace(1, 0, fo)
mus = music * duck * fade * .32
out_l = VO + mus + L * .5; out_r = VO + mus + R * .5
pk = max(np.abs(out_l).max(), np.abs(out_r).max())
if pk > .98: out_l, out_r = out_l / pk * .98, out_r / pk * .98
st = np.stack([out_l, out_r], 1)
w = wave.open(sys.argv[2], 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((np.clip(st, -1, 1) * 32767).astype(np.int16).tobytes()); w.close()
print('mix ok', DUR, 's, peak', round(float(pk), 3))
