"""Synthesize ORIGINAL, licence-free cartoon sound effects (audio only, own work) into assets/sfx/.
Soft, toddler-safe: no harsh transients, every effect normalised to -6 dBFS peak before mixing.
Usage: python3 scripts/make_sfx.py [out_dir]"""
import os, sys
import numpy as np, soundfile as sf

OUT = sys.argv[1] if len(sys.argv) > 1 else 'assets/sfx'
SR = 48000
rng = np.random.default_rng(7)
os.makedirs(OUT, exist_ok=True)


def t(d):
    return np.arange(int(d * SR)) / SR


def env(d, a=0.005, decay=0.2):
    x = t(d)
    return np.minimum(x / a, 1) * np.exp(-x / decay)


def sweep(f0, f1, d, curve=1.0):
    x = t(d); k = (x / d) ** curve
    f = f0 + (f1 - f0) * k
    return np.sin(2 * np.pi * np.cumsum(f) / SR)


def bell(f, d=1.2, decay=0.4):
    x = t(d)
    return sum(a * np.sin(2 * np.pi * f * m * x) * np.exp(-x / (decay / m ** 0.5)) for m, a in ((1, 1), (2.76, .35), (5.4, .12))) * np.minimum(x / 0.003, 1)


def xylo(f, d=0.5):
    x = t(d)
    return sum(a * np.sin(2 * np.pi * f * m * x) * np.exp(-x / (0.18 / m)) for m, a in ((1, 1), (3.9, .3), (9.2, .08))) * np.minimum(x / 0.002, 1)


def noise(d):
    return rng.standard_normal(int(d * SR))


def lowpass(x, a=0.1):
    y = np.zeros_like(x); s = 0.0
    for i, v in enumerate(x):
        s += a * (v - s); y[i] = s
    return y


def cat(*xs, gap=0.0):
    g = np.zeros(int(gap * SR)); out = []
    for x in xs:
        out += [x, g]
    return np.concatenate(out[:-1])


def mix_at(base_d, items):
    y = np.zeros(int(base_d * SR))
    for x, at in items:
        s = int(at * SR); e = min(len(y), s + len(x)); y[s:e] += x[:e - s]
    return y


N = lambda m: 440 * 2 ** ((m - 69) / 12)
fx = {
    'pop': sweep(900, 250, 0.09, 0.5) * env(0.09, 0.002, 0.03) + 0.15 * lowpass(noise(0.09), 0.3) * env(0.09, 0.001, 0.01),
    'sparkle': mix_at(1.2, [(bell(N(m), 0.8, 0.25) * 0.6, i * 0.07) for i, m in enumerate([84, 88, 91, 96, 100])]),
    'boing': sweep(180, 420, 0.5, 0.6) * (1 + 0.6 * np.sin(2 * np.pi * 18 * t(0.5))) * env(0.5, 0.004, 0.22),
    'ribbit': cat(*[np.sign(np.sin(2 * np.pi * 230 * t(0.07))) * lowpass(np.ones(int(.07 * SR)), 1) * env(0.07, 0.004, 0.04) for _ in range(2)], gap=0.05),
    'tiptoe': mix_at(1.8, [(xylo(N(m), 0.3) * 0.7, i * 0.3) for i, m in enumerate([72, 76, 72, 76, 74, 79])]),
    'woodblock': mix_at(0.8, [(np.sin(2 * np.pi * f * t(0.08)) * env(0.08, 0.001, 0.02), i * 0.2) for i, f in enumerate([1100, 900, 1100, 1300])]),
    'sproing': sweep(120, 700, 0.7, 0.8) * (1 + 0.8 * np.sin(2 * np.pi * 22 * t(0.7))) * env(0.7, 0.003, 0.35),
    'whistle_up': sweep(500, 1500, 1.0, 1.2) * np.minimum(t(1.0) / 0.08, 1) * np.minimum((1.0 - t(1.0)) / 0.15, 1),
    'whistle_down': sweep(1500, 450, 1.2, 0.9) * np.minimum(t(1.2) / 0.08, 1) * np.minimum((1.2 - t(1.2)) / 0.2, 1),
    'wobble': np.sin(2 * np.pi * (330 + 40 * np.sin(2 * np.pi * 6 * t(0.9))) * t(0.9)) * env(0.9, 0.02, 0.5),
    'plop': sweep(500, 120, 0.15, 0.4) * env(0.15, 0.002, 0.05) + 0.3 * lowpass(noise(0.15), 0.05) * env(0.15, 0.002, 0.04),
    'squeak': sweep(1400, 2200, 0.18, 0.5) * env(0.18, 0.01, 0.12),
    'giggle_trill': mix_at(1.4, [(xylo(N(m), 0.25) * 0.6, i * 0.08) for i, m in enumerate([79, 81, 83, 84, 86, 88, 89, 91, 93, 96])]),
    'bounce': mix_at(1.2, [(sweep(300, 180, 0.12, 0.6) * env(0.12, 0.002, 0.06) * g, a) for a, g in ((0, 1), (0.35, .7), (0.6, .5), (0.78, .35))]),
    'rustle': lowpass(noise(0.7), 0.25) * env(0.7, 0.15, 0.3) * (0.6 + 0.4 * np.sin(2 * np.pi * 9 * t(0.7))),
    'chime2': mix_at(1.6, [(bell(N(84), 1.2, 0.45), 0), (bell(N(91), 1.2, 0.5), 0.3)]),
    'clink': bell(2400, 0.6, 0.12) + 0.5 * bell(3100, 0.6, 0.1),
    'munch': mix_at(1.3, [(lowpass(noise(0.08), 0.35) * env(0.08, 0.002, 0.03), a) for a in (0, 0.25, 0.5, 0.85)]),
    'harp': mix_at(1.8, [(xylo(N(m), 0.9) * 0.5 + bell(N(m), 0.9, 0.5) * 0.2, i * 0.05) for i, m in enumerate([60, 64, 67, 72, 76, 79, 84, 88])]),
    'sigh_chime': mix_at(1.8, [(bell(N(m), 1.5, 0.6) * 0.7, i * 0.25) for i, m in enumerate([79, 76, 72])]),
}
for name, x in fx.items():
    x = np.asarray(x, np.float64)
    x = np.concatenate([x * np.minimum(np.arange(len(x)) / 48, 1), np.zeros(int(0.05 * SR))])  # click-free start, short tail
    x = x / (np.abs(x).max() + 1e-9) * 0.5  # -6 dBFS peak
    sf.write(os.path.join(OUT, f'{name}.wav'), x.astype(np.float32), SR)
print(f'wrote {len(fx)} effects to {OUT}/')
