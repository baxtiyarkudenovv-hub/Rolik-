#!/usr/bin/env python3
"""«ANA DEGEN BIR SÓZ» — 60 sekundlıq animatik (1920x1080, 24 fps).

Character sheet (ref/ref_B_character_sheet.png) tiykarında: kamera háreketleri,
kún/tún/tań reń gradaciyası, overley-animaciyalar (sharlar, qutı, alma, kitap,
ay, quyash nurı, júrekler), qaraqalpaq subtitrleri, protsedural muzıka hám SFX.

Isletiw:  python3 src/animatik.py   (ana_tili/ papkasınan)
"""
import math, os, random, subprocess, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W, H, FPS, DUR = 1920, 1080, 24, 60.0
SR = 44100
OUT_DIR = os.path.join(ROOT, "video")
BUILD = os.path.join(ROOT, "src", "build")
os.makedirs(OUT_DIR, exist_ok=True)
os.makedirs(BUILD, exist_ok=True)

FONT_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_R = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FONT_SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
BURGUNDY = (122, 31, 43)
CREAM = (246, 238, 228)
GOLD = (255, 205, 110)

# ---------------------------------------------------------------- source
SRC = Image.open(os.path.join(ROOT, "ref", "ref_B_character_sheet.png")).convert("RGB")
ORNAMENT = SRC.crop((905, 272, 1058, 418))
MINI_BEAR = SRC.crop((1080, 618, 1188, 745))


def _clean_sheet(img):
    """Character sheet-tiń oń jaǵındaǵı paneller (CU, oyıw, palitra, turnaround) -> fon."""
    a = np.asarray(img).astype(np.float32)
    h, w = a.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w]
    bg = np.array([238, 231, 226], np.float32) - (yy[..., None] / h) * np.array([6, 8, 8], np.float32)
    edge = np.where(yy < 432, 868, np.where(yy < 792, 975, 1062))
    m = np.clip((xx - edge) / 14.0, 0, 1)[..., None]
    return Image.fromarray((a * (1 - m) + bg * m).astype(np.uint8))


SRC = _clean_sheet(SRC)
UP = 2
SRC_UP = SRC.resize((SRC.width * UP, SRC.height * UP), Image.LANCZOS)
SRC_UP = SRC_UP.filter(ImageFilter.UnsharpMask(radius=2, percent=60, threshold=2))


def ease(x):
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)


def lerp(a, b, t):
    return a + (b - a) * t


def font(path, size, _c={}):
    size = max(2, int(size))
    k = (path, size)
    if k not in _c:
        _c[k] = ImageFont.truetype(path, size)
    return _c[k]


# ---------------------------------------------------------------- shots
# crop = (x, y, w) in source pixels, 16:9 (h = w*9/16)
WIDE = (0, 0, 1070)
SHOTS = [
    # id, t0, t1, crop_start, crop_end, grade
    ("1A", 0.0, 4.0, (0, 0, 1070), (40, 20, 1000), "day"),
    ("1B", 4.0, 7.0, (300, 420, 520), (340, 450, 440), "day"),
    ("1C", 7.0, 10.0, (90, 50, 400), (110, 70, 360), "day"),
    ("2A", 10.0, 13.0, (0, 250, 760), (0, 240, 720), "day"),
    ("2B", 13.0, 17.0, (330, 470, 450), (330, 430, 450), "day"),
    ("2C", 17.0, 20.0, (0, 250, 760), (0, 250, 760), "day"),
    ("3A", 20.0, 24.0, (0, 200, 860), (20, 240, 780), "day"),
    ("3B", 24.0, 28.0, (20, 240, 780), (60, 250, 740), "day"),
    ("3C", 28.0, 30.0, (0, 250, 760), (10, 255, 740), "day"),
    ("4A", 30.0, 33.0, (60, 40, 980), (120, 80, 900), "night"),
    ("4B", 33.0, 37.0, (300, 40, 800), (330, 60, 740), "night"),
    ("4C", 37.0, 40.0, (380, 480, 360), (410, 515, 290), "night"),
    ("5A", 40.0, 43.0, (0, 0, 1070), (60, 40, 960), "morning"),
    ("5B", 43.0, 46.0, (320, 440, 470), (330, 450, 450), "morning"),
    ("5C", 46.0, 50.0, (40, 40, 480), (80, 60, 420), "morning"),
    ("6A", 50.0, 53.0, (330, 450, 450), (340, 460, 430), "morning"),
    ("6B", 53.0, 56.6, (220, 130, 680), (0, 0, 1070), "morning"),
]

SUBS = [
    (1.2, 3.8, "Ana", "Qayırlı tań, janım balam!"),
    (5.0, 6.6, "Ayıw", "Hello!"),
    (7.4, 9.8, "Qız", "Sen ne deyseń?"),
    (10.3, 12.8, "Qız", "Alma jeyseń be?"),
    (20.4, 22.0, "Qız", "Quyash!"),
    (22.0, 23.8, "Ayıw", "Quyash!"),
    (24.2, 25.0, "Qız", "Gúl!"),
    (25.0, 26.0, "Ayıw", "Gúl!"),
    (26.0, 26.8, "Qız", "Gúbelek!"),
    (26.8, 28.2, "Ayıw", "Gú… gúbe… Gúbelek!"),
    (34.0, 36.8, "Ana", "Janım balam, jaqsı jat!"),
    (43.3, 45.9, "Ayıw", "Qayırlı tań, janım balam!"),
    (46.6, 49.8, "Qız", "Sen meniń tilimde sóylep atırsań!"),
    (50.3, 52.9, "Ayıw", "Sebebi bul seniń ana tiliń!"),
    (53.2, 56.6, "Diktor", "Ana tili — ananıń mehriban sózinen baslanadı!"),
]
SPEAKER_COL = {"Ana": (255, 170, 170), "Ayıw": (255, 205, 120), "Qız": (170, 215, 255), "Diktor": (220, 220, 220)}


def shot_at(t):
    for s in SHOTS:
        if s[1] <= t < s[2]:
            return s
    return None


def crop_at(s, t):
    _, t0, t1, a, b, _ = s
    u = ease((t - t0) / (t1 - t0))
    return tuple(lerp(a[i], b[i], u) for i in range(3))


