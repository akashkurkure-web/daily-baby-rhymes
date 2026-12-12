"""Original synthesized cartoon SFX + playful music (numpy only, 48 kHz). Ours, so no licence issues.
Usage: python3 scripts/sfx_music.py <out_dir> [music_seconds]"""
import os, sys
import numpy as np
import soundfile as sf
SR = 48000
rng = np.random.default_rng(7)
t_ = lambda d: np.arange(int(SR * d)) / SR
def env(n, a=0.005, r=0.2):
    e = np.ones(n); na, nr = int(SR * a), min(n, int(SR * r))
    e[:na] = np.linspace(0, 1, na); e[-nr:] *= np.linspace(1, 0, nr) ** 2; return e
def norm(x, p=0.8): return x / (np.abs(x).max() + 1e-9) * p
def boing(d=0.7):
    t = t_(d); f = 180 + 520 * np.exp(-t * 5) * np.abs(np.sin(2 * np.pi * 3 * t)) + 15 * np.sin(2 * np.pi * 22 * t)
    return norm(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 4))
def pop(d=0.12):
    t = t_(d); f = 900 * np.exp(-t * 30) + 180
    return norm(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 35))
def whoosh(d=0.8):
    n = int(SR * d); x = rng.standard_normal(n); out = np.zeros(n); y = 0
    for i in range(n):  # sweeping one-pole lowpass
        a = 0.02 + 0.25 * np.sin(np.pi * i / n); y += a * (x[i] - y); out[i] = y
    return norm(out * np.sin(np.pi * np.arange(n) / n) ** 2, 0.6)
def twinkle(d=1.2):
    out = np.zeros(int(SR * d))
    for k, f in enumerate([1568, 1976, 2349, 3136, 2637]):
        t = t_(0.5); s = (np.sin(2 * np.pi * f * t) + 0.3 * np.sin(2 * np.pi * 2 * f * t)) * np.exp(-t * 7)
        i = int(SR * 0.12 * k); out[i:i + len(s)] += s[:len(out) - i]
    return norm(out, 0.55)
def slide_whistle(d=0.6, up=True):
    t = t_(d); f = (500 + 900 * t / d) if up else (1400 - 900 * t / d)
    return norm(np.sin(2 * np.pi * np.cumsum(f) / SR) * env(len(t), 0.02, 0.1), 0.6)
def tiptoe(d=1.2):
    out = np.zeros(int(SR * d))
    for k in range(6):
        t = t_(0.08); s = np.sin(2 * np.pi * (1200 if k % 2 else 1000) * t) * np.exp(-t * 60)
        i = int(SR * 0.2 * k); out[i:i + len(s)] += s
    return norm(out, 0.5)
def music(secs=70, bpm=126):
    beat = 60 / bpm; n = int(SR * secs); out = np.zeros(n)
    prog = [(261.6, 329.6, 392.0), (349.2, 440.0, 523.3), (392.0, 493.9, 587.3), (261.6, 329.6, 392.0)]
    mel = [0, 2, 4, 2, 5, 4, 2, 0, 1, 2, 4, 5, 4, 2, 1, 0]
    scale = [523.3, 587.3, 659.3, 698.5, 784.0, 880.0]
    def note(f, d, shape='marimba'):
        t = t_(d)
        if shape == 'marimba': s = (np.sin(2 * np.pi * f * t) + 0.25 * np.sin(2 * np.pi * 4 * f * t)) * np.exp(-t * 9)
        else: s = (2 / np.pi) * np.arcsin(np.sin(2 * np.pi * f * t)) * np.exp(-t * 3)  # soft triangle bass
        return s
    b = 0
    while b * beat < secs - 1:
        chord = prog[(b // 4) % 4]; i = int(b * beat * SR)
        bs = note(chord[0] / 2, beat * 0.9, 'bass') * 0.5; out[i:i + len(bs)] += bs[:n - i]
        for h in (0, 0.5):  # marimba melody in eighths
            j = int((b + h) * beat * SR); f = scale[mel[(2 * b + int(h * 2)) % 16]]
            s = note(f, beat * 0.6) * 0.35; out[j:j + len(s)] += s[:n - j]
        sh = rng.standard_normal(int(SR * 0.04)) * np.exp(-np.arange(int(SR * 0.04)) / 300) * 0.08  # shaker
        k = int((b + 0.5) * beat * SR); out[k:k + len(sh)] += sh[:n - k]
        b += 1
    fade = int(SR * 2); out[-fade:] *= np.linspace(1, 0, fade)
    return norm(out, 0.7)
if __name__ == '__main__':
    d = sys.argv[1]; secs = float(sys.argv[2]) if len(sys.argv) > 2 else 70; os.makedirs(d, exist_ok=True)
    for name, fn in [('boing', boing), ('pop', pop), ('whoosh', whoosh), ('twinkle', twinkle), ('slide_up', slide_whistle),
                     ('slide_down', lambda: slide_whistle(up=False)), ('tiptoe', tiptoe)]:
        sf.write(os.path.join(d, f'{name}.wav'), fn(), SR)
    sf.write(os.path.join(d, 'music_playful.wav'), music(secs), SR); print('wrote sfx + music to', d)
