"""Free procedural storybook art (no GPU, no API). Soft-shaded 'clay 3D' look with PIL + numpy.
Produces backgrounds and character sprites used by render_free.py."""
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

W, H = 1920, 1080
SS = 2  # supersampling for sprites


def hexc(h, a=255):
    h = h.lstrip('#')
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) + (a,)


def mix(c1, c2, t):
    return tuple(int(c1[i] + (c2[i] - c1[i]) * t) for i in range(3))


def vgrad(w, h, stops):
    """stops: list of (pos 0..1, hex)."""
    ys = np.linspace(0, 1, h)[:, None]
    out = np.zeros((h, w, 3), np.float32)
    cols = [(p, np.array(hexc(c)[:3], np.float32)) for p, c in stops]
    for (p0, c0), (p1, c1) in zip(cols, cols[1:]):
        m = (ys >= p0) & (ys <= p1)
        t = np.clip((ys - p0) / max(p1 - p0, 1e-6), 0, 1)
        seg = c0 + (c1 - c0) * t[..., None]
        out = np.where(m[..., None], np.broadcast_to(seg, (h, w, 3)), out)
    return Image.fromarray(out.astype(np.uint8), 'RGB').convert('RGBA')


def shaded_blob(size, base, light=None, dark=None, hl=(0.35, 0.3), shape='ellipse'):
    """Sphere-like shaded ellipse sprite (RGBA). size=(w,h) in px."""
    w, h = size
    b = np.array(hexc(base)[:3], np.float32)
    lt = np.array(hexc(light)[:3] if light else np.minimum(b * 1.28 + 20, 255), np.float32)
    dk = np.array(hexc(dark)[:3] if dark else b * 0.62, np.float32)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    nx, ny = xx / w, yy / h
    d = np.sqrt((nx - hl[0]) ** 2 + (ny - hl[1]) ** 2) / 0.85
    d = np.clip(d, 0, 1)
    col = np.where(d[..., None] < 0.45,
                   lt + (b - lt) * (d[..., None] / 0.45),
                   b + (dk - b) * ((d[..., None] - 0.45) / 0.55))
    img = Image.fromarray(np.clip(col, 0, 255).astype(np.uint8), 'RGB').convert('RGBA')
    mask = Image.new('L', (w, h), 0)
    ImageDraw.Draw(mask).ellipse([0, 0, w - 1, h - 1], fill=255)
    img.putalpha(mask)
    return img


def paste_blob(canvas, box, base, **kw):
    x0, y0, x1, y1 = [int(v) for v in box]
    blob = shaded_blob((x1 - x0, y1 - y0), base, **kw)
    canvas.alpha_composite(blob, (x0, y0))


def soft_glow(canvas, center, r, color, alpha=120, blur=None):
    layer = Image.new('RGBA', canvas.size, (0, 0, 0, 0))
    cx, cy = center
    ImageDraw.Draw(layer).ellipse([cx - r, cy - r, cx + r, cy + r], fill=hexc(color, alpha))
    layer = layer.filter(ImageFilter.GaussianBlur(blur or r * 0.6))
    canvas.alpha_composite(layer)


def drop_shadow(canvas, box, alpha=70):
    layer = Image.new('RGBA', canvas.size, (0, 0, 0, 0))
    ImageDraw.Draw(layer).ellipse(box, fill=(40, 60, 20, alpha))
    layer = layer.filter(ImageFilter.GaussianBlur(18))
    canvas.alpha_composite(layer)


# ---------------- backgrounds ----------------
def tree(c, x, base_y, s=1.0, tint='#5FA557'):
    tw, th = 70 * s, 260 * s
    paste_blob(c, (x - tw / 2, base_y - th, x + tw / 2, base_y + 10), '#8A5A3C', hl=(0.3, 0.4))
    for dx, dy, r in [(-90, -300, 120), (80, -310, 125), (0, -400, 150), (-40, -250, 110), (60, -240, 105)]:
        r *= s
        cx, cy = x + dx * s, base_y + dy * s
        paste_blob(c, (cx - r, cy - r, cx + r, cy + r), tint, hl=(0.35, 0.28))


def mushroom(c, x, y, s=1.0):
    paste_blob(c, (x - 18 * s, y - 50 * s, x + 18 * s, y), '#F6E9D6')
    paste_blob(c, (x - 48 * s, y - 85 * s, x + 48 * s, y - 35 * s), '#E8735E', hl=(0.35, 0.25))
    d = ImageDraw.Draw(c)
    for ox, oy in [(-20, -68), (12, -74), (25, -55)]:
        d.ellipse([x + (ox - 7) * s, y + (oy - 6) * s, x + (ox + 7) * s, y + (oy + 6) * s], fill=hexc('#FFF6EA'))


