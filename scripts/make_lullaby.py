"""Synthesize an original, license-free xylophone lullaby loop (audio only).
Usage: python3 scripts/make_lullaby.py assets/music/lullaby_xylo_01.wav [seconds]"""
import sys
import numpy as np, soundfile as sf
out = sys.argv[1]; secs = float(sys.argv[2]) if len(sys.argv) > 2 else 120
SR = 48000; N = int(secs * SR); music = np.zeros(N, np.float32)
note = lambda m: 440 * 2 ** ((m - 69) / 12)
def tone(f, dur, decay, partials=((1, 1), (3.9, 0.25), (9.2, 0.06))):
    t = np.arange(int(dur * SR)) / SR
    env = np.exp(-t / decay) * np.minimum(t / 0.004, 1)
    return sum(a * np.sin(2 * np.pi * f * m * t) * env ** (1 + m * 0.3) for m, a in partials).astype(np.float32)
def add(x, s0):
    if s0 >= N: return
    e = min(N, s0 + len(x)); music[s0:e] += x[:e - s0]
beat = 60 / 92; prog = [(60, 64, 67), (55, 59, 62), (57, 60, 64), (53, 57, 60)]; pat = [0, 1, 2, 3, 2, 1, 0, 2]
t0, bar = 0.0, 0
while t0 < secs:
    ch = prog[bar % 4]; tones = [ch[0] + 12, ch[1] + 12, ch[2] + 12, ch[0] + 24]
    for k, p in enumerate(pat):
        add(tone(note(tones[p]), 1.2, 0.35) * 0.22, int((t0 + k * beat / 2) * SR))
    d = 4 * beat; tt = np.arange(int(d * SR)) / SR; env = np.sin(np.pi * tt / d) ** 2
    for m in ch:
        add((np.sin(2 * np.pi * note(m - 12) * tt) * env * 0.05).astype(np.float32), int(t0 * SR))
    t0 += d; bar += 1
music /= np.abs(music).max() / 0.7
sf.write(out, music, SR); print('wrote', out, secs, 's')