class Cam:
    def __init__(self, crop):
        self.x, self.y, self.w = crop
        self.s = W / self.w

    def p(self, sx, sy):
        return ((sx - self.x) * self.s, (sy - self.y) * self.s)

    def len(self, v):
        return v * self.s


def render_base(crop):
    x, y, w = crop
    h = w * 9 / 16
    k = UP
    # affine: output (u,v) -> source (x + u*w/W, y + v*h/H) in upscaled coords
    a = w * k / W
    return SRC_UP.transform((W, H), Image.AFFINE, (a, 0, x * k, 0, a, y * k), resample=Image.BICUBIC)


YY, XX = np.mgrid[0:H, 0:W].astype(np.float32)
VIG = 1 - 0.55 * (((XX - W / 2) / (W * 0.62)) ** 2 + ((YY - H / 2) / (H * 0.62)) ** 2)
VIG = np.clip(VIG, 0.25, 1)[..., None]
MORN_GLOW = np.clip(1 - np.hypot(XX - 0, YY + 200) / 1900, 0, 1)[..., None] ** 1.6
NIGHT_BEAM = np.clip(1 - np.abs((XX * 0.55 + YY) - 620) / 380, 0, 1)[..., None] * np.clip(1 - XX / 1700, 0, 1)[..., None]


def grade(img, kind):
    a = np.asarray(img).astype(np.float32) / 255.0
    if kind == "day":
        a = a * np.array([1.03, 1.0, 0.95])
        a = a * (0.85 + 0.15 * VIG)
    elif kind == "night":
        lum = a.mean(axis=2, keepdims=True)
        a = (0.35 * a + 0.65 * lum) * np.array([0.42, 0.52, 0.85])
        a = a * VIG + NIGHT_BEAM * np.array([0.10, 0.13, 0.22])
    elif kind == "morning":
        a = a * np.array([1.08, 0.99, 0.86])
        a = a + MORN_GLOW * np.array([0.42, 0.28, 0.08])
        a = a * (0.8 + 0.2 * VIG)
    return np.clip(a * 255, 0, 255).astype(np.uint8)


# ---------------------------------------------------------------- drawing helpers
def balloon(d, x, y, r, col, tilt=0.0):
    d.line([(x, y + r * 1.15), (x + math.sin(tilt) * 30, y + r * 3.6)], fill=(250, 250, 250, 200), width=3)
    d.ellipse([x - r, y - r * 1.15, x + r, y + r * 1.15], fill=col + (235,))
    d.polygon([(x - 10, y + r * 1.2), (x + 10, y + r * 1.2), (x, y + r * 1.05)], fill=col + (235,))
    d.ellipse([x - r * 0.55, y - r * 0.85, x - r * 0.15, y - r * 0.3], fill=(255, 255, 255, 110))


def apple(d, x, y, r, rot=0.0):
    d.ellipse([x - r, y - r * 0.92, x + r, y + r * 0.92], fill=(205, 28, 36, 255))
    d.ellipse([x - r * 0.95, y - r * 0.8, x - r * 0.05, y + r * 0.7], fill=(220, 40, 45, 255))
    d.ellipse([x - r * 0.6, y - r * 0.6, x - r * 0.25, y - r * 0.2], fill=(255, 255, 255, 150))
    sx, sy = x + math.sin(rot) * r * 0.9, y - math.cos(rot) * r * 0.9
    ex, ey = x + math.sin(rot) * r * 1.35, y - math.cos(rot) * r * 1.35
    d.line([(sx, sy), (ex, ey)], fill=(90, 55, 25, 255), width=max(3, int(r * 0.12)))
    lx, ly = ex + math.cos(rot) * r * 0.35, ey + math.sin(rot) * r * 0.35
    d.ellipse([lx - r * 0.3, ly - r * 0.15, lx + r * 0.3, ly + r * 0.15], fill=(70, 160, 60, 255))


def star(d, x, y, r, col, a=255, rot=0.0):
    pts = []
    for i in range(10):
        rr = r if i % 2 == 0 else r * 0.42
        ang = rot + i * math.pi / 5 - math.pi / 2
        pts.append((x + rr * math.cos(ang), y + rr * math.sin(ang)))
    d.polygon(pts, fill=col + (int(a),))


def heart(d, x, y, r, col, a=255):
    d.ellipse([x - r, y - r * 0.6, x, y + r * 0.35], fill=col + (int(a),))
    d.ellipse([x, y - r * 0.6, x + r, y + r * 0.35], fill=col + (int(a),))
    d.polygon([(x - r * 0.97, y), (x + r * 0.97, y), (x, y + r * 1.1)], fill=col + (int(a),))


def sparkle(d, x, y, r, a=255, col=(255, 240, 190)):
    d.polygon([(x, y - r), (x + r * 0.18, y - r * 0.18), (x + r, y), (x + r * 0.18, y + r * 0.18),
               (x, y + r), (x - r * 0.18, y + r * 0.18), (x - r, y), (x - r * 0.18, y - r * 0.18)],
              fill=col + (int(a),))


def outlined_text(d, xy, text, fnt, fill, outline=(40, 20, 20), ow=4, anchor="mm"):
    d.text(xy, text, font=fnt, fill=fill, anchor=anchor, stroke_width=ow, stroke_fill=outline)


def gift_box(d, cx, top, w, h, lid_dy=0.0, lid_rot=0.0, body=True):
    if body:
        d.rounded_rectangle([cx - w / 2, top, cx + w / 2, top + h], 14, fill=(240, 228, 210, 255), outline=(200, 180, 160, 255), width=4)
        d.rectangle([cx - w * 0.06, top, cx + w * 0.06, top + h], fill=BURGUNDY + (255,))
        # ornament dots
        for i in range(5):
            px = cx - w * 0.38 + i * w * 0.19
            if abs(px - cx) > w * 0.1:
                d.regular_polygon((px, top + h * 0.5, w * 0.05), 4, rotation=45, fill=(40, 30, 30, 255))
    # lid
    lw, lh = w * 1.08, h * 0.22
    ly = top - lh + lid_dy
    pts = [(-lw / 2, 0), (lw / 2, 0), (lw / 2, lh), (-lw / 2, lh)]
    ca, sa = math.cos(lid_rot), math.sin(lid_rot)
    pts = [(cx + px * ca - py * sa, ly + px * sa + py * ca) for px, py in pts]
    d.polygon(pts, fill=(246, 236, 220, 255), outline=(200, 180, 160, 255))
    bx, by = cx, ly - 4
    d.ellipse([bx - 60, by - 30, bx - 4, by + 8], fill=BURGUNDY + (255,))
    d.ellipse([bx + 4, by - 30, bx + 60, by + 8], fill=BURGUNDY + (255,))
    d.ellipse([bx - 14, by - 16, bx + 14, by + 10], fill=(150, 40, 55, 255))