def flowers(c, rng, n, ybounds, colors=('#FFD3E0', '#FFF1A8', '#CDE7FF', '#FFFFFF')):
    d = ImageDraw.Draw(c)
    for _ in range(n):
        x = rng.uniform(0, W); y = rng.uniform(*ybounds); r = rng.uniform(5, 10)
        col = colors[rng.integers(len(colors))]
        for k in range(5):
            a = k * 2 * math.pi / 5
            px, py = x + math.cos(a) * r, y + math.sin(a) * r
            d.ellipse([px - r * 0.7, py - r * 0.7, px + r * 0.7, py + r * 0.7], fill=hexc(col))
        d.ellipse([x - r * 0.5, y - r * 0.5, x + r * 0.5, y + r * 0.5], fill=hexc('#FFC94D'))


def hills(c, y, amp, color, seed, step=0.004):
    pts = [(0, H)]
    for x in range(0, W + 20, 20):
        pts.append((x, y + amp * math.sin(x * step + seed) + amp * 0.5 * math.sin(x * step * 2.3 + seed * 2)))
    pts.append((W, H))
    layer = Image.new('RGBA', c.size, (0, 0, 0, 0))
    ImageDraw.Draw(layer).polygon(pts, fill=hexc(color))
    c.alpha_composite(layer)


def background(kind='day', seed=1):
    rng = np.random.default_rng(seed)
    if kind == 'day':
        c = vgrad(W, H, [(0, '#F9C98B'), (0.45, '#FFE9C4'), (1, '#FFF4DF')])
        soft_glow(c, (1600, 300), 230, '#FFE7A0', 170)
        paste_blob(c, (1520, 220, 1680, 380), '#FFD966', light='#FFF5C2', dark='#F7B84A')
        far, mid, near, grass = '#B9D98E', '#94C672', '#7DB862', '#6BAA52'
    else:  # twilight
        c = vgrad(W, H, [(0, '#2E3F72'), (0.5, '#8C6FA8'), (0.8, '#F2A97B'), (1, '#F7C99A')])
        paste_blob(c, (1420, 140, 1540, 260), '#FFF3C8', light='#FFFFFF', dark='#F1DCA0')
        soft_glow(c, (1480, 200), 160, '#FFF3C8', 90)
        d = ImageDraw.Draw(c)
        for _ in range(60):
            x, y = rng.uniform(0, W), rng.uniform(0, 380); r = rng.uniform(1.5, 3.5)
            d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 250, 220, 220))
        far, mid, near, grass = '#6F8A78', '#5E8466', '#4F7A56', '#467149'
    hills(c, 600, 35, far, 0.5)
    for x in (120, 420, 1650, 1850):
        tree(c, x, 700, 0.75, tint=far if kind != 'day' else '#7FB866')
    hills(c, 700, 25, mid, 2.0, 0.003)
    for x, s in ((-20, 1.3), (1960, 1.35)):
        tree(c, x, 880, s, tint=mid if kind != 'day' else '#5FA557')
    hills(c, 800, 18, near, 4.0, 0.0025)
    hills(c, 900, 10, grass, 1.0, 0.002)
    # moss texture
    d = ImageDraw.Draw(c)
    for _ in range(900):
        x, y = rng.uniform(0, W), rng.uniform(800, H); r = rng.uniform(2, 6)
        col = mix(hexc(grass), (255, 255, 200), rng.uniform(0.05, 0.25)) + (160,)
        d.ellipse([x - r, y - r * 0.7, x + r, y + r * 0.7], fill=col)
    flowers(c, rng, 45, (820, 1060))
    mushroom(c, 260, 990, 1.0); mushroom(c, 330, 1010, 0.7); mushroom(c, 1700, 1000, 0.9)
    # sun-dapple / vignette
    vig = Image.new('L', (W, H), 0)
    ImageDraw.Draw(vig).ellipse([-300, -250, W + 300, H + 250], fill=255)
    vig = vig.filter(ImageFilter.GaussianBlur(160))
    dark = Image.new('RGBA', (W, H), (60, 40, 20, 0))
    dark.putalpha(Image.eval(vig, lambda v: int((255 - v) * 0.18)))
    c.alpha_composite(dark)
    return c


def burrow(c, x, y):
    paste_blob(c, (x - 230, y - 120, x + 230, y + 60), '#9A7350', hl=(0.4, 0.2))
    paste_blob(c, (x - 140, y - 70, x + 140, y + 30), '#4A3020', light='#5C3D28', dark='#2E1D12', hl=(0.5, 0.8))


# ---------------- characters ----------------
def eyes(d, cx, cy, r, gap, blink=False, s=1):
    for sx in (-1, 1):
        ex = cx + sx * gap
        if blink:
            d.arc([ex - r, cy - r * 0.6, ex + r, cy + r * 0.8], 200, 340, fill=(40, 30, 30, 255), width=int(7 * s))
        else:
            d.ellipse([ex - r, cy - r * 1.15, ex + r, cy + r * 1.15], fill=(255, 255, 255, 255))
            pr = r * 0.72
            d.ellipse([ex - pr, cy - pr * 1.1 + r * 0.1, ex + pr, cy + pr * 1.1 + r * 0.1], fill=(35, 28, 30, 255))
            hr = r * 0.3
            d.ellipse([ex - pr * 0.45 - hr, cy - pr * 0.55 - hr, ex - pr * 0.45 + hr, cy - pr * 0.55 + hr], fill=(255, 255, 255, 255))


