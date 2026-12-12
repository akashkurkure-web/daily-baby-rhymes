"""Synthesize an ORIGINAL, licence-free playful pizzicato + marimba loop for comedy Shorts (audio only, own work).
Bright but soft: 112 bpm, C major, plucked bass, marimba melody, light shaker. Ends on a held tonic chord.
Usage: python3 scripts/make_music_playful.py assets/music/bouncy_pizz_01.wav [seconds]"""
import sys
import numpy as np, soundfile as sf

out = sys.argv[1]; secs = float(sys.argv[2]) if len(sys.argv) > 2 else 60
SR = 48000; N = int(secs * SR); mus = np.zeros(N)
rng = np.random.default_rng(3)
f = lambda m: 440 * 2 ** ((m - 69) / 12)


def pluck(freq, d=0.35):  # Karplus-Strong pizzicato
    p = int(SR / freq); buf = rng.uniform(-1, 1, p); y = np.zeros(int(d * SR))
    for i in range(len(y)):
        y[i] = buf[i % p]; buf[i % p] = 0.497 * (buf[i % p] + buf[(i + 1) % p])
    return y * np.exp(-np.arange(len(y)) / SR / 0.25)


def marimba(freq, d=0.6):
    x = np.arange(int(d * SR)) / SR
    return sum(a * np.sin(2 * np.pi * freq * m * x) * np.exp(-x / (0.3 / m)) for m, a in ((1, 1), (4, .25), (10, .05))) * np.minimum(x / 0.002, 1)


def add(x, at, g):
    s = int(at * SR)
    if s >= N: return
    e = min(N, s + len(x)); mus[s:e] += g * x[:e - s]


beat = 60 / 112
prog = [(48, (60, 64, 67)), (53, (60, 65, 69)), (55, (59, 62, 67)), (48, (60, 64, 67))]
mel = [[72, None, 76, 79, 76, None, 74, 72], [77, None, 76, 74, 72, None, 69, None],
       [74, 76, 77, 79, 77, 76, 74, None], [72, 76, 79, 84, 79, None, 72, None]]
cache = {}
bar = 0; t0 = 0.0
while t0 < secs - 2.5:
    root, ch = prog[bar % 4]
    for k in range(4):  # bass on beats, chord stabs on offbeats
        add(cache.setdefault(('p', root + (0 if k % 2 == 0 else 7)), pluck(f(root + (0 if k % 2 == 0 else 7)), 0.4)), t0 + k * beat, 0.5)
        for m in ch:
            add(cache.setdefault(('p', m), pluck(f(m), 0.25)), t0 + k * beat + beat / 2, 0.12)
    for k, m in enumerate(mel[bar % 4]):
        if m: add(cache.setdefault(('m', m), marimba(f(m))), t0 + k * beat / 2, 0.28)
    for k in range(8):  # soft shaker
        n = rng.standard_normal(int(0.04 * SR)) * np.exp(-np.arange(int(0.04 * SR)) / SR / 0.012)
        add(n, t0 + k * beat / 2, 0.025 if k % 2 else 0.04)
    t0 += 4 * beat; bar += 1
for m in (60, 64, 67, 72):  # final chord
    add(marimba(f(m), 2.5), t0, 0.25)
mus = mus / np.abs(mus).max() * 0.7
fade = int(1.5 * SR); mus[-fade:] *= np.linspace(1, 0, fade)
sf.write(out, mus.astype(np.float32), SR); print('wrote', out, secs, 's')