def book(d, cx, cy, w, h, word, icon, t_in):
    pop = ease(t_in / 0.35)
    sc = 0.7 + 0.3 * pop
    w2, h2 = w * sc, h * sc
    d.rounded_rectangle([cx - w2 / 2 - 14, cy - h2 / 2 - 10, cx + w2 / 2 + 14, cy + h2 / 2 + 18], 22, fill=BURGUNDY + (255,))
    d.rounded_rectangle([cx - w2 / 2, cy - h2 / 2, cx - 3, cy + h2 / 2], 14, fill=(252, 247, 236, 255))
    d.rounded_rectangle([cx + 3, cy - h2 / 2, cx + w2 / 2, cy + h2 / 2], 14, fill=(252, 247, 236, 255))
    ix, iy, r = cx - w2 / 4, cy, h2 * 0.3
    if icon == "sun":
        for i in range(12):
            a = i * math.pi / 6 + t_in * 0.6
            d.line([(ix + math.cos(a) * r * 1.15, iy + math.sin(a) * r * 1.15),
                    (ix + math.cos(a) * r * 1.55, iy + math.sin(a) * r * 1.55)], fill=(255, 170, 30, 255), width=8)
        d.ellipse([ix - r, iy - r, ix + r, iy + r], fill=(255, 200, 40, 255))
        d.arc([ix - r * 0.5, iy - r * 0.2, ix + r * 0.5, iy + r * 0.55], 20, 160, fill=(150, 80, 20, 255), width=6)
        d.ellipse([ix - r * 0.4, iy - r * 0.35, ix - r * 0.2, iy - r * 0.1], fill=(150, 80, 20, 255))
        d.ellipse([ix + r * 0.2, iy - r * 0.35, ix + r * 0.4, iy - r * 0.1], fill=(150, 80, 20, 255))
    elif icon == "flower":
        d.line([(ix, iy), (ix, iy + r * 1.5)], fill=(70, 150, 60, 255), width=10)
        d.ellipse([ix + 5, iy + r * 0.8, ix + r * 0.8, iy + r * 1.15], fill=(80, 170, 70, 255))
        for i in range(6):
            a = i * math.pi / 3 + t_in * 0.3
            px, py = ix + math.cos(a) * r * 0.62, iy - r * 0.2 + math.sin(a) * r * 0.62
            d.ellipse([px - r * 0.45, py - r * 0.45, px + r * 0.45, py + r * 0.45], fill=(235, 90, 140, 255))
        d.ellipse([ix - r * 0.38, iy - r * 0.58, ix + r * 0.38, iy + r * 0.18], fill=(255, 205, 60, 255))
    elif icon == "butterfly":
        flap = 0.55 + 0.45 * abs(math.sin(t_in * 9))
        for sgn in (-1, 1):
            d.ellipse([ix + sgn * r * 0.05 - (r * 1.1 * flap if sgn < 0 else 0), iy - r * 1.0,
                       ix + sgn * r * 0.05 + (r * 1.1 * flap if sgn > 0 else 0), iy + r * 0.05], fill=(90, 150, 235, 255))
            d.ellipse([ix - (r * 0.8 * flap if sgn < 0 else 0), iy - r * 0.05,
                       ix + (r * 0.8 * flap if sgn > 0 else 0), iy + r * 0.75], fill=(245, 150, 60, 255))
        d.rounded_rectangle([ix - r * 0.1, iy - r * 0.9, ix + r * 0.1, iy + r * 0.7], 8, fill=(60, 40, 30, 255))
        d.line([(ix, iy - r * 0.85), (ix - r * 0.35, iy - r * 1.3)], fill=(60, 40, 30, 255), width=4)
        d.line([(ix, iy - r * 0.85), (ix + r * 0.35, iy - r * 1.3)], fill=(60, 40, 30, 255), width=4)
    fs = int(h2 * 0.2)
    fnt = font(FONT_B, fs)
    while d.textlength(word, font=fnt) > w2 * 0.46 and fs > 20:
        fs -= 4
        fnt = font(FONT_B, fs)
    d.text((cx + w2 / 4, cy), word, font=fnt, fill=BURGUNDY + (255,), anchor="mm")


# ---------------------------------------------------------------- overlays per shot
rng = random.Random(7)
BALLOONS = [(rng.uniform(60, 1860), rng.uniform(0, 1), rng.uniform(55, 85),
             rng.choice([BURGUNDY, (245, 232, 210), (230, 185, 90), (200, 70, 80), (250, 245, 240)]),
             rng.uniform(0, 6.28)) for _ in range(14)]
STARS = [(rng.uniform(0, W), rng.uniform(0, H * 0.45), rng.uniform(2, 5), rng.uniform(0, 6.28)) for _ in range(70)]
CONFETTI = [(rng.uniform(-1, 1), rng.uniform(-1.4, -0.4), rng.choice([BURGUNDY, GOLD, (90, 150, 235), (235, 90, 140)]), rng.uniform(0, 6)) for _ in range(60)]
PARTICLES = [(rng.uniform(0, 1), rng.uniform(-1, 1), rng.uniform(0, 1)) for _ in range(45)]


