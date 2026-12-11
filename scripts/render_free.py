"""Free sample renderer: procedural art + Kokoro voice + synthesized music -> 1920x1080 30fps mp4 + srt.
Usage: python3 scripts/render_free.py <episode_dir> [--preview]
  --preview writes still frames only (one per shot) to <episode_dir>/frames/ without encoding video."""
import json, math, os, subprocess, sys, shutil
import numpy as np
import soundfile as sf
from PIL import Image, ImageDraw, ImageFont, ImageFilter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import free_art as A

FPS, W, H = 30, 1920, 1080
EP = sys.argv[1]
PREVIEW = '--preview' in sys.argv
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONT = os.path.join(ROOT, 'assets/fonts/Fredoka.ttf')
if not shutil.which('ffmpeg'):
    sys.exit('ffmpeg not found in PATH')
timing_p = os.path.join(EP, 'audio', 'timing.json')
if not os.path.exists(timing_p):
    sys.exit('run scripts/tts_kokoro.py first')
lines = json.load(open(timing_p))

# ---------- timeline ----------
LEAD, GAP, TAIL = 0.8, 0.9, 2.2
t = LEAD
for ln in lines:
    ln['start'] = t
    t += ln['dur'] + GAP
TOTAL = t + TAIL
shots = []
for ln in lines:
    if shots and shots[-1]['scene'] == ln['scene'] and ln['scene'] != 'chorus':
        shots[-1]['lines'].append(ln)
    else:
        shots.append({'scene': ln['scene'], 'lines': [ln]})
for i, sh in enumerate(shots):
    sh['t0'] = 0 if i == 0 else sh['lines'][0]['start'] - 0.35
for i, sh in enumerate(shots):
    sh['t1'] = shots[i + 1]['t0'] if i + 1 < len(shots) else TOTAL

# ---------- assets ----------
day = A.background('day', 1); A.burrow(day, 960, 930)
day_plain = A.background('day', 3)
night = A.background('twilight', 2)
SPR = {n: (getattr(A, n)(False), getattr(A, n)(True)) for n in ('mole', 'frog', 'bunny')}
BERRY = A.berry()


def font(sz):
    f = ImageFont.truetype(FONT, sz)
    f.set_variation_by_name('Bold')
    return f