def cheeks(c, cx, cy, gap, r):
    layer = Image.new('RGBA', c.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    for sx in (-1, 1):
        d.ellipse([cx + sx * gap - r, cy - r * 0.6, cx + sx * gap + r, cy + r * 0.6], fill=(255, 130, 155, 170))
    c.alpha_composite(layer.filter(ImageFilter.GaussianBlur(r * 0.4)))


def smile(d, cx, cy, w, s=1):
    d.arc([cx - w, cy - w * 0.7, cx + w, cy + w * 0.7], 20, 160, fill=(70, 35, 35, 255), width=int(8 * s))


def mole(blink=False):
    s = SS; w, h = 520 * s, 560 * s
    c = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    paste_blob(c, (60 * s, 120 * s, 460 * s, 540 * s), '#8C6B57', light='#B08F79', dark='#5E4535')
    paste_blob(c, (150 * s, 300 * s, 370 * s, 520 * s), '#D8B89C')
    for x in (125, 335):  # little digging paws in front
        paste_blob(c, (x * s, 470 * s, (x + 60) * s, 525 * s), '#F2A7B6', light='#FFD0DA')
    for x in (95, 365):  # tiny round ears
        paste_blob(c, (x * s, 140 * s, (x + 60) * s, 195 * s), '#7A5B49')
    d = ImageDraw.Draw(c)
    eyes(d, 260 * s, 240 * s, 30 * s, 62 * s, blink, s)
    cheeks(c, 260 * s, 300 * s, 120 * s, 32 * s)
    paste_blob(c, (205 * s, 265 * s, 315 * s, 335 * s), '#F48FA8', light='#FFC6D3')
    smile(ImageDraw.Draw(c), 260 * s, 345 * s, 40 * s, s)
    return c.resize((w // s, h // s), Image.LANCZOS)


def frog(blink=False):
    s = SS; w, h = 520 * s, 460 * s
    c = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    paste_blob(c, (50 * s, 140 * s, 470 * s, 450 * s), '#7CC86B', light='#B4E89A', dark='#4E9445')
    paste_blob(c, (150 * s, 270 * s, 370 * s, 440 * s), '#D7EFA8')
    for x in (95, 285):
        paste_blob(c, (x * s, 40 * s, (x + 140) * s, 190 * s), '#7CC86B', light='#B4E89A', dark='#4E9445')
    d = ImageDraw.Draw(c)
    for cx in (165, 355):
        if blink:
            d.arc([(cx - 40) * s, 90 * s, (cx + 40) * s, 150 * s], 200, 340, fill=(40, 30, 30, 255), width=7 * s)
        else:
            d.ellipse([(cx - 46) * s, 70 * s, (cx + 46) * s, 165 * s], fill=(255, 255, 255, 255))
            d.ellipse([(cx - 30) * s, 90 * s, (cx + 30) * s, 158 * s], fill=(35, 28, 30, 255))
            d.ellipse([(cx - 22) * s, 96 * s, (cx - 6) * s, 112 * s], fill=(255, 255, 255, 255))
    cheeks(c, 260 * s, 250 * s, 140 * s, 30 * s)
    d = ImageDraw.Draw(c)
    d.arc([150 * s, 160 * s, 370 * s, 290 * s], 25, 155, fill=(60, 40, 40, 255), width=8 * s)
    return c.resize((w // s, h // s), Image.LANCZOS)


def bunny(blink=False):
    s = SS; w, h = 480 * s, 680 * s
    c = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    for x in (120, 260):
        paste_blob(c, (x * s, 10 * s, (x + 100) * s, 300 * s), '#F4EEE8', light='#FFFFFF', dark='#CFC4BA')
        paste_blob(c, ((x + 25) * s, 50 * s, (x + 75) * s, 260 * s), '#F7B8C6')
    paste_blob(c, (40 * s, 330 * s, 440 * s, 670 * s), '#F4EEE8', light='#FFFFFF', dark='#CBBFB4')
    paste_blob(c, (80 * s, 200 * s, 400 * s, 480 * s), '#F4EEE8', light='#FFFFFF', dark='#CBBFB4')
    d = ImageDraw.Draw(c)
    eyes(d, 240 * s, 320 * s, 28 * s, 60 * s, blink, s)
    cheeks(c, 240 * s, 375 * s, 110 * s, 30 * s)
    paste_blob(c, (215 * s, 360 * s, 265 * s, 395 * s), '#F48FA8')
    smile(ImageDraw.Draw(c), 240 * s, 405 * s, 28 * s, s)
    return c.resize((w // s, h // s), Image.LANCZOS)


def berry():
    s = SS; w = 150 * s
    c = Image.new('RGBA', (w, w), (0, 0, 0, 0))
    paste_blob(c, (15 * s, 30 * s, 135 * s, 145 * s), '#E64B5D', light='#FF9AA6', dark='#A8283A')
    paste_blob(c, (55 * s, 5 * s, 115 * s, 45 * s), '#6DBE5A')
    return c.resize((w // s, w // s), Image.LANCZOS)