def overlays(t, s, cam, d):
    sid = s[0]
    lt = t - s[1]
    # balloons in scene 1
    if sid in ("1A", "1C"):
        for (bx, ph, r, col, sw) in BALLOONS:
            y = 120 + ((ph * 600 - lt * 22) % 600) - 160 if sid == "1A" else 60 + (ph * 300 - lt * 15) % 300 - 80
            x = bx + math.sin(t * 0.9 + sw) * 18
            rr = r * (1.0 if sid == "1A" else 1.5)
            if sid == "1C" and 330 < x < 1600:
                continue
            balloon(d, x, y, rr, col, math.sin(t + sw) * 0.3)
    if sid == "1A":
        # gift box hides the bear until it is opened
        cx, cy = cam.p(525, 760)
        gift_box(d, cx, cy - cam.len(140), cam.len(420), cam.len(430))
    if sid == "1B":
        cx, top = cam.p(510, 650)
        bw = cam.len(470)
        u = ease((lt - 0.25) / 0.6)
        if lt < 2.2:
            slide = ease((lt - 1.1) / 1.0) * cam.len(500)
            d.rounded_rectangle([cx - bw / 2, top + slide, cx + bw / 2, top + slide + cam.len(400)], 14,
                                fill=(240, 228, 210, 255), outline=(200, 180, 160, 255), width=4)
            d.rectangle([cx - bw * 0.06, top + slide, cx + bw * 0.06, top + slide + cam.len(400)], fill=BURGUNDY + (255,))
        if lt < 1.5:
            gift_box(d, cx - u * 700, top - cam.len(330) - u * 500, bw, cam.len(400), 0, -u * 1.2, body=False)
            if lt < 0.25:
                d.rectangle([cx - bw / 2, top - cam.len(330), cx + bw / 2, top], fill=(240, 228, 210, 255))
        if 0.3 < lt < 2.0:
            for i in range(14):
                a = i * 2.4
                rr = 120 + (lt - 0.3) * 420
                sparkle(d, cx + math.cos(a) * rr, top - 150 + math.sin(a) * rr * 0.6, 26, 255 * (1 - (lt - 0.3) / 1.7))
    if sid == "1C" and lt > 0.5:
        for i, (ox, oy) in enumerate([(1350, 200), (1480, 300), (1240, 330)]):
            p = ease((lt - 0.5 - i * 0.2) / 0.3)
            if p > 0:
                outlined_text(d, (ox, oy + math.sin(t * 5 + i) * 8), "?", font(FONT_B, int(110 * p)), (255, 255, 255), ow=6)
    # apple
    if sid == "2A":
        x, y = cam.p(85, 470)
        apple(d, x, y + math.sin(t * 4) * 5, cam.len(26), math.sin(t * 3) * 0.2)
    if sid == "2B":
        head = cam.p(500, 465)
        if lt < 0.4:
            pass
        elif lt < 1.3:
            u = ease((lt - 0.4) / 0.9)
            st = cam.p(340, 640)
            x = lerp(st[0], head[0], u)
            y = lerp(st[1], head[1], u) - math.sin(u * math.pi) * 260
            apple(d, x, y, cam.len(30), u * 6)
        else:
            sq = 1 + 0.15 * math.exp(-(lt - 1.3) * 6) * math.sin((lt - 1.3) * 30)
            apple(d, head[0], head[1] - cam.len(22) * sq, cam.len(30))
        if lt > 2.0:
            for i in range(3):
                p = ease((lt - 2.0 - i * 0.25) / 0.3)
                star(d, head[0] + 260 + i * 90, head[1] + 40 - i * 60, 34 * p, GOLD, 255, t)
    if sid == "2C":
        head = cam.p(500, 465)
        if lt < 0.7:
            wob = math.sin(lt * 25) * 0.25 * (lt / 0.7)
            apple(d, head[0] + wob * 40, head[1] - cam.len(22), cam.len(30), wob)
        elif lt < 1.9:
            u = (lt - 0.7) / 1.2
            x = head[0] + u * 380
            y = head[1] - cam.len(22) + (u ** 2) * 700
            apple(d, x, y, cam.len(30), u * 14)
        if lt > 1.5:
            p = ease((lt - 1.5) / 0.3)
            for i, (ox, oy) in enumerate([(head[0] - 40, head[1] - 140), (head[0] + 60, head[1] - 200)]):
                outlined_text(d, (ox, oy + math.sin(t * 6 + i) * 6), "?", font(FONT_B, int(100 * p)), (255, 255, 255), ow=6)
        if lt > 1.2:
            p = ease((lt - 1.2) / 0.3)
            for i, word in enumerate(["Ha", "-ha", "-ha!"]):
                outlined_text(d, (240 + i * 120, 120 + math.sin(t * 10 + i) * 10), word,
                              font(FONT_B, int(64 * p)), (255, 225, 120), outline=BURGUNDY, ow=5)
    # book lesson
    if sid in ("3A", "3B"):
        if sid == "3A":
            word, icon, ti = "QUYASH", "sun", lt
        elif lt < 2.0:
            word, icon, ti = "GÚL", "flower", lt
        else:
            word, icon, ti = "GÚBELEK", "butterfly", lt - 2.0
        book(d, W / 2 + 120, H - 300, 760, 360, word, icon, ti)
        if sid == "3B" and 2.6 < lt < 3.4:
            bx, by = cam.p(560, 470)
            for i in range(3):
                d.ellipse([bx + i * 50, by - 60 - i * 25, bx + i * 50 + 24, by - 20 - i * 25], fill=(140, 200, 255, 230))
        if sid == "3B" and lt > 3.4:
            bx, by = cam.p(560, 470)
            star(d, bx + 120, by - 60, 60 * ease((lt - 3.4) / 0.25), GOLD, 255, t * 2)
    if sid == "3C":
        for (vx, vy, col, ph) in CONFETTI:
            x = W / 2 + vx * 900 * lt
            y = H * 0.55 + vy * 700 * lt + 600 * lt * lt
            d.rectangle([x - 9, y - 5, x + 9, y + 5], fill=col + (255,))
        for i in range(6):
            star(d, 300 + i * 260, 160 + 50 * math.sin(i + t * 4), 36 * ease(lt / 0.3), GOLD, 255, t * 3 + i)
    # night
    if s[5] == "night":
        for (sx, sy, r, ph) in STARS:
            a = 120 + 120 * math.sin(t * 3 + ph)
            sparkle(d, sx, sy, r * 2.2, a, (220, 230, 255))
        if sid in ("4A", "4B"):
            mx, my = 200, 150
            for k in range(6, 0, -1):
                d.ellipse([mx - 70 - k * 18, my - 70 - k * 18, mx + 70 + k * 18, my + 70 + k * 18], fill=(200, 215, 255, 10))
            d.ellipse([mx - 70, my - 70, mx + 70, my + 70], fill=(245, 245, 230, 255))
            d.ellipse([mx - 35, my - 85, mx + 105, my + 55], fill=(30, 40, 80, 0))
        if sid == "4A":
            for i in range(3):
                ph = (lt * 0.6 + i / 3) % 1
                outlined_text(d, (560 + ph * 160 + i * 20, 330 - ph * 220), "z",
                              font(FONT_B, int(40 + ph * 50)), (230, 235, 255), outline=(40, 50, 90), ow=3)
        if sid == "4B" and lt > 1.2:
            p = ease((lt - 1.2) / 0.6)
            heart(d, 1180, 250 - lt * 12, 46 * p, (255, 150, 170), 210 * p)
        if sid == "4C":
            for (u0, off, sp) in PARTICLES:
                u = ((lt - 0.2) * (0.35 + sp * 0.3) + u0 * 0.4)
                if 0 < u < 1:
                    x = lerp(-50, W * 0.48, u)
                    y = H * 0.45 + off * 220 * (1 - u) + math.sin(u * 9 + off * 5) * 40
                    sparkle(d, x, y, 10 + 8 * sp, 255 * math.sin(u * math.pi), GOLD)
            if lt > 0.4:
                p = min(1, (lt - 0.4) / 0.6) * (1 - max(0, (lt - 2.4) / 0.5))
                outlined_text(d, (lerp(420, 760, ease(lt / 3)), 300), "janım balam…",
                              font(FONT_SERIF, 70), (255, 215, 130, int(255 * max(0, p))), outline=(60, 40, 10), ow=2)
    # morning
    if s[5] == "morning":
        for i in range(7):
            a = 0.35 + i * 0.13
            alpha = 26 + 14 * math.sin(t * 1.3 + i)
            d.polygon([(-40, -40), (math.cos(a) * 2600 - 60, math.sin(a) * 2600), (math.cos(a + 0.05) * 2600, math.sin(a + 0.05) * 2600)],
                      fill=(255, 230, 160, int(alpha)))
        for i in range(25):
            x = (i * 157 + t * 20) % W
            y = (i * 263 + math.sin(t + i) * 30) % H
            d.ellipse([x - 3, y - 3, x + 3, y + 3], fill=(255, 240, 200, 120))
        if sid == "5B" and lt > 0.3:
            for i in range(5):
                sparkle(d, 1250 + i * 90, 220 + 60 * math.sin(i * 2 + t * 3), 22 * ease((lt - 0.3 - i * 0.1) / 0.3), 230, GOLD)
        if sid == "5C":
            if 0.2 < lt < 1.6:
                outlined_text(d, (1480, 210), "!", font(FONT_B, int(170 * ease((lt - 0.2) / 0.2))), (255, 230, 120), outline=BURGUNDY, ow=7)
            if lt > 2.0:
                for i in range(6):
                    ph = (lt * 0.5 + i / 6) % 1
                    heart(d, 1250 + (i % 3) * 170 + math.sin(t * 2 + i) * 30, 900 - ph * 700, 34, (235, 80, 100), 230 * math.sin(ph * math.pi))
        if sid in ("6A", "6B"):
            for i in range(8):
                ph = (lt * 0.4 + i / 8) % 1
                heart(d, (i * 237 + 140) % W + math.sin(t * 2 + i) * 30, H - ph * (H + 100), 28 + (i % 3) * 8,
                      (235, 80, 100) if i % 2 else (255, 150, 170), 210 * math.sin(ph * math.pi))