def pill(text, sz=104, fg=(92, 58, 40), bg=(255, 249, 238, 235)):
    f = font(sz)
    l, tp, r, b = f.getbbox(text)
    pw, ph = r - l + 110, b - tp + 70
    img = Image.new('RGBA', (pw + 40, ph + 40), (0, 0, 0, 0))
    sh = Image.new('RGBA', img.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle([20, 28, pw + 20, ph + 28], ph // 2, fill=(70, 40, 20, 70))
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10)))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([20, 20, pw + 20, ph + 20], ph // 2, fill=bg)
    d.text((20 + 55 - l, 20 + 35 - tp), text, font=f, fill=fg)
    return img


CAP = {ln['id']: pill(ln['caption']) for ln in lines if ln['id'] != 'title'}
TITLE = pill('Little Mole Says Hello!', 120, fg=(255, 255, 255), bg=(232, 115, 94, 240))
COUNT = {k: pill(k, 150, fg=(255, 255, 255), bg=(90, 170, 80, 240)) for k in ('1', '2', '3')}


def ease(x):
    x = min(max(x, 0), 1)
    return 1 - (1 - x) ** 3


def blink(t, phase):
    return ((t + phase) % 3.3) < 0.13


def put(c, name, x, y, t, phase=0.0, scale=1.0, bob=10, tilt=2.0, crop_bottom=None):
    spr = SPR[name][1 if blink(t, phase) else 0]
    if scale != 1.0:
        spr = spr.resize((int(spr.width * scale), int(spr.height * scale)), Image.LANCZOS)
    ang = math.sin(t * 2 * math.pi * 0.55 + phase) * tilt
    spr = spr.rotate(ang, resample=Image.BICUBIC, expand=True)
    dy = math.sin(t * 2 * math.pi * 1.0 + phase) * bob
    px, py = int(x - spr.width / 2), int(y - spr.height + dy)
    if crop_bottom is not None and py + spr.height > crop_bottom:
        spr = spr.crop((0, 0, spr.width, max(1, int(crop_bottom - py))))
    A.drop_shadow(c, (x - spr.width * 0.38, y - 25, x + spr.width * 0.38, y + 25), 60) if crop_bottom is None else None
    c.alpha_composite(spr, (px, py))


def kenburns(bg, u, z0, z1, cx=0.5, cy=0.55):
    u = min(max(u, 0.0), 1.0)
    z = z0 + (z1 - z0) * u
    w, h = W / z, H / z
    x0 = min(max(cx * W - w / 2, 0), W - w); y0 = min(max(cy * H - h / 2, 0), H - h)
    return bg.resize((W, H), Image.BICUBIC, box=(x0, y0, x0 + w, y0 + h))


def scene_frame(sh, t):
    lt = t - sh['t0']; u = (t - sh['t0']) / max(sh['t1'] - sh['t0'], 1e-3)
    sc = sh['scene']
    if sc == 'title':
        c = kenburns(day, u, 1.0, 1.04)
        rise = ease(lt / 1.4)
        put(c, 'mole', 960, 930 - 330 * rise + 330, t, 0.3, crop_bottom=935, bob=6)
        a = ease((lt - 0.3) / 0.6)
        tt = TITLE.copy(); tt.putalpha(Image.eval(tt.getchannel('A'), lambda v: int(v * a)))
        c.alpha_composite(tt, (W // 2 - tt.width // 2, int(110 - 30 * (1 - a))))
    elif sc == 'mole_wake':
        c = kenburns(day, u, 1.10, 1.16, 0.5, 0.75)
        put(c, 'mole', 960, 1000, t, 0.0, scale=1.15, crop_bottom=1000, tilt=3)
    elif sc == 'chorus':
        c = kenburns(day_plain, u, 1.0, 1.05)
        A.soft_glow(c, (1600, 300), int(250 + 30 * math.sin(t * 4)), '#FFF2B0', 90)
        put(c, 'frog', 420, 1010, t, 1.1, bob=16)
        put(c, 'mole', 960, 1000, t, 0.0, bob=16)
        put(c, 'bunny', 1500, 1010, t, 2.0, scale=0.9, bob=16)
    elif sc == 'frog':
        c = kenburns(day_plain, u, 1.04, 1.0)
        l0 = sh['lines'][0]
        k = min(max((t - l0['start']) / max(l0['dur'], 0.1), 0), 1) * 3  # 3 hops during line 1
        n = min(int(k), 2) if k < 3 else 3
        frac = k - int(k) if k < 3 else 0
        x = 380 + 280 * (n + ease(frac)) if k < 3 else 380 + 280 * 3
        hop = math.sin(math.pi * frac) * 160 if k < 3 else 0
        put(c, 'mole', 1690, 1000, t, 0.4, scale=0.75, bob=8)
        put(c, 'frog', x, 1010 - hop, t, 1.1, bob=4)
        if 0 < k < 3.2:
            num = str(min(int(k) + 1, 3)); cp = COUNT[num]
            c.alpha_composite(cp, (int(x - cp.width / 2), 330))
    elif sc == 'bunny':
        c = kenburns(day_plain, u, 1.0, 1.05, 0.55)
        put(c, 'mole', 700, 1000, t, 0.0, bob=8)
        put(c, 'bunny', 1350, 1010, t, 2.0, bob=8)
        l1 = sh['lines'][-1]
        m = ease((t - l1['start']) / 1.5)
        bx = 1180 - 180 * m
        c.alpha_composite(BERRY, (int(bx - 75), int(880 - 60 * math.sin(math.pi * m))))
    else:  # goodbye
        c = kenburns(night, u, 1.06, 1.0)
        put(c, 'frog', 470, 1010, t, 1.1, bob=10, tilt=5)
        put(c, 'mole', 960, 1000, t, 0.0, bob=10, tilt=5)
        put(c, 'bunny', 1460, 1010, t, 2.0, scale=0.9, bob=10, tilt=5)
        layer = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(layer)
        rng = np.random.default_rng(7)
        for i in range(28):
            fx = rng.uniform(100, W - 100) + 40 * math.sin(t * 0.7 + i)
            fy = rng.uniform(450, 950) + 30 * math.cos(t * 0.9 + i * 1.3)
            a = int(140 + 115 * math.sin(t * 2.2 + i * 2.1))
            d.ellipse([fx - 9, fy - 9, fx + 9, fy + 9], fill=(255, 240, 150, max(a, 0)))
        c.alpha_composite(layer.filter(ImageFilter.GaussianBlur(4)))
        c.alpha_composite(layer)
        fade = ease((t - (TOTAL - 1.2)) / 1.2)
        if fade > 0:
            c = Image.blend(c, Image.new('RGBA', (W, H), (20, 20, 40, 255)), fade * 0.9)
    # caption for the active line
    for ln in sh['lines']:
        if ln['id'] in CAP and ln['start'] - 0.1 <= t < ln['start'] + ln['dur'] + GAP - 0.05:
            a = ease((t - ln['start'] + 0.1) / 0.35)
            cp = CAP[ln['id']]
            s = 0.85 + 0.15 * a
            cp2 = cp.resize((int(cp.width * s), int(cp.height * s)), Image.LANCZOS)
            cp2.putalpha(Image.eval(cp2.getchannel('A'), lambda v: int(v * a)))
            c.alpha_composite(cp2, (W // 2 - cp2.width // 2, 70 + (cp.height - cp2.height) // 2))
    return c


def frame_at(t):
    i = next(k for k, sh in enumerate(shots) if sh['t0'] <= t < sh['t1'] or k == len(shots) - 1)
    c = scene_frame(shots[i], t)
    XF = 0.5
    if i > 0 and t - shots[i]['t0'] < XF:
        prev = scene_frame(shots[i - 1], t)
        c = Image.blend(prev, c, ease((t - shots[i]['t0']) / XF))
    return c.convert('RGB')


os.makedirs(os.path.join(EP, 'frames'), exist_ok=True)
os.makedirs(os.path.join(EP, 'render'), exist_ok=True)
os.makedirs(os.path.join(EP, 'captions'), exist_ok=True)
if PREVIEW:
    for k, sh in enumerate(shots):
        tm = (sh['t0'] + sh['t1']) / 2
        frame_at(tm).save(os.path.join(EP, 'frames', f'preview_{k:02d}_{sh["scene"]}.jpg'), quality=88)
    print('preview frames written', len(shots), 'shots, total', round(TOTAL, 2), 's')
    sys.exit(0)

# ---------- audio ----------
SR = 24000
N = int(TOTAL * SR) + SR
voice = np.zeros(N, np.float32)
for ln in lines:
    a, sr = sf.read(ln['wav'], dtype='float32')
    assert sr == SR, sr
    s0 = int(ln['start'] * SR); voice[s0:s0 + len(a)] += a


def tone(f, dur, decay, partials=((1, 1), (3.9, 0.25), (9.2, 0.06))):
    tt = np.arange(int(dur * SR)) / SR
    env = np.exp(-tt / decay) * np.minimum(tt / 0.004, 1)
    return sum(a * np.sin(2 * np.pi * f * m * tt) * env ** (1 + m * 0.3) for m, a in partials).astype(np.float32)


music = np.zeros(N, np.float32)
BPM = 92; beat = 60 / BPM
note = lambda m: 440 * 2 ** ((m - 69) / 12)
prog = [(60, 64, 67), (55, 59, 62), (57, 60, 64), (53, 57, 60)]  # C G Am F
pattern = [0, 1, 2, 3, 2, 1, 0, 2]
bar = 0; tt0 = 0.0
while tt0 < TOTAL:
    ch = prog[bar % 4]
    tones = [ch[0] + 12, ch[1] + 12, ch[2] + 12, ch[0] + 24]
    for k, p in enumerate(pattern):
        s0 = int((tt0 + k * beat / 2) * SR)
        x = tone(note(tones[p]), 1.2, 0.35) * 0.22
        music[s0:s0 + len(x)] += x[:max(0, N - s0)]
    for m in ch:  # soft pad
        s0 = int(tt0 * SR); d = 4 * beat
        tt = np.arange(int(d * SR)) / SR
        env = np.sin(np.pi * tt / d) ** 2
        x = (np.sin(2 * np.pi * note(m - 12) * tt) * env * 0.05).astype(np.float32)
        music[s0:s0 + len(x)] += x[:max(0, N - s0)]
    tt0 += 4 * beat; bar += 1
# chimes on shot changes
for sh in shots[1:]:
    s0 = int(sh['t0'] * SR)
    x = (tone(1568, 1.5, 0.5, ((1, 1), (2.76, 0.3))) + tone(2093, 1.5, 0.45, ((1, 1),))) * 0.07
    music[s0:s0 + len(x)] += x[:max(0, N - s0)]
fade = np.ones(N, np.float32)
fi, fo = int(1.0 * SR), int(2.5 * SR); end = int(TOTAL * SR)
fade[:fi] = np.linspace(0, 1, fi); fade[end - fo:end] = np.linspace(1, 0, fo); fade[end:] = 0
music *= fade
rms = lambda x: np.sqrt(np.mean(x[np.abs(x) > 1e-4] ** 2)) if np.any(np.abs(x) > 1e-4) else 1
music *= (rms(voice) * 10 ** (-14 / 20)) / rms(music)  # music bed ~14 dB under voice
mix = (voice + music)[:int(TOTAL * SR)]
mix /= max(1.0, np.abs(mix).max() / 0.95)
wav = os.path.join(EP, 'audio', 'mix.wav'); sf.write(wav, mix, SR)

# ---------- srt ----------
def ts(x):
    h, r = divmod(x, 3600); m, s = divmod(r, 60)
    return f'{int(h):02d}:{int(m):02d}:{int(s):02d},{int((s % 1) * 1000):03d}'
with open(os.path.join(EP, 'captions', 'en.srt'), 'w') as f:
    for i, ln in enumerate(lines, 1):
        f.write(f"{i}\n{ts(ln['start'])} --> {ts(ln['start'] + ln['dur'] + 0.3)}\n{ln['text']}\n\n")

# ---------- video ----------
out = os.path.join(EP, 'render', 'sample_16x9.mp4')
cmd = ['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
       '-i', wav, '-af', 'loudnorm=I=-16:TP=-1.5:LRA=11', '-ar', '48000',
       '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k',
       '-movflags', '+faststart', '-shortest', out]
p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
nf = int(TOTAL * FPS)
for k in range(nf):
    p.stdin.write(frame_at(k / FPS).tobytes())
    if k % 150 == 0:
        print(f'frame {k}/{nf}', flush=True)
p.stdin.close(); p.wait()
print('wrote', out, round(TOTAL, 2), 's')