def title_overlay(t, d):
    if t < 2.8:
        a = min(1, t / 0.4) * (1 - max(0, (t - 2.2) / 0.6))
        d.rounded_rectangle([W / 2 - 560, 70, W / 2 + 560, 230], 30, fill=(122, 31, 43, int(215 * a)))
        d.text((W / 2, 150), "ANA DEGEN BIR SÓZ", font=font(FONT_SERIF, 84), fill=(255, 246, 230, int(255 * a)), anchor="mm")


def subtitle_overlay(t, d):
    for (a, b, who, line) in SUBS:
        if a <= t < b:
            fade = min(1, (t - a) / 0.15, (b - t) / 0.15)
            al = int(255 * fade)
            fnt = font(FONT_B, 56)
            fn2 = font(FONT_B, 40)
            tw = d.textlength(line, font=fnt)
            nw = d.textlength(who + ":", font=fn2)
            total = nw + 22 + tw
            x0 = W / 2 - total / 2
            y = H - 86
            d.rounded_rectangle([x0 - 36, y - 52, x0 + total + 36, y + 46], 26, fill=(20, 12, 14, int(165 * fade)))
            d.text((x0, y), who + ":", font=fn2, fill=SPEAKER_COL[who] + (al,), anchor="lm")
            d.text((x0 + nw + 22, y), line, font=fnt, fill=(255, 255, 255, al), anchor="lm",
                   stroke_width=2, stroke_fill=(0, 0, 0, al))


# ---------------------------------------------------------------- title card
def build_title_card():
    img = Image.new("RGB", (W, H), (247, 238, 226))
    a = np.asarray(img).astype(np.float32)
    noise = np.random.default_rng(3).normal(0, 4, (H, W, 1))
    a = np.clip(a + noise - 18 * (1 - VIG), 0, 255).astype(np.uint8)
    img = Image.fromarray(a)
    d = ImageDraw.Draw(img)
    d.rectangle([40, 40, W - 40, H - 40], outline=BURGUNDY, width=10)
    d.rectangle([62, 62, W - 62, H - 62], outline=(40, 30, 30), width=3)
    orn = ORNAMENT.convert("L").point(lambda v: 255 if v < 110 else 0)
    for sz, pos in [(170, (70, 70)), (170, (W - 240, 70)), (170, (70, H - 240)), (170, (W - 240, H - 240))]:
        m = orn.resize((sz, sz), Image.LANCZOS)
        img.paste(Image.new("RGB", m.size, BURGUNDY), pos, m)
    m = orn.resize((70, 70), Image.LANCZOS)
    for x in range(330, W - 330, 110):
        img.paste(Image.new("RGB", m.size, BURGUNDY), (x, 90), m)
        img.paste(Image.new("RGB", m.size, BURGUNDY), (x, H - 160), m)
    return img


TITLE_BG = build_title_card()
# mini bear: white background -> alpha
_mb = MINI_BEAR.resize((MINI_BEAR.width * 2, MINI_BEAR.height * 2), Image.LANCZOS)
_mba = np.asarray(_mb).astype(np.int32)
_mask = (np.abs(_mba - np.array([238, 230, 226])).sum(axis=2) > 40).astype(np.uint8) * 255
MINI_BEAR_RGBA = _mb.convert("RGBA")
MINI_BEAR_RGBA.putalpha(Image.fromarray(_mask).filter(ImageFilter.GaussianBlur(1.2)))


def title_card(t):
    lt = t - 56.0
    img = TITLE_BG.copy()
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    p1 = ease(lt / 0.7)
    p2 = ease((lt - 0.8) / 0.7)
    fs = 100
    while ImageDraw.Draw(lay).textlength("ANA TILIM — MAQTANÍSHÍM!", font=font(FONT_SERIF, fs)) > 1480:
        fs -= 2
    f1 = font(FONT_SERIF, fs)
    outlined_text(d, (W / 2, 360 - 30 * (1 - p1)), "ANA TILIM — MAQTANÍSHÍM!", f1,
                  BURGUNDY + (int(255 * p1),), outline=(255, 250, 240, int(255 * p1)), ow=3)
    f2 = font(FONT_B, 54)
    outlined_text(d, (W / 2, 500 + 20 * (1 - p2)), "1-DEKABR —", f2, (50, 35, 30, int(255 * p2)), outline=(0, 0, 0, 0), ow=0)
    outlined_text(d, (W / 2, 580 + 20 * (1 - p2)), "QARAQALPAQ TILI BAYRAMÍ QUTLÍ BOLSÍN!", f2,
                  (50, 35, 30, int(255 * p2)), outline=(0, 0, 0, 0), ow=0)
    for i in range(16):
        ang = i * 0.39 + lt * 0.5
        sparkle(d, W / 2 + math.cos(ang) * (760 + 40 * math.sin(lt * 2 + i)), 540 + math.sin(ang) * 330,
                14 + 6 * math.sin(lt * 4 + i), 200, (225, 170, 70))
    bob = math.sin(lt * 3) * 8
    lay.alpha_composite(MINI_BEAR_RGBA, (W // 2 - MINI_BEAR_RGBA.width // 2, int(H - 420 + bob)))
    img = img.convert("RGBA")
    img.alpha_composite(lay)
    return img.convert("RGB")


# ---------------------------------------------------------------- frame
def frame(t):
    if t >= 56.0:
        img = title_card(t)
        if t < 56.6:  # crossfade from 6B
            prev = shot_frame(55.99)
            img = Image.blend(prev, img, (t - 56.0) / 0.6)
        fo = max(0, (t - 59.4) / 0.6)
        if fo > 0:
            img = Image.blend(img, Image.new("RGB", (W, H), (0, 0, 0)), fo)
        return img
    img = shot_frame(t)
    # transitions
    if 29.6 <= t < 30.4:
        k = 1 - abs(t - 30.0) / 0.4
        img = Image.blend(img, Image.new("RGB", (W, H), (0, 0, 0)), k)
    if 39.6 <= t < 40.4:
        k = 1 - abs(t - 40.0) / 0.4
        img = Image.blend(img, Image.new("RGB", (W, H), (255, 240, 200)), k)
    if t < 0.5:
        img = Image.blend(Image.new("RGB", (W, H), (0, 0, 0)), img, t / 0.5)
    return img


def shot_frame(t):
    s = shot_at(t)
    crop = crop_at(s, t)
    base = render_base(crop)
    base = Image.fromarray(grade(base, s[5])).convert("RGBA")
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    overlays(t, s, Cam(crop), d)
    title_overlay(t, d)
    subtitle_overlay(t, d)
    base.alpha_composite(lay)
    return base.convert("RGB")


# ---------------------------------------------------------------- audio
def midi(n):
    return 440.0 * 2 ** ((n - 69) / 12)


class Mix:
    def __init__(self):
        self.buf = np.zeros(int(SR * (DUR + 1)), dtype=np.float64)

    def add(self, t, sig, gain=1.0):
        i = int(t * SR)
        j = min(len(self.buf), i + len(sig))
        if i < 0 or i >= len(self.buf):
            return
        self.buf[i:j] += sig[: j - i] * gain


def env_ad(n, a, dcy):
    t = np.arange(n) / SR
    return np.minimum(1, t / max(a, 1e-4)) * np.exp(-t / dcy)


def marimba(f, dur=0.5):
    n = int(dur * SR); t = np.arange(n) / SR
    return (np.sin(2 * np.pi * f * t) + 0.25 * np.sin(2 * np.pi * f * 4 * t) * np.exp(-t * 30)) * env_ad(n, 0.003, 0.18)


def glock(f, dur=0.8):
    n = int(dur * SR); t = np.arange(n) / SR
    return (np.sin(2 * np.pi * f * t) + 0.4 * np.sin(2 * np.pi * f * 2.76 * t)) * env_ad(n, 0.002, 0.3)


def pizz(f, dur=0.35):
    n = int(dur * SR); t = np.arange(n) / SR
    s = sum(np.sin(2 * np.pi * f * k * t) / k ** 1.5 for k in range(1, 6))
    return s * env_ad(n, 0.004, 0.09)


def piano(f, dur=2.0):
    n = int(dur * SR); t = np.arange(n) / SR
    s = sum(np.sin(2 * np.pi * f * k * t * (1 + 0.0004 * k)) * np.exp(-t * (1.2 + k * 0.9)) / k for k in range(1, 7))
    return s * np.minimum(1, t / 0.005)


def pad(freqs, dur, att=1.0, rel=1.0):
    n = int(dur * SR); t = np.arange(n) / SR
    s = np.zeros(n)
    for f in freqs:
        for det in (-0.25, 0, 0.25):
            ff = f * 2 ** (det / 12 / 4)
            s += np.sin(2 * np.pi * ff * t) + 0.3 * np.sin(2 * np.pi * 2 * ff * t) + 0.12 * np.sin(2 * np.pi * 3 * ff * t)
    e = np.minimum(1, t / att) * np.minimum(1, (dur - t) / rel)
    return s * e / (len(freqs) * 3)


def flute(f, dur):
    n = int(dur * SR); t = np.arange(n) / SR
    vib = 1 + 0.006 * np.sin(2 * np.pi * 5.2 * t) * np.minimum(1, t / 0.3)
    ph = 2 * np.pi * np.cumsum(f * vib) / SR
    s = np.sin(ph) + 0.15 * np.sin(2 * ph) + 0.02 * np.random.default_rng(1).normal(size=n)
    return s * np.minimum(1, t / 0.08) * np.minimum(1, (dur - t) / 0.12)


def dutar(f, dur=1.2, bright=0.5):
    """Karplus-Strong plucked string."""
    n = int(dur * SR)
    p = int(SR / f)
    rng_ = np.random.default_rng(int(f))
    buf = rng_.uniform(-1, 1, p)
    out = np.zeros(n)
    idx = 0
    for i in range(n):
        out[i] = buf[idx]
        nxt = (idx + 1) % p
        buf[idx] = 0.996 * (bright * out[i] + (1 - bright) * buf[nxt])
        idx = nxt
    return out * np.minimum(1, np.arange(n) / (SR * 0.002))


def noise(n, seed=0):
    return np.random.default_rng(seed).uniform(-1, 1, n)


def lowpass(x, a):
    y = np.zeros_like(x); acc = 0.0
    for i in range(len(x)):
        acc += a * (x[i] - acc); y[i] = acc
    return y


def build_audio():
    mus = Mix(); sfx = Mix()
    # ---- M1 0-30: playful 112 bpm, C - G - Am - F
    beat = 60 / 112
    chords = [(48, [60, 64, 67]), (43, [59, 62, 67]), (45, [60, 64, 69]), (41, [60, 65, 69])]
    mel = [72, 74, 76, 79, 76, 74, 72, 74, 71, 74, 79, 74, 72, 76, 72, 69, 72, 76, 81, 79, 77, 76, 74, 72, 69, 72, 77, 76, 74, 72, 74, 76]
    b = 0
    t = 0.0
    while t < 29.6:
        bar = int(b // 4) % 4
        root, ch = chords[bar]
        mus.add(t, pizz(midi(root)), 0.45)
        if b % 2 == 1:
            for k, nn in enumerate(ch):
                mus.add(t + k * 0.012, pizz(midi(nn)), 0.13)
        mus.add(t, marimba(midi(mel[b % len(mel)])), 0.30)
        if b % 2 == 0:
            mus.add(t + beat / 2, marimba(midi(mel[(b + 1) % len(mel)] + 12)), 0.10)
        if b % 8 == 7:
            mus.add(t, glock(midi(ch[-1] + 24)), 0.12)
        if t > 2 and b % 4 in (1, 3):  # soft claps
            n = int(0.08 * SR)
            mus.add(t, lowpass(noise(n, b), 0.5) * env_ad(n, 0.001, 0.02), 0.15)
        t += beat
        b += 1
    # ---- M2 30-40: lullaby piano in F, 70 bpm
    beat2 = 60 / 70 / 2
    arp = [53, 60, 65, 69, 72, 69, 65, 60, 48, 55, 64, 67, 72, 67, 64, 55, 50, 57, 62, 65, 69, 65, 62, 57]
    t = 30.2; i = 0
    while t < 39.8:
        mus.add(t, piano(midi(arp[i % len(arp)]), 2.2), 0.17)
        if i % 8 == 0:
            mus.add(t, glock(midi(arp[(i + 4) % len(arp)] + 24), 1.5), 0.04)
        t += beat2; i += 1
    # ---- M3 40-50: sunrise pad + flute
    mus.add(40.0, pad([midi(n) for n in (50, 57, 62, 66)], 5.2, 1.2, 1.5), 0.30)
    mus.add(45.0, pad([midi(n) for n in (55, 59, 62, 67)], 5.4, 1.2, 1.5), 0.30)
    fl = [(40.6, 74, 0.8), (41.4, 78, 0.8), (42.2, 81, 1.6), (44.0, 79, 0.7), (44.7, 78, 0.7), (45.4, 76, 1.5),
          (47.2, 74, 0.6), (47.8, 76, 0.6), (48.4, 79, 1.4)]
    for (tt, nn, dd) in fl:
        mus.add(tt, flute(midi(nn), dd), 0.11)
    for k in range(10):
        mus.add(40.2 + k * 0.95, glock(midi([86, 88, 90, 93][k % 4]), 1.2), 0.05)
    # ---- M4 50-60: dutar + strings, D
    mus.add(50.0, pad([midi(n) for n in (50, 57, 62, 66)], 3.2, 0.8, 1.0), 0.32)
    mus.add(53.0, pad([midi(n) for n in (47, 54, 59, 62)], 3.2, 0.8, 1.0), 0.32)
    mus.add(56.0, pad([midi(n) for n in (43, 50, 55, 59, 62)], 2.2, 0.6, 0.8), 0.32)
    mus.add(58.0, pad([midi(n) for n in (50, 57, 62, 66, 69)], 2.0, 0.3, 1.8), 0.36)
    dmel = [62, 66, 69, 66, 64, 66, 62, 61, 59, 62, 66, 64, 62, 61, 59, 57, 55, 59, 62, 64, 66, 64, 62, 57, 62]
    t = 50.0; dbeat = 60 / 96 / 2
    i = 0
    while t < 58.3:
        mus.add(t, dutar(midi(dmel[i % len(dmel)]), 0.9), 0.30)
        if i % 2 == 0:
            mus.add(t, dutar(midi(50 if t < 53 else (47 if t < 56 else 43)), 0.9), 0.18)
        t += dbeat; i += 1
    mus.add(58.3, dutar(midi(62), 1.6), 0.35)
    mus.add(58.3, dutar(midi(50), 1.6), 0.3)
    # duck music under dialogue
    duck = np.ones(len(mus.buf))
    for (a, bb, _, _) in SUBS:
        i0, i1 = int(a * SR), int(bb * SR)
        duck[i0:i1] = 0.55
    duck = np.convolve(duck, np.ones(4410) / 4410, mode="same")
    mus.buf *= duck

    # ---- SFX
    def pop(t, g=0.5, seed=0):
        n = int(0.12 * SR)
        sfx.add(t, lowpass(noise(n, seed), 0.35) * env_ad(n, 0.001, 0.025), g)

    def chime(t, g=0.25):
        for k, nn in enumerate([84, 88, 91, 96, 100]):
            sfx.add(t + k * 0.06, glock(midi(nn), 1.0), g * 0.5)

    def boing(t, g=0.35, f0=180, f1=420, dur=0.6):
        n = int(dur * SR); tt = np.arange(n) / SR
        f = f0 + (f1 - f0) * (1 - np.exp(-tt * 8)) + 30 * np.sin(2 * np.pi * 14 * tt)
        sfx.add(t, np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 4), g)

    def roll(t, dur=1.2, g=0.15):
        n = int(dur * SR); tt = np.arange(n) / SR
        r = lowpass(noise(n, 9), 0.08) * (0.6 + 0.4 * np.sin(2 * np.pi * 9 * tt)) * np.minimum(1, (dur - tt) / 0.3)
        sfx.add(t, r * 3, g)

    def page(t, g=0.25):
        n = int(0.35 * SR); tt = np.arange(n) / SR
        sfx.add(t, noise(n, 4) * np.sin(np.pi * tt / 0.35) ** 2 * 0.6, g)

    def clap(t, g=0.3):
        for k in range(6):
            n = int(0.06 * SR)
            sfx.add(t + k * 0.28 + 0.02 * (k % 2), lowpass(noise(n, 20 + k), 0.6) * env_ad(n, 0.001, 0.015), g)

    def chirp(t, g=0.08):
        for k in range(3):
            n = int(0.09 * SR); tt = np.arange(n) / SR
            f = 3200 + 1600 * np.sin(np.pi * tt / 0.09)
            sfx.add(t + k * 0.13, np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * tt / 0.09), g)

    def crickets(t0, t1, g=0.025):
        n = int((t1 - t0) * SR); tt = np.arange(n) / SR
        s = np.sin(2 * np.pi * 4500 * tt) * (np.sin(2 * np.pi * 30 * tt) > 0.3) * (np.sin(2 * np.pi * 0.9 * tt) > 0)
        s *= np.minimum(1, tt / 0.5) * np.minimum(1, (t1 - t0 - tt) / 0.5)
        sfx.add(t0, s, g)

    def steps(t, k=6, g=0.22):
        for i in range(k):
            n = int(0.07 * SR)
            sfx.add(t + i * 0.2, lowpass(noise(n, 40 + i), 0.15) * env_ad(n, 0.002, 0.02) * 3, g)

    def shimmer(t, dur=2.0, g=0.1):
        rr = random.Random(int(t * 10))
        for k in range(int(dur * 10)):
            sfx.add(t + k * 0.1 + rr.uniform(0, 0.05), glock(midi(rr.choice([88, 91, 93, 96, 98, 100])), 0.6), g)

    pop(0.6, 0.15, 1); pop(1.1, 0.12, 2)
    pop(4.25, 0.5, 3); chime(4.3, 0.3)
    boing(5.0, 0.18, 900, 1400, 0.25)  # bling (eyes open)
    boing(7.6, 0.18, 300, 500, 0.4)    # question
    boing(13.45, 0.22, 250, 700, 0.5)  # throw
    pop(14.3, 0.4, 5)                   # plop on head
    chime(15.0, 0.18)
    boing(17.1, 0.35, 160, 260, 0.7)   # wobble
    roll(17.8, 1.2)
    page(20.1); page(24.05); page(26.0, 0.2)
    boing(26.9, 0.15, 500, 350, 0.35); boing(27.3, 0.15, 520, 380, 0.35)
    chime(27.5, 0.3)
    clap(28.05)
    crickets(30.2, 39.8)
    for k in range(9):
        n = int(0.01 * SR)
        sfx.add(30.5 + k, noise(n, 60 + k) * env_ad(n, 0.0005, 0.003), 0.08)  # clock tick
    shimmer(37.2, 2.4, 0.07)
    chirp(40.5); chirp(41.6, 0.06); chirp(43.0, 0.05); chirp(47.5, 0.05)
    shimmer(43.2, 1.0, 0.06)
    steps(53.3)
    shimmer(56.0, 3.2, 0.09)

    mix = mus.buf * 0.9 + sfx.buf
    mix = mix[: int(DUR * SR)]
    fade = np.ones(len(mix)); fo = int(1.2 * SR)
    fade[-fo:] = np.linspace(1, 0, fo)
    mix *= fade
    mix = np.tanh(mix / (np.abs(mix).max() + 1e-9) * 1.4) * 0.85
    stereo = np.stack([mix, np.roll(mix, 220) * 0.97 + mix * 0.03], axis=1)
    pcm = (stereo * 32767).astype(np.int16)
    path = os.path.join(BUILD, "audio.wav")
    with wave.open(path, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes(pcm.tobytes())
    return path


def write_srt():
    def ts(x):
        ms = int(round(x * 1000))
        return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"
    lines = []
    for i, (a, b, who, line) in enumerate(SUBS, 1):
        lines += [str(i), f"{ts(a)} --> {ts(b)}", f"{who}: {line}", ""]
    lines += [str(len(SUBS) + 1), f"{ts(56.0)} --> {ts(60.0)}",
              "ANA TILIM — MAQTANÍSHÍM!", "1-DEKABR — QARAQALPAQ TILI BAYRAMÍ QUTLÍ BOLSÍN!", ""]
    with open(os.path.join(ROOT, "subtitrler.srt"), "w", encoding="utf-8") as f:
        f.write("\n".join(lines))


def main():
    import sys
    if len(sys.argv) > 1 and sys.argv[1] == "still":
        for tt in sys.argv[2:]:
            frame(float(tt)).save(os.path.join(BUILD, f"still_{float(tt):05.1f}.png"))
        return
    write_srt()
    audio = build_audio()
    out = os.path.join(OUT_DIR, "ana_degen_bir_soz_animatik.mp4")
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
           "-r", str(FPS), "-i", "-", "-i", audio, "-c:v", "libx264", "-preset", "medium", "-crf", "19",
           "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "256k", "-shortest", "-movflags", "+faststart", out]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    n = int(DUR * FPS)
    for i in range(n):
        p.stdin.write(frame(i / FPS).tobytes())
        if i % 120 == 0:
            print(f"{i}/{n}", flush=True)
    p.stdin.close()
    p.wait()
    print("OK", out)


if __name__ == "__main__":
    main()
