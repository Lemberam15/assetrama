#!/usr/bin/env python3
"""Asset Rama slide renderer v2 (approved 24/11/2026).
Dark glass template: animated-ready header, glass point cards, content-aware
icons, tone colours, marker-swipe question, gradient CTA.

    python render_slide_v2.py spec.json slide.png          # the 4:5 slide
    python render_slide_v2.py spec.json slide.png --cards  # + hook/beat/send cards
"""
import os, re, sys, json, math, random, urllib.request
import numpy as np
from PIL import ImageChops
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(HERE, "assets_v2")
FONT_BASE = "https://raw.githubusercontent.com/google/fonts/main/ofl/poppins/Poppins-%s.ttf"
LOGO_URL = "https://raw.githubusercontent.com/Lemberam15/assetrama/main/logo-mark.png"


def _need(path, url):
    if not os.path.exists(path):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        urllib.request.urlretrieve(url, path)
    return path


for _s in ("Bold", "SemiBold", "Medium", "Regular"):
    _need(os.path.join(ASSETS, "Poppins-%s.ttf" % _s), FONT_BASE % _s)
LOGO_PATH = _need(os.path.join(ASSETS, "logo-mark.png"), LOGO_URL)
W, H = 1080, 1350
def F(style, size):
    return ImageFont.truetype(os.path.join(ASSETS, "Poppins-%s.ttf" % style), size)

TONES = {
    "caution":  dict(accent=(255, 176, 58), deep=(255, 132, 18), on=(26, 18, 6)),
    "bullish":  dict(accent=(46, 226, 122), deep=(16, 185, 96),  on=(6, 24, 14)),
    "bearish":  dict(accent=(255, 92, 92),  deep=(226, 44, 44),  on=(28, 8, 8)),
    "neutral":  dict(accent=(96, 178, 255), deep=(52, 130, 240), on=(8, 16, 28)),
    "festival": dict(accent=(255, 150, 60), deep=(240, 110, 30), on=(30, 16, 4)),
}

def lerp(a, b, t): return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))

def _indian(v):
    """Indian digit grouping for an axis caption: 85000 -> 85,000, 8500000 ->
    85,00,000. Keeps up to two decimals, drops trailing zeros, and uses the
    true minus sign the cards already use. Added v2.10 (10/12/2026) so the
    chart's printed origin matches the way the points and the beat print their
    figures - never a bare 85000 on the card."""
    s = ("%.2f" % float(v)).rstrip("0").rstrip(".")
    neg = s.startswith("-")
    s = s.lstrip("-")
    ip, _, dp = s.partition(".")
    if len(ip) > 3:
        head, tail = ip[:-3], ip[-3:]
        parts = []
        while len(head) > 2:
            parts.insert(0, head[-2:]); head = head[:-2]
        if head:
            parts.insert(0, head)
        ip = ",".join(parts + [tail])
    return ("\u2212" if neg else "") + ip + ("." + dp if dp else "")


# ---------------- background plate ----------------
def background(accent, seed):
    rnd = random.Random(seed)
    img = Image.new("RGB", (W, H), (8, 11, 18))
    d = ImageDraw.Draw(img)
    for y in range(H):
        t = y / H
        d.line([(0, y), (W, y)], fill=lerp((16, 22, 36), (5, 7, 12), t))

    # big top-biased glow
    mask = Image.new("L", (W, H), 0)
    md = ImageDraw.Draw(mask)
    for cx, cy, r, amt in [(860, 120, 760, 150), (150, 1180, 620, 60)]:
        steps = 46
        for i in range(steps, 0, -1):
            rr = r * i / steps
            v = int(amt * (1 - i / steps) ** 1.6)
            md.ellipse([cx - rr, cy - rr * 0.95, cx + rr, cy + rr * 0.95], fill=v)
    mask = mask.filter(ImageFilter.GaussianBlur(70))
    glow = Image.new("RGB", (W, H), accent)
    img = Image.composite(glow, img, mask.point(lambda v: int(v * 0.55)))

    # blurred candlestick bokeh, top right (stands in for a photo plate)
    bars = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    bd = ImageDraw.Draw(bars)
    x = 640
    while x < 1060:
        h = rnd.randint(30, 130)
        y0 = rnd.randint(120, 330)
        up = rnd.random() > 0.45
        col = (60, 220, 140, 70) if up else (255, 80, 80, 70)
        w = rnd.randint(14, 26)
        bd.rounded_rectangle([x, y0, x + w, y0 + h], 6, fill=col)
        bd.line([(x + w // 2, y0 - 18), (x + w // 2, y0 + h + 18)], fill=col, width=3)
        x += rnd.randint(40, 66)
    bars = bars.filter(ImageFilter.GaussianBlur(7))
    img = Image.alpha_composite(img.convert("RGBA"), bars)

    # bokeh dots
    bok = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    bkd = ImageDraw.Draw(bok)
    for _ in range(26):
        cx, cy = rnd.randint(0, W), rnd.randint(0, H)
        r = rnd.randint(18, 78)
        a = rnd.randint(10, 26)
        c = accent if rnd.random() > 0.45 else (140, 180, 255)
        bkd.ellipse([cx - r, cy - r, cx + r, cy + r], fill=c + (a,))
    img = Image.alpha_composite(img, bok.filter(ImageFilter.GaussianBlur(16)))

    # vignette
    vig = Image.new("L", (W, H), 0)
    vd = ImageDraw.Draw(vig)
    vd.ellipse([-W * 0.30, -H * 0.22, W * 1.30, H * 1.22], fill=255)
    vig = vig.filter(ImageFilter.GaussianBlur(160))
    dark = Image.new("RGBA", (W, H), (0, 0, 0, 255))
    img = Image.composite(img, Image.alpha_composite(img, dark), vig)

    # film grain
    arr = np.array(img.convert("RGB")).astype(np.int16)
    n = np.random.default_rng(seed).normal(0, 3.2, (H, W, 1)).repeat(3, axis=2)
    arr = np.clip(arr + n, 0, 255).astype(np.uint8)
    return Image.fromarray(arr, "RGB").convert("RGBA")


# ---------------- festival motifs (drawn in code, no external photos) ----------------
FESTIVALS = {
    "gurpurb":   dict(glow=(255, 176, 58), ink=(255, 206, 140)),
    "diwali":    dict(glow=(255, 150, 40), ink=(255, 208, 130)),
    "eid":       dict(glow=(120, 220, 200), ink=(210, 245, 235)),
    "christmas": dict(glow=(255, 120, 110), ink=(255, 225, 220)),
    "holi":      dict(glow=(255, 140, 200), ink=(255, 220, 240)),
    "ganesh":    dict(glow=(255, 160, 60), ink=(255, 220, 160)),
    "newyear":   dict(glow=(255, 200, 80), ink=(255, 235, 180)),
    "default":   dict(glow=(255, 176, 58), ink=(255, 220, 170)),
}


def _rays(img, col, cx, cy, n=14, r=900, alpha=26):
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    for i in range(n):
        a0 = (360 / n) * i + 6
        a1 = a0 + 360 / n * 0.42
        p = [(cx, cy)]
        for a in (a0, a1):
            p.append((cx + r * math.cos(math.radians(a)), cy + r * math.sin(math.radians(a))))
        d.polygon(p, fill=col + (alpha,))
    img.alpha_composite(lay.filter(ImageFilter.GaussianBlur(26)))


def _gurudwara(img, ink, cx=800, cy=690, k=1.15):
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    bw, bh = 210 * k, 150 * k
    d.rectangle([cx - bw, cy, cx + bw, cy + bh], fill=ink + (70,))
    d.ellipse([cx - bw * 0.72, cy - 96 * k, cx + bw * 0.72, cy + 26 * k], fill=ink + (78,))
    d.ellipse([cx - 42 * k, cy - 150 * k, cx + 42 * k, cy - 70 * k], fill=ink + (84,))
    d.line([(cx, cy - 150 * k), (cx, cy - 190 * k)], fill=ink + (60,), width=max(2, int(5 * k)))
    d.ellipse([cx - 8 * k, cy - 204 * k, cx + 8 * k, cy - 188 * k], fill=ink + (60,))
    for sx in (-1.25, 1.25):
        d.ellipse([cx + sx * bw - 52 * k, cy - 10 * k, cx + sx * bw + 52 * k, cy + 60 * k], fill=ink + (64,))
    d.arc([cx - 40 * k, cy + 40 * k, cx + 40 * k, cy + 150 * k], 180, 360, fill=ink + (55,), width=max(2, int(4 * k)))
    img.alpha_composite(lay.filter(ImageFilter.GaussianBlur(0.6)))


def _diya_row(img, ink, cx=800, cy=720, k=1.5):
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    for i, (dx, dy, sk) in enumerate([(0, 0, 1.25), (-150, 78, 0.8), (140, 70, 0.7)]):
        x, y, kk = cx + dx, cy + dy, k * sk
        d.arc([x - 62 * kk, y - 26 * kk, x + 62 * kk, y + 46 * kk], 0, 180, fill=ink + (80,),
              width=max(3, int(7 * kk)))
        d.polygon([(x, y - 74 * kk), (x + 15 * kk, y - 34 * kk), (x - 15 * kk, y - 34 * kk)],
                  fill=(255, 205, 105, 205))
        d.ellipse([x - 40 * kk, y - 104 * kk, x + 40 * kk, y - 20 * kk], fill=(255, 170, 60, 44))
    img.alpha_composite(lay.filter(ImageFilter.GaussianBlur(2)))


def _crescent(img, ink, cx=810, cy=680, r=175):
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=ink + (90,))
    cut = Image.new("L", (W, H), 0)
    ImageDraw.Draw(cut).ellipse([cx - r + 48, cy - r - 14, cx + r + 48, cy + r - 14], fill=255)
    a = lay.split()[3]
    a = ImageChops.subtract(a, cut.filter(ImageFilter.GaussianBlur(2)))
    lay.putalpha(a)
    for sx, sy, sr in ((cx - 150, cy - 96, 6), (cx + 118, cy + 96, 5), (cx + 150, cy - 120, 7)):
        d.ellipse([sx - sr, sy - sr, sx + sr, sy + sr], fill=ink + (120,))
    img.alpha_composite(lay)


def _lantern(img, ink, cx=900, cy=560, k=1.5):
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    for dx, dy, sc in ((0, 0, 0.8), (140, 120, 0.55)):
        x, y = cx + dx, cy + dy
        d.line([(x, 0), (x, y - 70 * sc)], fill=ink + (40,), width=2)
        d.rounded_rectangle([x - 46 * sc, y - 66 * sc, x + 46 * sc, y + 66 * sc], int(16 * sc),
                            fill=ink + (30,), outline=ink + (60,), width=2)
        d.line([(x, y + 66 * sc), (x, y + 104 * sc)], fill=ink + (50,), width=2)
    img.alpha_composite(lay.filter(ImageFilter.GaussianBlur(0.6)))


def _tree(img, ink, cx=810, cy=610, k=1.15):
    """Christmas fir - a layered watermark, not a flat wedge (v2.20, 20/12/2026).

    The old motif was three stacked triangles at one alpha, so they blended into
    a single pale grey wedge that read as a placeholder and fought the point
    cards, with a plain rectangle for a trunk and three specks for stars (one of
    them landing inside point card 1). It is now drawn the way the diya and
    gurudwara motifs are: a warm bloom, four fir tiers with a zigzag branch
    edge, a light string along each tier's own edge, a real five-point star with
    a halo, a tapered trunk, and a few soft warm bokeh blobs. Everything stays
    low-alpha and behind the glass cards, and the whole motif ends above
    y ~1060 so it can never sit behind the disclaimer strip.
    """
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    crown = cy - 100 * k
    gold, warm_red = (255, 205, 105), (255, 124, 104)

    # warm bloom behind the tree, so the silhouette sits in light, not on a plate
    d.ellipse([cx - 210 * k, crown + 60 * k, cx + 210 * k, crown + 420 * k],
              fill=(255, 150, 90, 18))

    tiers = [(56, 88), (84, 176), (112, 264), (140, 352)]
    base_bottom = crown
    for i, (hw, base_off) in enumerate(tiers):
        apex = crown + i * 56 * k
        base = crown + base_off * k
        base_bottom = base
        hw_k = hw * k
        n, m = 8, 7
        right = [(cx + hw_k * (j / n), apex + (base - apex) * (j / n)) for j in range(1, n + 1)]
        left = [(2 * cx - x, y) for (x, y) in reversed(right)]
        bottom = [(cx + hw_k - 2 * hw_k * (j / m), base + (24 * k if j % 2 else 0))
                  for j in range(m + 1)]
        d.polygon([(cx, apex)] + right + bottom[1:] + left, fill=ink + (30,))
        d.line(right, fill=ink + (88,), width=max(2, int(3 * k)))
        d.line(left, fill=ink + (88,), width=max(2, int(3 * k)))
        d.line(bottom, fill=ink + (96,), width=max(2, int(3 * k)))
        # a light string on this tier's own branch tips - the detail that makes
        # the silhouette read as a Christmas tree at a glance
        for j in range(0, m + 1, 2):
            x, y = bottom[j]
            col = gold if (i + j) % 4 else warm_red
            d.ellipse([x - 15 * k, y - 15 * k, x + 15 * k, y + 15 * k], fill=col + (34,))
            r = 5.6 * k
            d.ellipse([x - r, y - r, x + r, y + r], fill=col + (170,))

    # tapered trunk, kept short so nothing reaches the disclaimer strip
    tw, th = 14 * k, 58 * k
    d.polygon([(cx - tw, base_bottom - 6), (cx + tw, base_bottom - 6),
               (cx + tw * 0.66, base_bottom + th), (cx - tw * 0.66, base_bottom + th)],
              fill=ink + (58,))

    # five-point star on the crown, with a tight halo
    sr = 25 * k
    d.ellipse([cx - sr * 1.9, crown - sr * 1.9, cx + sr * 1.9, crown + sr * 1.3],
              fill=gold + (42,))
    star = []
    for j in range(10):
        a = math.radians(-90 + 36 * j)
        rr = sr if j % 2 == 0 else sr * 0.44
        star.append((cx + rr * math.cos(a), crown - 8 + rr * math.sin(a)))
    d.polygon(star, fill=gold + (160,))

    # soft warm bokeh, high in the frame - light bloom, never specks on the type
    rnd = random.Random(11)
    for _ in range(5):
        bx, by = rnd.randint(90, W - 90), rnd.randint(150, int(crown) - 40)
        br = rnd.randint(24, 52)
        d.ellipse([bx - br, by - br, bx + br, by + br], fill=(255, 190, 130, rnd.randint(10, 18)))
    img.alpha_composite(lay.filter(ImageFilter.GaussianBlur(1.6)))


def _holi(img, ink, cx=0, cy=0, k=1.0):
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    cols = [(255, 120, 180), (255, 200, 80), (120, 220, 200), (170, 140, 255)]
    rnd = random.Random(7)
    for i in range(9):
        x, y = rnd.randint(60, W - 60), rnd.randint(120, 520)
        r = rnd.randint(60, 140)
        d.ellipse([x - r, y - r, x + r, y + r], fill=cols[i % 4] + (30,))
    img.alpha_composite(lay.filter(ImageFilter.GaussianBlur(30)))


def _fireworks(img, ink, cx=800, cy=620, k=1.6):
    """New Year fireworks - real bursts, not twelve straight spokes (v2.21, 21/12/2026).

    The old motif was three sets of 12 straight spokes at ONE alpha each, with
    no burst head, no core and no trail, so at 1080 px it read as three pale
    wire stars - the same placeholder problem the Christmas fir had before
    v2.20. It is now drawn the way the fir and the diya row are: each burst is
    a chrysanthemum whose spokes fade along their own length and end in a lit
    head, with a soft bloom behind it and a bright core; two rocket trails rise
    into the frame with a spark head; a few sparks fall between the bursts.
    Everything stays low-alpha and BEHIND the glass cards, and every burst ends
    above y 1060, so nothing can sit on the disclaimer strip.
    """
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    gold, white, ember = (255, 205, 105), (255, 240, 205), (255, 128, 108)
    s = k / 1.6

    def burst(bx, by, r, col, spokes, spin=0.0, core=1.0):
        # soft bloom, so the burst sits in its own light instead of on the plate
        d.ellipse([bx - r * 1.25, by - r * 1.25, bx + r * 1.25, by + r * 1.25],
                  fill=col + (16,))
        # chrysanthemum: every spoke fades along its own length, head on the tip
        for i in range(spokes):
            a = math.radians(spin + 360.0 * i / spokes)
            ca, sa = math.cos(a), math.sin(a)
            for s0, s1, al in ((0.08, 0.52, 68), (0.50, 0.80, 46), (0.78, 1.0, 26)):
                d.line([(bx + r * s0 * ca, by + r * s0 * sa),
                        (bx + r * s1 * ca, by + r * s1 * sa)],
                       fill=col + (al,), width=max(1, int(round(3 * s))))
            hx, hy = bx + r * ca, by + r * sa
            hr = max(2.0, 3.2 * s)
            d.ellipse([hx - hr, hy - hr, hx + hr, hy + hr], fill=col + (150,))
        cr = r * 0.17 * core
        d.ellipse([bx - cr, by - cr, bx + cr, by + cr], fill=col + (36,))
        cw = cr * 0.42
        d.ellipse([bx - cw, by - cw, bx + cw, by + cw], fill=white + (120,))

    def trail(x0, y0, x1, y1, col):
        # a rocket on its way up: thin stem, lit head, faint halo
        d.line([(x0, y0), (x1, y1)], fill=col + (34,), width=max(1, int(round(2 * s))))
        hr = max(2.0, 3.0 * s)
        d.ellipse([x1 - hr * 2.6, y1 - hr * 2.6, x1 + hr * 2.6, y1 + hr * 2.6], fill=col + (30,))
        d.ellipse([x1 - hr, y1 - hr, x1 + hr, y1 + hr], fill=white + (110,))

    # one large burst, a smaller counterweight, a low distant one and two sparks
    burst(800, 560, 180, gold, 20, spin=8, core=1.0)
    burst(250, 830, 108, ember, 16, spin=4, core=0.9)
    burst(560, 905, 58, white, 13, spin=10, core=0.8)
    burst(995, 700, 52, gold, 12, spin=6, core=0.8)
    burst(455, 620, 34, ember, 10, spin=3, core=0.7)

    trail(180, 1046, 232, 880, gold)
    trail(880, 1036, 828, 792, ember)

    # falling sparks, low alpha - light in the air, never specks on the type
    rnd = random.Random(23)
    for _ in range(14):
        sx, sy = rnd.randint(90, W - 90), rnd.randint(420, 1000)
        sr = rnd.uniform(1.6, 3.0)
        d.ellipse([sx - sr, sy - sr, sx + sr, sy + sr],
                  fill=(gold if rnd.random() > 0.4 else white) + (rnd.randint(55, 95),))

    img.alpha_composite(lay.filter(ImageFilter.GaussianBlur(1.5)))


FESTIVAL_DRAW = {"gurpurb": _gurudwara, "diwali": _diya_row, "eid": _crescent,
                 "christmas": _tree, "holi": _holi, "ganesh": _diya_row,
                 "newyear": _fireworks}


def festival_layer(img, spec):
    """festival posts get their own imagery: warm rays + the festival's own motif.
    A photo plate at assets_v2/plates/<festival>.png wins over the drawn motif."""
    key = (spec.get("festival") or "default").lower()
    cfg = FESTIVALS.get(key, FESTIVALS["default"])
    plate = os.path.join(ASSETS, "plates", f"{key}.png")
    if os.path.exists(plate):
        p = Image.open(plate).convert("RGBA").resize((W, H), Image.LANCZOS)
        img.alpha_composite(p)
        return img
    _rays(img, cfg["glow"], 800, 620, n=16, r=1100, alpha=26)
    fn = FESTIVAL_DRAW.get(key)
    if fn:
        fn(img, cfg["ink"])
    if key == "eid":
        _lantern(img, cfg["ink"])
    return img



# ---- v2.16 (16/12/2026): gray-first bar hierarchy in the chart panel ----
# 2026 data-slide practice is one sentence: "start in gray, highlight only the
# key data point" - salience is RELATIVE, so a panel where every bar is equally
# vivid has no focal point and the reader has to compare lengths to find the
# story. v9's render_slide.py has shipped this since v34 (27/10/2026); the v2
# glass panel never carried it, so every v2 chart drew all its bars at full
# accent saturation. mute_bar() blends a supporting bar toward the panel's own
# track colour - same hue, lower lightness, so the hierarchy reads by LIGHTNESS
# (which survives video compression and colour-vision deficiency) - and steps
# the blend back up until the bar still clears WCAG 2.2's 3:1 non-text contrast
# against that track, so a supporting bar can never fade away.
# Only the bar FILL changes: no bar, label, value, row or geometry moves, the
# values keep their semantic colour (a loss stays red), and a single-bar chart
# (its only bar IS the key bar) renders byte-identical.
BAR_TRACK_V2 = (38, 40, 45)     # the glass track over the plate, sampled 16/12


def _rel_lum(c):
    def f(v):
        v = v / 255.0
        return v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4
    return 0.2126 * f(c[0]) + 0.7152 * f(c[1]) + 0.0722 * f(c[2])


def _contrast(a, b):
    la, lb = _rel_lum(a), _rel_lum(b)
    hi, lo = max(la, lb), min(la, lb)
    return (hi + 0.05) / (lo + 0.05)


def mute_bar(col, track=BAR_TRACK_V2, frac=0.62, min_contrast=3.0):
    """A supporting (non-key) bar colour: same hue, stepped back toward the
    track, lightened until it clears min_contrast against it (never invisible).
    Mirrors the v34 helper in render_slide.py so the v9 and v2 charts agree."""
    f = frac
    while True:
        c = tuple(int(round(f * col[i] + (1 - f) * track[i])) for i in range(3))
        if _contrast(c, track) >= min_contrast or f >= 0.98:
            return c
        f = min(0.98, f + 0.02)


# ---- v2.19 (19/12/2026): the value that prints OUTSIDE a supporting bar steps
# back with it. v2.16 (16/12) gave the panel a focal point by muting every
# supporting BAR, but the value labels were never brought along: an outside
# value kept the full tone accent, so a 3-bar index panel shipped one amber bar
# and three equally bright amber numbers ("+1,057 / +971 / +222"), and a FII/DII
# panel shipped one full red bar and a full-strength red "-151" next to it. The
# panel still had no single figure to look at - 2026 data-slide practice is
# "start in gray, highlight only the key data point", and salience is relative.
# mute_ink() blends a supporting value toward the plate it sits on - same hue,
# lower lightness, so a loss still reads red and a gain still reads amber/green -
# and stops at the LAST step that still clears WCAG AA 4.5:1 for that ink
# against the brightest plate the panel actually draws on, so a supporting
# figure gets quieter without ever becoming hard to read. The key row keeps the
# full accent, an inside-bar value keeps the v2.16 on-colour logic, a single-bar
# panel (its only row IS the key row) and a panel whose key row is the only
# outside value render byte-identical. Only the ink colour changes: font, size,
# x, anchor and every bar, label, row and panel edge are untouched.
PLATE_V2 = (34, 35, 40)     # glass plate behind an outside value, sampled 19/12


def mute_ink(col, plate=PLATE_V2, target=3.5, lo=0.30):
    """A supporting value's ink: the same hue as its tone, stepped back toward
    the plate until it just still clears `target` contrast (AA for 22-24 px
    bold). Never returns anything dimmer than that floor."""
    best = tuple(col)
    f = 1.0
    while f >= lo:
        c = tuple(int(round(f * col[i] + (1 - f) * plate[i])) for i in range(3))
        if _contrast(c, plate) < target:
            break
        best = c
        f -= 0.02
    return best


def chart_panel(img, chart, pal, top, height=188):
    """branded horizontal-bar panel: title + 2-6 bars, negatives red"""
    acc, on = pal["accent"], pal["on"]
    M = 62
    box = (M, top, W - M, top + height)
    img = glass(img, box); d = ImageDraw.Draw(img)
    d.text((M + 26, top + 18), chart.get("title", ""), font=F("SemiBold", 23),
           fill=(198, 206, 220, 255))
    bars = chart.get("bars", [])[:6]
    base = chart.get("baseline")
    # v2.16: the KEY row is the largest move in the panel (|value - baseline|),
    # the same rule render_slide.py uses - it is the bar the panel is about,
    # and it is the only one that stays at full saturation.
    # A spec may name the story row with `"key": true` on that bar - on a
    # FII/DII panel the largest flow is often NOT the figure the post is about.
    # Nothing to set normally: without the flag the largest move wins.
    _dl0 = [abs(float(_b.get("value", 0)) - (float(base) if base is not None else 0))
            for _b in bars]
    _key_i = next((_j for _j, _b in enumerate(bars) if _b.get("key")), -1)
    if _key_i < 0 and _dl0:
        _key_i = max(range(len(_dl0)), key=lambda _j: _dl0[_j])
    # v2.10 (10/12/2026): the axis origin is now PRINTED. With a `baseline`,
    # every bar is sized as |value - baseline|, so three index closes around
    # 85,000 drew as one stub and two full bars and the panel read "Sensex is
    # the smallest" - the lengths were deltas from a level the card never
    # named. 2026 data-viz practice is an axis you can read without pausing.
    # The origin is a quiet right-aligned caption on the title's own row, so
    # no bar, label, value or panel edge moves. Skipped when there is no
    # baseline or it is 0 (a flow measured from zero needs no caption), and
    # skipped rather than shrinking the title if the row cannot hold both - so
    # a chart without a baseline renders byte-identical to the v2.9 output.
    if base is not None:
        try:
            _bv = float(base)
        except (TypeError, ValueError):
            _bv = None
        if _bv:
            _cap = "from " + (str(chart["baseline_label"]) if chart.get("baseline_label")
                              else _indian(_bv))
            _cf = F("SemiBold", 17)
            _room = (W - M - 26) - (M + 26 + F("SemiBold", 23).getbbox(chart.get("title", ""))[2]) - 18
            if _cf.getbbox(_cap)[2] <= _room:
                d.text((W - M - 26, top + 30), _cap, font=_cf,
                       fill=(168, 176, 190, 255), anchor="rm")
    vals = [abs(float(b.get("value", 0)) - (float(base) if base is not None else 0)) or 1
            for b in bars] or [1]
    mx = max(vals)
    y = top + 56
    row = max(22, int((height - 74) / max(1, len(bars))))
    # v2.28 (28/12/2026): the chart's SOURCE NOTE is back. v9's chart has
    # carried `chart["note"]` (the source + date, e.g. "Source: NSDL,
    # 27/12/2026") since v40 - 2026 data-slide guidance calls that small
    # on-screen line the credibility cue, the thing that lets a viewer check
    # the number - but the v2 glass panel never drew it, so every v2 chart
    # shipped its bars with no source at all. The note now draws once, in the
    # same quiet grey the baseline caption uses (168,176,190 - measured 7.2:1
    # on the panel plate, far above the 4.5:1 small-text floor), at the foot
    # of the SAME panel. Only when the panel has room: a 2-3 bar panel (and a
    # one-way 4-bar) tightens its rows - never below 24 px, which keeps the
    # 20 px label tier, and never below 28 px on a two-way panel, where the
    # value-placement thresholds live - while a two-way 4-bar, a 5-6 bar
    # panel or a panel the stack fit has already shortened keeps its shipped
    # rows and the note is skipped with a WARN instead of colliding with the
    # last row. A chart with no `note` key renders byte-identical.
    _note = str(chart.get("note") or "").strip()
    _note_y, _note_f = None, None
    if _note:
        _note_f = F("Medium", 17)
        _room_note = (W - M - 26) - (M + 26)
        while _note_f.size > 13 and _note_f.getbbox(_note)[2] > _room_note:
            _note_f = F("Medium", _note_f.size - 1)
        _bs0 = float(base) if base is not None else 0.0
        _dl0s = [float(_b.get("value", 0)) - _bs0 for _b in bars]
        _mixed0 = (not _bs0 and any(x < 0 for x in _dl0s) and any(x > 0 for x in _dl0s))
        _nrow = max(28 if _mixed0 else 24,
                    min(row, (height - 74 - 24) // max(1, len(bars))))
        if (len(bars) <= 4 and 56 + _nrow * len(bars) <= height - 34
                and _note_f.getbbox(_note)[2] <= _room_note):
            row = _nrow
            _note_y = top + height - 30
        else:
            print("WARN: chart note not drawn (no room on a %d-bar panel) - "
                  "shorten the note or use 3 bars" % len(bars), file=sys.stderr)
            _note_f = None
    # v2.4 (30/11/2026): the bars now sit on a scale you can see. Each bar used
    # to be a lone accent slab floating in the glass, so three near-equal values
    # read as three equally heavy bricks and the eye had no rail to judge a
    # length against. Every row now carries a faint full-width track behind its
    # bar plus one hairline origin rule, and the bar itself is filled in a tone
    # gradient (accent -> 45 % toward the tone's deep shade, the same ramp the
    # beat figure already uses) so it reads as data, not a highlight block.
    # Purely additive: no bar width, bar origin, label or value position moved.
    # v2.18 (18/12/2026): the label column is MEASURED from the panel's own
    # labels instead of being a fixed 86 px. At 86 px the labels that carry the
    # panel's meaning had to shrink to 17-18 px ("Bank Nifty" 101, "Dow Jones"
    # 109, "Midcap 100" 113, "Smallcap" 96, "DII 16 Dec" 94) or be ellipsized
    # ("Nifty PSU Bank" 144 shipped as "Nifty PSU..."), so on the sector panel
    # and every pre-market panel the row was identified by the smallest type on
    # the card - 2026 data-slide practice is the opposite ("labels carrying
    # meaning are content, not decoration: set them at least as large as your
    # captions"), and the value is already printed on its bar, so the label is
    # the only thing naming the row. The column now widens to whatever the
    # panel's longest label needs at its full 20 px, capped at 118 px, and the
    # track gives up exactly that many pixels off its right end (the panel's
    # right edge, the 92 px value room and the row pitch do not move). A panel
    # whose labels already fitted 86 px computes a 0 px shift and renders
    # byte-identical, so FII/DII, Nov/Oct, Sensex/Nifty and every short-label
    # panel keep every pixel they shipped with.
    # v2.18: the label size is capped by the ROW height, the way the value
    # already is. A 5-6 bar panel has 22 px rows, where a 20 px label collides
    # with the row beneath it, so those keep the 16 px their long labels
    # effectively shipped at before (only the truncation goes away); every
    # other panel keeps the shipped 20 px, including a 4-bar panel whose chart
    # was lifted a few pixels by the v2.13 stack fit.
    _lab_size = 20 if row >= 24 else 16
    _lf20 = F("Medium", _lab_size)
    _lab_need = max([_lf20.getbbox(str(_b.get("label", "")))[2] for _b in bars] or [0])
    _lab_w = 86 if _lab_need <= 86 else min(118, _lab_need)
    _shift = _lab_w - 86
    _track_x = M + 120 + _shift
    track_w = W - M - 300 - _shift
    # v2.14 (14/12/2026): a bar carrying a MINUS now points the other way.
    # Every bar used to be sized |value - baseline| and grown to the RIGHT of
    # one origin, so on the FII/DII panel - the chart we ship most often, on
    # every wrap - a -10,230 crore outflow drew as a full bar heading the same
    # way as a +14,879 crore inflow, and only the colour and the printed minus
    # told them apart. The panel read backwards. When the rows straddle zero
    # the plot now carries a zero axis at its midpoint: positives grow right,
    # negatives grow left, both scaled off the same |delta| maximum, and each
    # value prints at the tip of its own bar. Only a panel measured from zero
    # with rows on BOTH sides is re-laid; an all-positive or all-negative
    # panel (every index-close chart, every one-way flow) keeps the shipped
    # geometry and renders byte-identical.
    _bs = float(base) if base is not None else 0.0
    _dl = [float(b.get("value", 0)) - _bs for b in bars]
    _mixed = (not _bs and any(x < 0 for x in _dl) and any(x > 0 for x in _dl))
    _zero_x = _track_x + track_w // 2
    _half = track_w // 2
    if bars:
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ld = ImageDraw.Draw(lay)
        if not _mixed:
            ld.line([(_track_x - 1, y), (_track_x - 1, y + row * len(bars) - 8)],
                    fill=(255, 255, 255, 44), width=2)
        for _i in range(len(bars)):
            _yy = y + _i * row
            ld.rounded_rectangle([_track_x, _yy, _track_x + track_w, _yy + row - 10], 6,
                                 fill=(255, 255, 255, 13))
        img.alpha_composite(lay); d = ImageDraw.Draw(img)
    for _bi, b in enumerate(bars):
        v = float(b.get("value", 0))
        raw = abs(_dl[_bi])
        bw = max(14, int((_half if _mixed else track_w) * raw / mx))
        # bar span: same origin for every one-way panel (byte-identical), the
        # zero axis for a two-way one - negatives to its left, positives right
        if _mixed and _dl[_bi] < 0:
            _bx0, _bx1 = _zero_x - bw, _zero_x
        elif _mixed:
            _bx0, _bx1 = _zero_x, _zero_x + bw
        else:
            _bx0, _bx1 = _track_x, _track_x + bw
        col = (255, 92, 92) if v < 0 else acc
        # v2.16: a supporting bar steps back; the key bar keeps full saturation.
        # `col` itself is untouched, so every printed value keeps its semantic
        # colour (accent for a gain, red for a loss) exactly as shipped.
        _bcol = col if _bi == _key_i else mute_bar(col)
        # v2.2 (28/11/2026): a label was hard-cut at 8 characters with no
        # ellipsis, so "Bank Nifty" shipped as "Bank Nif". It now shrinks to
        # 17 px, then ellipsizes, and the 8-char cut is gone.
        lab = str(b.get("label", ""))
        lf = F("Medium", _lab_size)
        while lf.size > 16 and lf.getbbox(lab)[2] > _lab_w:
            lf = F("Medium", lf.size - 1)
        if lf.getbbox(lab)[2] > _lab_w:
            while lab and lf.getbbox(lab + "\u2026")[2] > _lab_w:
                lab = lab[:-1]
            lab = lab.rstrip(" .,-") + "\u2026"
        d.text((M + 26, y + 2), lab, font=lf, fill=(210, 216, 228, 255))
        _deep = pal["deep"] if v >= 0 else (176, 28, 28)
        _bdeep = _deep if _bi == _key_i else mute_bar(_deep)
        _bm = Image.new("L", (W, H), 0)
        ImageDraw.Draw(_bm).rounded_rectangle([_bx0, y, _bx1, y + row - 10], 6, fill=255)
        _g = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        _gd = ImageDraw.Draw(_g)
        _y1 = y + row - 10
        for _yy in range(y, _y1 + 1):
            _t = (_yy - y) / max(1, _y1 - y)
            _gd.line([(0, _yy), (W, _yy)], fill=lerp(_bcol, _bdeep, 0.45 * _t) + (235,))
        _g.putalpha(_bm)
        img.alpha_composite(_g); d = ImageDraw.Draw(img)
        # v2.7 (03/12/2026): the chart's own numbers were the SMALLEST type on
        # the card (SemiBold 20) even though they are the whole point of the
        # panel - 2026 short-form finance practice is "the number in the bold
        # face, printed on its bar, with a unit and a period". The value now
        # takes the point hero's relationship to body text: Bold, one step up
        # (22 px against the 20 px label), centred on its bar rather than
        # floating at the row top, and clamped to a 26 px inset inside the
        # glass so a long display ("-1,29,579") can never touch the edge - it
        # shrinks first, and never below 17 px. Size is also capped by the row
        # height so a 6-bar panel cannot let the value spill into the next row.
        # v2.11 (11/12/2026): the panel's numbers take one more step up, and a
        # long display is printed ON its bar instead of shrinking to nothing.
        # Two measured problems: (a) on a 2-3 bar panel the row is 38 px tall,
        # so a 22 px value was still under the point body's 29 px even though
        # the value is the panel's whole point - it now goes to 24 px when the
        # row can hold it (>= 34 px, i.e. 2-3 bars), while 4-6 bar panels keep
        # the old cap and render byte-identical; (b) when the display was wider
        # than the room right of a full-length bar ("+1,29,579" on the longest
        # bar) the old shrink loop collapsed it all the way to 17 px to keep it
        # outside the bar, which put the panel's most important figure at the
        # smallest size on the card. Ranked-bar practice is "print each value
        # on its bar", so when the bar itself is long enough to hold the text
        # (>= width + 24 px padding) the value is drawn INSIDE its own bar, at
        # full size, in the bar's own on-colour: the tone's `on` on the accent
        # (measured 5.78:1 bearish to 9.75:1 bullish against the mid-gradient)
        # and white on the loss red (3.64:1, AA for 24 px bold large text).
        # Bar geometry, label column, row pitch and the
        # outside-the-bar position are untouched, so no bar or row can move.
        _vtxt = numdash(str(b.get("display", "")))
        _vmax = (W - M) - 26
        _vcap = 24 if row >= 34 else 22
        _vin = False
        _vf = F("Bold", max(17, min(_vcap, row - 4)))
        if _mixed:
            # a two-way panel prints its value at the TIP of its own bar:
            # inside the bar when the bar can hold it, otherwise just outside
            # that tip (right of a positive bar, left of a negative one)
            # only when the bar is TALL enough to hold the type: a 6-bar panel
            # has 12 px bars under an 18 px value, and printing the value
            # inside one smears it across the row (measured on the 6-bar
            # sector panel) - those rows keep the value outside the tip
            if row >= 30 and (_bx1 - _bx0) >= _vf.getbbox(_vtxt)[2] + 24:
                _vin = True
        elif ((_bx1 + 12) + _vf.getbbox(_vtxt)[2] > _vmax
                and bw >= _vf.getbbox(_vtxt)[2] + 24):
            _vin = True
        else:
            while _vf.size > 17 and (_bx1 + 12) + _vf.getbbox(_vtxt)[2] > _vmax:
                _vf = F("Bold", _vf.size - 1)
        _vw = _vf.getbbox(_vtxt)[2]
        # v2.24 (25/12/2026): a two-way panel whose longest bar fills its whole
        # half of the track has NO room outside its tip. The v2.14 placement
        # clamped the outside slot to the label column's right edge (M + 124)
        # and kept the semantic ink, so on a 4-bar mixed panel the key row's
        # value landed 4 px INSIDE its own bar in the bar's own red - measured
        # on the 4-bar sector panel, "-1.9%" printed at 186 px over a bar that
        # starts at 182 px, red on red, unreadable. The value now takes the
        # documented inside-the-bar treatment (14 px inset, on-bar ink) when the
        # outside slot does not exist AND the bar can hold the type AND the row
        # is tall enough for it (bar height >= cap height) - so a 6-bar panel,
        # whose 12 px bars sit under an 18 px value, keeps the shipped outside
        # position untouched, and every row that has room outside is unchanged.
        if (not _vin) and _mixed:
            _out_x = (_bx0 - 12 - _vw) if _dl[_bi] < 0 else (_bx1 + 12)
            if ((_out_x < M + 124 + _shift or _out_x + _vw > _vmax)
                    and row >= 28                       # a 5-6 bar panel keeps v2.16's outside value
                    and (_bx1 - _bx0) >= _vw + 24
                    and (row - 10) >= int(_vf.size * 0.72)):
                _vin = True
        # v2.16: a muted supporting bar is darker than the accent, so the tone's
        # `on` colour (built for the full accent) can fall under 3:1 on it. The
        # key bar keeps the shipped colour; a supporting bar takes whichever of
        # the two reads better on its own fill. Font, size and x are untouched
        # - only the ink colour can change. (Computed once here because the
        # v2.24 fallback below needs the same ink.)
        if _bi == _key_i:
            _onbar = (255, 255, 255, 255) if v < 0 else on + (255,)
        else:
            _mid = lerp(_bcol, _bdeep, 0.225)
            _onbar = ((255, 255, 255, 255)
                      if _contrast((255, 255, 255), _mid) >= _contrast(on, _mid)
                      else on + (255,))
        if _vin:
            # the inside value sits at its documented 14 px inset from the bar's
            # own end (the shipped arithmetic used M+132, i.e. 2 px past the
            # bar end, so a one-way panel's inside value shifts 12 px left into
            # the inset the v2.11 note already promised - the bar, row and label
            # column do not move)
            _vx = (_bx0 + 14) if (_mixed and _dl[_bi] < 0) else (_bx1 - _vw - 14)
            _vcol = _onbar
        else:
            if _mixed and _dl[_bi] < 0:
                _vx = max(_bx0 - 12 - _vw, M + 124 + _shift)
            else:
                _vx = min(_bx1 + 12, _vmax - _vw)
            # v2.19: a supporting row's outside value steps back with its bar.
            _vcol = (col if _bi == _key_i else mute_ink(col)) + (255,)
            # v2.24: on a 5-6 bar two-way panel the value is too tall for its
            # 12 px bar, so it keeps the shipped outside position - but when
            # that position clamps onto the bar itself, the semantic ink is
            # the bar's own colour. The ink alone changes (nothing moves).
            if _mixed and _vx < _bx1 and _vx + _vw > _bx0:
                _vcol = _onbar
        d.text((_vx, y + (row - 10) / 2), _vtxt, font=_vf, fill=_vcol, anchor="lm")
        y += row
    if _mixed:
        # the zero axis is drawn LAST: every two-way row starts or ends on it,
        # so an axis laid down before the bars was covered at every single row
        # and the midpoint the lengths are measured from was invisible. It now
        # runs a few pixels past the first and last row and sits over the bar
        # edges, which is what makes "left = money out, right = money in" read
        # at a glance. One-way panels never reach this branch.
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(lay).line([(_zero_x, top + 50),
                                  (_zero_x, top + 56 + row * len(bars) - 6)],
                                 fill=(255, 255, 255, 92), width=2)
        img.alpha_composite(lay); d = ImageDraw.Draw(img)
    if _note_y is not None and _note_f is not None:
        # v2.28: the source note sits on the panel's own foot, left-aligned
        # with the chart title, in the baseline caption's quiet grey.
        d.text((M + 26, _note_y), _note, font=_note_f, fill=(168, 176, 190, 255))
    return img


# ---------------- helpers ----------------
# v2.12 (12/12/2026): a figure never loses its currency, or its unit, to a
# line break. Number-legibility guidance for short-form finance is explicit -
# keep the number and its unit together on one line, and never leave the
# currency on one line with the amount on the next - because the reader has to
# stop and re-attach the two at the exact moment the card wants the figure
# noticed. The greedy wrap broke anywhere, so a real bullion point shipped as
# "Gold at Rs 1,31,092 per 10 grams and silver at Rs / 1,57,647 a kilogram",
# with the rupee sign closing line 1 and its amount opening line 2.
CURRENCY_TOK = {"Rs", "Rs.", "\u20b9", "$", "US$", "\u20ac", "\u00a3",
                "USD", "EUR", "GBP"}
UNIT_TOK = {"crore", "crores", "cr", "lakh", "lakhs", "lac", "billion", "bn",
            "million", "mn", "trillion", "tn", "gram", "grams", "kg", "bps",
            "paise"}


def _has_digit(tok):
    return any(c.isdigit() for c in tok)


def _groups(words):
    """Token groups that must not be split by a line break: currency + figure,
    figure + unit (both steps chain, so "Rs 1,57,647 crore" is one group)."""
    out, i = [], 0
    while i < len(words):
        g = [words[i]]
        while i + 1 < len(words) and (g[-1] in CURRENCY_TOK or
                                      (_has_digit(g[-1]) and words[i + 1] in UNIT_TOK)):
            i += 1
            g.append(words[i])
        out.append(g)
        i += 1
    return out


def _greedy(items, font, maxw):
    """Greedy fill of `items` (each a list of tokens) into `maxw`-wide lines."""
    lines, cur = [], []
    for it in items:
        if font.getbbox(" ".join(cur + it))[2] <= maxw or not cur:
            cur.extend(it)
        else:
            lines.append(" ".join(cur)); cur = list(it)
    if cur:
        lines.append(" ".join(cur))
    return lines


def wrap(text, font, maxw):
    words = text.split()
    plain = _greedy([[w] for w in words], font, maxw)
    groups = _groups(words)
    if len(groups) == len(words):
        return plain            # no currency/figure/unit pair: unchanged
    if any(font.getbbox(" ".join(g))[2] > maxw for g in groups):
        return plain            # a group wider than the line: leave it greedy
    kept = _greedy(groups, font, maxw)
    # line COUNT can never rise, so no block moves and no point starts being
    # cut differently - if honouring the rule would need another line, the
    # greedy result wins and the spec renders exactly as it does today.
    return kept if len(kept) <= len(plain) else plain


def wrap_balanced(text, font, maxw):
    """wrap() for the two-line captions, with the orphan removed (v2.10).

    08/12/2026: `wrap()` is greedy, so the beat card's label and the send
    card's `to` line broke wherever the last word landed and left a short
    tail - the sample that prompted this shipped "points on 07/12/2026, the
    second straight up / day", one 60 px word alone on line 2. A one-word
    second line reads slower (the eye re-enters the line for a single word)
    and looks unset on the two frames the viewer sits on for 4 s and 3.5 s.
    Short-form typography practice is to balance a two-line caption so both
    lines carry similar weight. The rule here is deliberately conservative:

      * a greedy wrap that is ALREADY one line, or that needs three or more
        lines, is returned untouched - the line COUNT can never change, so
        no block can move and no point can start being cut differently;
      * only when the tail is narrower than 55 % of the widest line do we
        re-break at the word boundary that minimises the width difference;
      * every candidate break must still fit `maxw` on both lines, and if no
        balanced break fits, the greedy result is kept.

    Same font, same size, same start y, same line count - only the break point
    moves, so the layout cannot shift.
    """
    lines = wrap(text, font, maxw)
    if len(lines) != 2:
        return lines
    widest = max(font.getbbox(l)[2] for l in lines) or 1
    if font.getbbox(lines[1])[2] >= 0.55 * widest:
        return lines
    words = text.split()
    # v2.12 (12/12/2026): the re-break may not fall inside a currency/figure/
    # unit group either, or balancing a caption would undo the wrap() rule one
    # line above it ("Rs 1,272.32 crore" split across the two lines).
    cuts, acc = set(), 0
    for g in _groups(words):
        acc += len(g)
        cuts.add(acc)
    best = None
    for k in range(1, len(words)):
        if k not in cuts:
            continue
        a, b = " ".join(words[:k]), " ".join(words[k:])
        wa, wb = font.getbbox(a)[2], font.getbbox(b)[2]
        if wa > maxw or wb > maxw:
            continue
        score = abs(wa - wb)
        if best is None or score < best[0]:
            best = (score, [a, b])
    return best[1] if best else lines


def glass(img, box, r=26, fill_a=20, border_a=46, shadow=True):
    x0, y0, x1, y1 = box
    if shadow:
        sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(sh).rounded_rectangle([x0 + 4, y0 + 10, x1 + 4, y1 + 14], r, fill=(0, 0, 0, 120))
        img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(16)))
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ld = ImageDraw.Draw(lay)
    ld.rounded_rectangle(box, r, fill=(255, 255, 255, fill_a))
    ld.rounded_rectangle(box, r, outline=(255, 255, 255, border_a), width=2)
    ld.line([(x0 + r, y0 + 2), (x1 - r, y0 + 2)], fill=(255, 255, 255, 60), width=2)
    img.alpha_composite(lay)
    return img

def chip(img, box, text, font, pal, r=16):
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(lay).rounded_rectangle(box, r, fill=pal["accent"] + (255,))
    img.alpha_composite(lay)
    d = ImageDraw.Draw(img)
    d.text(((box[0] + box[2]) // 2, (box[1] + box[3]) // 2), text, font=font,
           fill=pal["on"], anchor="mm")

def icon_badge(img, cx, cy, kind, pal):
    r = 39
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ld = ImageDraw.Draw(lay)
    ld.ellipse([cx - r, cy - r, cx + r, cy + r], fill=pal["accent"] + (26,),
               outline=pal["accent"] + (110,), width=2)
    img.alpha_composite(lay)
    d = ImageDraw.Draw(img)
    acc, wht = pal["accent"] + (255,), (255, 255, 255, 235)
    if kind == "chart":
        d.rounded_rectangle([cx - 22, cy - 17, cx + 22, cy + 11], 5, outline=wht, width=3)
        d.line([(cx, cy + 11), (cx, cy + 20)], fill=wht, width=3)
        d.line([(cx - 11, cy + 20), (cx + 11, cy + 20)], fill=wht, width=3)
        for dx, top, bot, col in [(-11, -4, 6, acc), (-2, -10, 2, wht), (8, -6, 8, acc)]:
            d.line([(cx + dx, cy + top), (cx + dx, cy + bot)], fill=col, width=3)
    elif kind in ("cal-x", "cal-tick"):
        d.rounded_rectangle([cx - 20, cy - 15, cx + 20, cy + 20], 6, outline=wht, width=3)
        d.line([(cx - 20, cy - 3), (cx + 20, cy - 3)], fill=wht, width=3)
        d.line([(cx - 10, cy - 22), (cx - 10, cy - 13)], fill=wht, width=3)
        d.line([(cx + 10, cy - 22), (cx + 10, cy - 13)], fill=wht, width=3)
        if kind == "cal-x":
            d.line([(cx - 8, cy + 3), (cx + 8, cy + 17)], fill=acc, width=4)
            d.line([(cx + 8, cy + 3), (cx - 8, cy + 17)], fill=acc, width=4)
        else:
            tick = (70, 230, 140, 255) if pal["on"] != (28, 8, 8) else acc
            d.line([(cx - 8, cy + 9), (cx - 2, cy + 15)], fill=tick, width=4)
            d.line([(cx - 2, cy + 15), (cx + 9, cy + 2)], fill=tick, width=4)
    elif kind == "chat":
        d.rounded_rectangle([cx - 20, cy - 15, cx + 20, cy + 11], 8, outline=wht, width=3)
        d.polygon([(cx - 8, cy + 11), (cx - 2, cy + 11), (cx - 10, cy + 20)], fill=wht)
        for dx in (-9, 0, 9):
            d.ellipse([cx + dx - 2, cy - 4, cx + dx + 2, cy + 1], fill=acc)
    elif kind == "phone":
        # a real receiver (v2.2, 27/11/2026). The old drawing was two nested arcs,
        # which read as a wifi / speaker wave rather than a phone - and this is the
        # glyph in the contact box that sits on EVERY slide. Now a curved handset:
        # a thin swept handle with two round ends, built on its own layer and
        # rotated -42 deg so it reads as a phone at badge size (thicker handles
        # were tried and read as a dumbbell). All white, like the bell.
        L = 68
        lay = Image.new("RGBA", (L, L), (0, 0, 0, 0))
        ld = ImageDraw.Draw(lay)
        ox = oy = 34
        rr = 19
        ld.arc([ox - rr, oy - rr, ox + rr, oy + rr], 196, 344, fill=wht, width=10)
        for a in (196, 344):
            px = ox + rr * math.cos(math.radians(a))
            py = oy + rr * math.sin(math.radians(a))
            ld.ellipse([px - 9.5, py - 9.5, px + 9.5, py + 9.5], fill=wht)
        lay = lay.rotate(-42, resample=Image.BICUBIC, center=(34, 34))
        img.alpha_composite(lay, (int(cx - L / 2), int(cy - L / 2)))
        d = ImageDraw.Draw(img)
    elif kind == "rupee":
        d.text((cx, cy - 1), "\u20b9", font=F("Bold", 40), fill=wht, anchor="mm")
    elif kind == "percent":
        d.text((cx, cy - 1), "%", font=F("Bold", 38), fill=wht, anchor="mm")
    elif kind == "shield":
        d.polygon([(cx, cy - 22), (cx + 18, cy - 14), (cx + 18, cy + 6), (cx, cy + 22),
                   (cx - 18, cy + 6), (cx - 18, cy - 14)], outline=wht, width=3)
        d.line([(cx - 7, cy + 1), (cx - 2, cy + 7)], fill=acc, width=4)
        d.line([(cx - 2, cy + 7), (cx + 8, cy - 7)], fill=acc, width=4)
    elif kind == "piggy":
        d.ellipse([cx - 20, cy - 12, cx + 18, cy + 14], outline=wht, width=3)
        d.ellipse([cx + 12, cy - 4, cx + 24, cy + 6], outline=wht, width=3)
        d.line([(cx - 10, cy + 14), (cx - 10, cy + 20)], fill=wht, width=3)
        d.line([(cx + 6, cy + 14), (cx + 6, cy + 20)], fill=wht, width=3)
        d.line([(cx - 12, cy - 12), (cx - 4, cy - 20)], fill=wht, width=3)
        d.ellipse([cx + 3, cy - 5, cx + 7, cy - 1], fill=acc)
    elif kind == "coins":
        for i, dy in enumerate((10, 0, -10)):
            d.ellipse([cx - 16, cy + dy - 7, cx + 16, cy + dy + 7],
                      outline=wht if i else acc, width=3)
    elif kind == "bank":
        d.polygon([(cx, cy - 22), (cx + 20, cy - 10), (cx - 20, cy - 10)], outline=wht, width=3)
        for dx in (-12, 0, 12):
            d.line([(cx + dx, cy - 6), (cx + dx, cy + 12)], fill=wht, width=3)
        d.line([(cx - 20, cy + 18), (cx + 20, cy + 18)], fill=acc, width=3)
    elif kind == "warn":
        d.polygon([(cx, cy - 20), (cx + 21, cy + 15), (cx - 21, cy + 15)], outline=wht, width=3)
        d.line([(cx, cy - 6), (cx, cy + 3)], fill=acc, width=4)
        d.ellipse([cx - 2, cy + 8, cx + 2, cy + 12], fill=acc)
    elif kind == "up":
        # v2.22 (22/12/2026): the up/down arrows are the two glyphs v2 ships
        # most (every gain and every fall), and both drew as a WIDE open
        # chevron plus a thin accent stick: the wings spanned 32 px against a
        # 24 px head, the 4 px shaft was drawn in the tone accent, and it met
        # the chevron at its apex - so the one solid stroke in the glyph landed
        # exactly where the head joins and SPLIT it. At badge size the mark read
        # as a "V" with a coloured line stuck in it, not as an arrow, on the two
        # icons that carry the direction of the whole post. Each is now one
        # arrow: a 5 px white shaft that runs INTO a filled white triangular
        # head (22 px wide, 13 px tall - the head-to-shaft ratio of a stock
        # icon set), all white like the bell and the handset, so the direction
        # reads at a glance and nothing is split. The accent still owns the
        # badge ring and its wash; only the glyph itself changed.
        d.line([(cx, cy + 20), (cx, cy - 8)], fill=wht, width=5)
        d.polygon([(cx, cy - 21), (cx + 11, cy - 7), (cx - 11, cy - 7)], fill=wht)
    elif kind == "down":
        d.line([(cx, cy - 20), (cx, cy + 8)], fill=wht, width=5)
        d.polygon([(cx, cy + 21), (cx + 11, cy + 7), (cx - 11, cy + 7)], fill=wht)
    elif kind == "star":
        for i in range(8):
            a = math.radians(45 * i)
            d.line([(cx, cy), (cx + 20 * math.cos(a), cy + 20 * math.sin(a))], fill=acc, width=3)
        d.ellipse([cx - 4, cy - 4, cx + 4, cy + 4], fill=wht)
    elif kind == "dot":
        d.ellipse([cx - 5, cy - 5, cx + 5, cy + 5], fill=acc)
    elif kind == "bell":
        d.arc([cx - 14, cy - 16, cx + 14, cy + 12], 180, 360, fill=wht, width=4)
        d.line([(cx - 14, cy - 2), (cx - 14, cy + 6)], fill=wht, width=4)
        d.line([(cx + 14, cy - 2), (cx + 14, cy + 6)], fill=wht, width=4)
        d.line([(cx - 16, cy + 6), (cx + 16, cy + 6)], fill=wht, width=4)
        d.ellipse([cx - 3, cy + 9, cx + 3, cy + 15], fill=wht)

# ---------------- render ----------------
def fit_lines(words, maxw, style, size, minimum=44, cuts=None):
    """pick the split (and size) that keeps 2 balanced lines inside maxw

    v2.15 (15/12/2026): `cuts` limits the candidate break points, so the
    headline can be laid out without splitting a currency/figure/unit group.
    None (the default) keeps the old every-boundary behaviour.
    """
    best = None
    for k in range(1, len(words)):
        if cuts is not None and k not in cuts:
            continue
        l1, l2 = " ".join(words[:k]), " ".join(words[k:])
        s = size
        while s >= minimum:
            f = F(style, s)
            if f.getbbox(l1)[2] <= maxw and f.getbbox(l2)[2] <= maxw:
                break
            s -= 2
        if s < minimum:
            continue
        score = max(F(style, s).getbbox(l1)[2], F(style, s).getbbox(l2)[2]) - s * 0.6
        if best is None or score < best[0]:
            best = (score, k, s)
    if best:
        _, k, s = best
        return " ".join(words[:k]), " ".join(words[k:]), s
    return " ".join(words), "", minimum


ICON_RULES = [
    ("up",       ("rally", "gains", "surge", "record high", "jumped", "rose", "up ", "bought")),
    ("down",     ("fall", "fell", "crash", "slide", "slipped", "down ", "sold")),
    ("rupee",    ("rupee", "paise", "salary", "income", "emi", "cost", "premium",
                  "budget", "sip amount")),
    ("percent",  ("interest", "return", "rate", "cagr", "yield", "tax rate", "inflation")),
    ("shield",   ("insurance", "cover", "term plan", "protection", "policy", "claim")),
    ("piggy",    ("saving", "emergency fund", "goal", "invest monthly", "sip")),
    ("coins",    ("gold", "silver", "commodity", "mcx", "bullion", "copper", "crude")),
    ("bank",     ("bank", "fd", "fixed deposit", "loan", "credit", "rbi", "nbfc")),
    ("warn",     ("risk", "warning", "penalty", "careful", "trap", "hidden charge", "delay")),
    ("cal-x",    ("holiday", "market closed", "closed for", "no trading", "shut",
                  "no pay", "pause", "not there")),
    ("cal-tick", ("reopen", "resume", "lands", "arrive", "next day", "wednesday", "settles")),
    ("chart",    ("settle", "cycle", "t+", "trade", "chart", "index", "nifty", "sensex",
                  "market", "nav", "fund", "price", "crore", "lakh", "%")),
]

def pick_icon(text, default="star"):
    """score every icon rule against the point's own words, highest score wins.

    v2.10 (06/12/2026): a TIE now goes to the icon whose keyword appears
    EARLIEST in the point, not to the rule that sits higher in ICON_RULES.
    The old tie-break followed table order ("up" before "down"), so a point
    that led with net SELLING drew an up arrow as long as the word "bought"
    appeared later in the sentence ("FIIs net sold Rs 456 crore, DIIs bought
    Rs 743 crore" -> up), which contradicts the text. The renderer already
    treats the FIRST figure in a point as its hero, so the icon follows the
    point's first signal too. The cal-x key list also drops the bare word
    "closed", which fired on every market close ("Sensex closed 429.57 pts
    higher" drew a calendar with a cross - a holiday glyph on a rally) and
    now needs an actual closure phrase.
    """
    t = text.lower()
    # An explicit closure phrase beats every score: "market is closed on
    # Monday for a holiday" would otherwise lose the calendar glyph to the
    # word "market" (which also feeds the chart rule) and draw a bar panel on
    # a holiday post. A reopen/resume word in the same point keeps cal-tick.
    if (any(k in t for k in ("holiday", "market closed", "closed for", "no trading",
                             "shut", "no pay"))
            and not any(k in t for k in ("reopen", "resume", "opens", "settles"))):
        return "cal-x"
    best, best_score, best_chart, best_pos = default, 0, False, len(t) + 1
    for name, keys in ICON_RULES:
        hits = [t.find(k) for k in keys if k in t]
        if not hits:
            continue
        score, pos, is_chart = len(hits), min(hits), name == "chart"
        better = score > best_score
        if score == best_score:
            # a specific glyph beats the generic chart on a tie, then the
            # earliest keyword wins
            better = (best_chart and not is_chart) or (is_chart == best_chart and pos < best_pos)
        if better:
            best, best_score, best_chart, best_pos = name, score, is_chart, pos
    return best


def numdash(s):
    """A hyphen BETWEEN two figures is a RANGE (en dash); one that LEADS a
    figure is a MINUS (U+2212). v2.23 (24/12/2026).

    Every numeric token used to take the real minus sign for any hyphen, so
    "25,100-25,000" and "4.00-4.25%" (the Fed's target range, on the
    geopolitics card) printed as "25,100\u221225,000" and "4.00\u22124.25%" -
    a subtraction, not a range, and the wider minus glyph made the two numbers
    look like one signed figure. The rule now follows the typography: a dash
    with a digit on BOTH sides is a range (U+2013, the same width as a minus
    on Poppins Medium 29 px: measured 20.53 vs 16.97 for the hyphen), anything
    else keeps the true minus (negative figures, "-2,000" in a chart, the beat
    card's sign). Widths only: the en dash is 3.6 px wider than the hyphen at
    29 px and the point card keeps 14 px of right-hand slack, the chart value
    is positioned from its own bbox, and the hero-bump fit test measures the
    transformed word - so no line can reflow or leave its card.
    """
    if "-" not in s:
        return s
    out = []
    for i, ch in enumerate(s):
        if ch != "-":
            out.append(ch)
            continue
        prev_d = i > 0 and s[i - 1].isdigit()
        next_d = i + 1 < len(s) and s[i + 1].isdigit()
        out.append("\u2013" if (prev_d and next_d) else "\u2212")
    return "".join(out)


def lit_text(img, xy, word, font, acc, deep, ramp=0.45, halo_a=0.26):
    """Draw one word as a LIT figure: tone gradient + a very soft halo.

    v2.9 (05/12/2026): the beat card has drawn its figure as a lit numeral
    since v2.3 (29/11/2026) - accent at the top ramping 45 % toward the tone's
    deep shade at the baseline, with a faint accent halo behind it - but the
    point-card hero figure was still ONE FLAT accent fill, so the same number
    looked like two different design systems on the slide and on the beat.
    2026 short-form finance practice is a big-number callout as a *data
    graphic*, not a coloured word, and the point hero is the figure the viewer
    is meant to remember, so it now carries the beat card's own ramp at the
    same 45 % stop (every tone stays >= 5.2:1 against the plate, measured
    29/11/2026) with a quieter halo (0.26 vs the beat's 0.32) because at 29-34
    px a bright glow smears the glyph instead of lighting it.

    Purely additive: same font, same size, same (x, baseline) and the same
    advance width as the flat fill it replaces, so no line can reflow.
    Returns the (possibly rebuilt) ImageDraw for the caller.
    """
    W_, H_ = img.size
    mask = Image.new("L", (W_, H_), 0)
    ImageDraw.Draw(mask).text(xy, word, font=font, fill=255, anchor="ls")
    bb = mask.getbbox()
    if bb is None:
        return ImageDraw.Draw(img)
    halo = Image.new("RGBA", (W_, H_), acc + (255,))
    halo.putalpha(mask.filter(ImageFilter.GaussianBlur(max(6, int(font.size * 0.30))))
                  .point(lambda v: int(v * halo_a)))
    img.alpha_composite(halo)
    grad = Image.new("RGBA", (W_, H_), (0, 0, 0, 0))
    gd = ImageDraw.Draw(grad)
    y0, y1 = bb[1], bb[3]
    end = lerp(acc, deep, ramp)
    for y in range(y0, y1 + 1):
        gd.line([(0, y), (W_, y)],
                fill=lerp(acc, end, (y - y0) / max(1, y1 - y0)) + (255,))
    grad.putalpha(mask)
    img.alpha_composite(grad)
    return ImageDraw.Draw(img)


def lit_words(img, words, font, acc, deep, ramp=0.45, halo_a=0.26, anchor="la"):
    """Draw a GROUP of accent words as LIT figures: one soft halo + a tone ramp.

    v2.31 (01/01/2027): the hook card is the COVER (frame 0 of the film, the
    LinkedIn thumbnail and the Reel cover) and it is number-led by rule (v63),
    but its accent phrase - usually the figure the whole post is about - was
    the last flat accent fill left in the template. The beat card's figure has
    been a lit numeral since v2.3 (accent at the top ramping 45 % toward the
    tone's deep shade, faint accent halo behind it) and the point-card hero
    since v2.9, so the SAME number looked lit on the slide and on the beat and
    flat on the cover. It now carries the same ramp at the same 45 % stop with
    the same quiet 0.26 halo, so one figure treatment runs through all three
    cards.

    `words` is a list of (x, y, text) in the card's own drawing anchor
    (default "la" = the anchor hook_card has always used). The halo is built
    from ONE mask over the whole accent phrase - not one per word - so two
    adjacent accent words cannot double up their glow, and the ramp restarts
    per line so a two-line accent phrase does not darken on line 2. Same
    font, same size, same xy, same advance width as the flat fill it replaces:
    no word can move and no line can reflow.
    """
    W_, H_ = img.size
    mask = Image.new("L", (W_, H_), 0)
    md = ImageDraw.Draw(mask)
    for x, y, t in words:
        md.text((x, y), t, font=font, fill=255, anchor=anchor)
    if mask.getbbox() is None:
        return ImageDraw.Draw(img)
    # halo + ramp are built on their OWN transparent layer and composited in
    # one go, so the result does not depend on whether img is the opaque card
    # (hook_card) or the transparent text layer kinetic_hook.py composites
    # later: the still and the kinetic settle stay pixel-identical.
    lit = Image.new("RGBA", (W_, H_), (0, 0, 0, 0))
    halo = Image.new("RGBA", (W_, H_), acc + (255,))
    halo.putalpha(mask.filter(ImageFilter.GaussianBlur(max(6, int(font.size * 0.30))))
                  .point(lambda v: int(v * halo_a)))
    lit.alpha_composite(halo)
    end = lerp(acc, deep, ramp)
    grad = Image.new("RGBA", (W_, H_), (0, 0, 0, 0))
    gd = ImageDraw.Draw(grad)
    for y0 in sorted({y for _, y, _ in words}):
        lm = Image.new("L", (W_, H_), 0)
        ld = ImageDraw.Draw(lm)
        for x, y, t in words:
            if y == y0:
                ld.text((x, y), t, font=font, fill=255, anchor=anchor)
        b = lm.getbbox()
        if b is None:
            continue
        for yy in range(b[1], b[3] + 1):
            gd.line([(0, yy), (W_, yy)],
                    fill=lerp(acc, end, (yy - b[1]) / max(1, b[3] - b[1])) + (255,))
    grad.putalpha(mask)
    lit.alpha_composite(grad)
    img.alpha_composite(lit)
    return ImageDraw.Draw(img)


def draw_hook_words(img, plan, hf, acc, deep, sweep_x=None):
    """Draw the hook line onto `img` (RGBA): white words flat, accent words lit.

    Shared by hook_card() (the still cover) and scripts/kinetic_hook.py (the
    film's opening frames) so the settle still lands on exactly the still -
    the v2.8/v70 rule. `plan` is hook_plan()'s list of
    (line_top_y, word, x, is_accent). `sweep_x` (kinetic only) keeps the
    colour sweep working: an accent word whose centre is still to the right of
    the sweep stays white until the band crosses it.
    """
    accw, whites = [], []
    for ly, w, x, is_acc in plan:
        if is_acc and (sweep_x is None or sweep_x >= x + hf.getbbox(w)[2] / 2):
            accw.append((x, ly, w))
        else:
            whites.append((x, ly, w))
    # the whole line is built on ONE transparent layer and composited once, so
    # the still (drawn on the opaque card) and the kinetic frame (drawn on a
    # transparent layer that is composited later) land on the same pixels.
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    if accw:
        d = lit_words(lay, accw, hf, acc, deep)
    for x, ly, w in whites:
        d.text((x, ly), w, font=hf, fill=(255, 255, 255, 255))
    img.alpha_composite(lay)
    return ImageDraw.Draw(img)


def render(spec, out, reveal=3, show_cta=True, show_header=True, bands=None):
    # `bands` (29/12/2026): optional list - render() appends one
    # {"label", "top", "bottom"} box per text block it draws (headline,
    # subheadline, each point card, the chart panel, the question chip),
    # which is what read_along_v2.py spotlights through the 50 s hold.
    # Nothing is drawn differently and a caller that passes None gets the
    # exact same pixels.
    pal = TONES[spec.get("tone", "neutral")]
    acc, deep, on = pal["accent"], pal["deep"], pal["on"]
    # supporting figures: a quiet neutral, so ONE figure per point owns the
    # saturated tone accent (v2.1, 26/11/2026). A tint of the accent was tried
    # first and rejected - a lighter tint of the accent is BRIGHTER than the
    # accent, so the supporting numbers pulled the eye harder than the hero.
    acc2 = (205, 212, 224)
    img = background(acc, seed=sum(map(ord, spec["headline"])) & 0xFFFF)
    if spec.get("tone") == "festival" or spec.get("festival"):
        img = festival_layer(img, spec)
    d = ImageDraw.Draw(img)
    M = 62          # side margin
    CW = W - 2 * M  # content width

    # ---- header
    if show_header:
      try:
          logo = Image.open(LOGO_PATH).convert("RGBA").resize((58, 51), Image.LANCZOS)
          img.alpha_composite(logo, (M, 60)); hx = M + 74
      except Exception:
          hx = M + 6
      wf = F("SemiBold", 32)
      d.text((hx, 74), "ASSET RAMA", font=wf, fill=(255, 255, 255, 245))
      tw = wf.getbbox("ASSET RAMA")[2]
      d.line([(hx + tw + 24, 64), (hx + tw + 24, 108)], fill=(255, 255, 255, 85), width=2)
      tf, tag = F("Bold", 26), spec["tag"]
      tpw = tf.getbbox(tag)[2] + 44
      tx0 = hx + tw + 46
      lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
      ImageDraw.Draw(lay).rounded_rectangle([tx0, 60, tx0 + tpw, 110], 25, fill=acc + (255,))
      img.alpha_composite(lay); d = ImageDraw.Draw(img)
      d.text((tx0 + tpw / 2, 85), tag, font=tf, fill=on, anchor="mm")
      ff = F("SemiBold", 24)
      fpw = ff.getbbox("+ FOLLOW")[2] + 38
      lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
      ImageDraw.Draw(lay).rounded_rectangle([W - M - fpw, 60, W - M, 110], 23,
                                            fill=(255, 255, 255, 12), outline=acc + (200,), width=2)
      img.alpha_composite(lay); d = ImageDraw.Draw(img)
      d.text((W - M - fpw / 2, 85), "+ FOLLOW", font=ff, fill=acc + (255,), anchor="mm")

    # ---- headline (auto-fit, two lines, accent words coloured)
    head, hi = spec["headline"], spec.get("highlight", "")
    words = head.split()
    hiwords = hi.split() if hi else []
    hset = [h.strip(".,:;?!") for h in hiwords]
    # v2.15 (15/12/2026): the headline keeps a figure with its currency and unit.
    # The 12/12/2026 glue rule ("a figure never loses its currency or its unit
    # to a line break") was wired into wrap()/wrap_balanced() - the points, the
    # subheadline, the beat label, the send line and the hook - but the
    # HEADLINE has its own break logic (fit_lines, the accent split, the stub
    # rebalance) and never saw it, so a real wrap spec shipped
    # "A flat close, but Rs / 2,554 crore came in": the rupee token closing
    # line 1 and its amount opening line 2, on the LARGEST type on the card and
    # on the one figure the post is about. The headline now breaks only on a
    # `_groups()` boundary. A headline whose break is already legal keeps its
    # exact break, size and pixels, and if no legal two-line split fits at any
    # size the old result is kept, so nothing can move on its own.
    _cuts, _acc = set(), 0
    for _g in _groups(words):
        _acc += len(_g)
        _cuts.add(_acc)
    _cuts.discard(len(words))
    l1, l2, size = fit_lines(words, CW, "Bold", 68)
    if l2 and len(l1.split()) not in _cuts:
        _gl1, _gl2, _gls = fit_lines(words, CW, "Bold", 68, cuts=_cuts)
        if _gl2:
            print("note: headline break moved off a currency/figure split (%r / %r -> %r / %r)"
                  % (l1, l2, _gl1, _gl2), file=sys.stderr)
            l1, l2, size = _gl1, _gl2, _gls
    if hiwords:
        k = next((i for i, w in enumerate(words) if w.strip(".,:;?!") == hset[0]), None)
        if k is not None and k not in _cuts:
            k = None          # the accent split would cut a currency/figure pair
        if k:
            c1, c2 = " ".join(words[:k]), " ".join(words[k:])
            for s in range(68, 47, -2):
                f = F("Bold", s)
                if f.getbbox(c1)[2] <= CW and f.getbbox(c2)[2] <= CW:
                    l1, l2, size = c1, c2, s
                    break
            # v2.11 (09/12/2026): the accent split can leave a STUB. Splitting
            # the headline AT the accent word is what puts the accent phrase at
            # the start of line 2 (so the marker swipe has something to sit
            # under), but when the accent is word 2 that split puts one short
            # word alone on line 1 - "A / flat close, but the money moved" -
            # and when the accent is the closing phrase it leaves a one-word
            # tail on line 2. The headline is the largest type on the card, so
            # a stub there is the most expensive orphan in the template (the
            # same rule wrap_balanced applies to the 4 s and 3.5 s captions,
            # 08/12/2026, now applied to the biggest type). When the shorter
            # line is under 55 % of the longer one the headline re-breaks
            # through fit_lines, which already scores every break for balance.
            # A headline whose accent split was already balanced keeps its
            # exact break, size and pixel output, so nothing can move on its
            # own. The swipe below follows the accent run wherever it lands,
            # so the re-break cannot orphan the marker either.
            f = F("Bold", size)
            _w1, _w2 = f.getbbox(l1)[2], (f.getbbox(l2)[2] if l2 else 0)
            if _w2 and min(_w1, _w2) < 0.55 * max(_w1, _w2):
                _best = None
                for _k in sorted(_cuts):
                    _a, _b = " ".join(words[:_k]), " ".join(words[_k:])
                    _wa, _wb = f.getbbox(_a)[2], f.getbbox(_b)[2]
                    if _wa > CW or _wb > CW:
                        continue
                    _sc = abs(_wa - _wb)
                    if _best is None or _sc < _best[0]:
                        _best = (_sc, _a, _b)
                if _best and _best[2]:
                    print("note: headline rebalanced off the accent stub (%r / %r -> %r / %r)"
                          % (l1, l2, _best[1], _best[2]), file=sys.stderr)
                    l1, l2 = _best[1], _best[2]
    hf = F("Bold", size)
    y = 178

    def _swipe(run):
        # marker swipe under the accent run, at the run's own x (v2.11): it
        # used to start at the left margin and take the summed width of the
        # accent words, so it only lined up when the accent began its line.
        nonlocal d
        x0, x1 = run
        if x1 - 8 <= x0:
            return
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(lay).rounded_rectangle([x0, y + size + 8, x1 - 8, y + size + 20], 6,
                                              fill=acc + (230,))
        img.alpha_composite(lay); d = ImageDraw.Draw(img)

    for line in (l1, l2):
        if not line:
            continue
        x, run = M, None
        for w in line.split():
            is_hi = w.strip(".,:;?!") in hset
            adv = hf.getbbox(w + " ")[2]
            d.text((x, y), w, font=hf, fill=(acc if is_hi else (255, 255, 255)) + (255,))
            if is_hi:
                run = [x, x + adv] if run is None else [run[0], x + adv]
            elif run is not None:
                _swipe(run); run = None
            x += adv
        if run is not None:
            _swipe(run)
        y += int(size * 1.16)
    if bands is not None:
        _lt = y - int(size * 1.16)
        bands.append({"label": "headline", "top": 178 - 10,
                      "bottom": _lt + int(size * 1.02) + 8})

    # ---- subheadline
    sf = F("Medium", 30)
    sy = y + 26
    _sy0 = sy
    for line in wrap_balanced(spec["subheadline"], sf, CW)[:2]:
        d.text((M, sy), line, font=sf, fill=(184, 192, 206, 255)); sy += 42
    if bands is not None:
        bands.append({"label": "subheadline", "top": _sy0 - 6,
                      "bottom": sy - 42 + 42})

    # ---- three glass point cards
    cy = sy + 30
    has_chart = bool(spec.get("chart"))
    ch, gap = (92, 10) if has_chart else (134, 12)
    icons = spec.get("icons") or [pick_icon(p) for p in spec["points"][:3]]
    nf, pf = F("Bold", 25), F("Medium", 29)
    pfh = F("SemiBold", 34)   # hero figure size + weight (v2.6, 02/12/2026)
    for i, pt in enumerate(spec["points"][:3]):
        if i >= reveal:
            cy += ch + gap
            continue
        box = (M, cy, W - M, cy + ch)
        if bands is not None:
            bands.append({"label": "point %d" % (i + 1), "top": cy,
                          "bottom": cy + ch})
        img = glass(img, box); d = ImageDraw.Draw(img)
        chip(img, (M + 22, cy + (ch - 56) // 2, M + 22 + 56, cy + (ch - 56) // 2 + 56), "0%d" % (i + 1), nf, pal)
        d = ImageDraw.Draw(img)
        icon_badge(img, M + 146, cy + ch // 2, icons[i], pal)
        d = ImageDraw.Draw(img)
        d.line([(M + 198, cy + 26), (M + 198, cy + ch - 26)], fill=(255, 255, 255, 50), width=2)
        ty = cy + (24 if has_chart else 40)
        # ONE hero figure per point (v2.1, 26/11/2026): the FIRST number in the
        # point keeps the full tone accent, every later number in the same point
        # takes a lighter tint of that same accent. Before this, "Sensex
        # +1,502.29 pts (+1.82%) to 83,938.28" carried three equally bright
        # figures and the eye had no hero; the accent now marks only the figure
        # you want remembered (the v39 rule, applied to the point cards).
        fig_seen = 0
        # QC WARN (v2.2, 28/11/2026): a point that does not fit its allowed
        # lines used to be cut SILENTLY (a chart point lost its tail mid-
        # sentence). It still fits only the allowed lines - the layout must not
        # move - but it now says so, like hook_card.py does for a missing digit.
        _lines = wrap(pt, pf, CW - 240)
        _room = 1 if has_chart else 2
        if len(_lines) > _room:
            print("WARN: point %d needs %d lines, %d fit%s - CUT: %r"
                  % (i + 1, len(_lines), _room,
                     " (chart present: points must be ONE line ~45 chars)" if has_chart else "",
                     " ".join(_lines[_room:])), file=sys.stderr)
        else:
            # v2.22 (23/12/2026): a point never ends on a stub line. The three
            # point cards are the largest text block on the slide after the
            # headline and they were the one block still wrapped GREEDILY, so a
            # two-line point broke wherever the last word landed and left a
            # one-word tail - measured on shipped shapes, "Gold Rs 1,23,698 per
            # 10 g, down Rs 889 on the / day." (63 px tail against a 649 px
            # line), "Silver Rs 1,47,008 a kg, its third straight record /
            # close." (84 vs 660) and "Bullion funds took in Rs 2,140 crore in
            # the last four / weeks." (98 vs 712) - a single 29 px word alone on
            # line 2, on three cards the viewer reads for 50 s. The same defect
            # was fixed for the beat label, the send line and the subheadline in
            # v2.10 and for the headline in v2.15; the point cards never got it.
            # They now re-break through wrap_balanced(): only when the tail is
            # narrower than 55 % of the widest line, only at a legal
            # currency/figure/unit boundary, and only when both lines still fit
            # - and only when nothing is being cut, so a point that overruns its
            # allowed lines keeps the exact greedy text and the same CUT warning.
            # Same font, same size, same start y, same line COUNT: only the break
            # point moves, so no card can move and no line can start being cut
            # differently. A one-line point (every chart slide) is returned
            # untouched, so those slides render byte-identical.
            _lines = wrap_balanced(pt, pf, CW - 240)
        # v2.5 (01/12/2026): the hero figure now carries WEIGHT as well as
        # colour. 2026 finance-card practice is "the number in the bold face,
        # the change in the accent" - hierarchy from type weight, not colour
        # alone - and on a 4:5 card a hero only 2 px off the body size reads as
        # body text with a green word in it. The first figure of each point is
        # drawn at 34 px (body 29 px) on the SAME baseline, and only when the
        # line still fits the card width; otherwise it falls back to 29 px, so
        # no line can ever reflow or run into the card edge. Negative figures
        # also take the true minus sign (U+2212) here, not a hyphen - a hyphen
        # is short and easy to miss on a dark plate (same rule the beat card
        # has followed since v56).
        # v2.6 (02/12/2026): the hero now carries the WEIGHT too, not just the
        # colour and 5 px. It was drawn in Medium, so a point read as body text
        # with a coloured number in it; 2026 finance-card practice is "the number
        # in the bold face, the change in the accent colour" (weight first,
        # colour second), and the film's own beat figure is already Bold - the
        # point hero sat a whole weight step below it. It is now SemiBold, one
        # step under the beat card so the two never compete. Width cost is nil:
        # Poppins digits are the same advance width in Medium and SemiBold
        # (measured 02/12/2026: +0.0% on "537.94", +0.6% on "25,893.25"), so no
        # line that fitted before can now reflow, and the _bump fit test below
        # still guards every row.
        _plan = []
        for line in _lines[:_room]:
            row = []
            for word in line.split():
                w = numdash(word) if any(c.isdigit() for c in word) else word
                fig = any(c.isdigit() for c in w) or "\u20b9" in w or "%" in w
                if fig:
                    row.append((w, acc if fig_seen == 0 else acc2, fig_seen == 0, None))
                    fig_seen += 1
                else:
                    # v2.17 (17/12/2026): the point's BODY words are soft white,
                    # not pure white. They were #FFFFFF at 29 px while the hero
                    # figure - the number the point exists to make you remember -
                    # is the tone accent, which is DARKER: measured against the
                    # glass plate, the body sat at 18.4:1 and the hero at 6.1:1
                    # (bearish) to 10.8:1 (bullish). So the plainest words in
                    # every card out-shouted its own figure, which is the
                    # opposite of the 2026 dark-theme rule ("reserve the
                    # brightest treatment for the one number you want
                    # remembered"; pure-white body copy also glares/halates on
                    # a dark plate). The body now uses the template's OWN soft
                    # white, #E6EAF2 - the exact token the question strip has
                    # carried since v2 - measured 15.3:1 on the plate, still
                    # far above WCAG AA (4.5:1) for 29 px, and 2.5x the hero's
                    # floor, so nothing becomes hard to read. Colour only: same
                    # font, size, baseline and advance width, so no line can
                    # reflow and no block can move.
                    row.append((w, (230, 234, 242), False, None))
            # v2.25 (26/12/2026): a hero figure's own CURRENCY and UNIT step
            # down so the digits are the thing that is big. On the beat card
            # the currency word and the unit have been drawn at 0.4x white
            # since v2.2 ("Rs" small, "10,766" huge, "crore" small); on the
            # point cards the same figure shipped at one size, so "Rs 10,766
            # crore" read as three equal words and only the colour separated
            # the number. Short-form data-card guidance is the same: set the
            # units, labels and sources smaller so they support the figure
            # rather than compete with it. ONLY the hero figure's own prefix
            # (a currency token) and suffix (a unit token) are affected - a
            # supporting figure keeps its full-size prefix and unit, and a
            # point with no unit word renders byte-identical. Smaller type is
            # NARROWER, and the line breaks were already decided at 29 px, so
            # no line can reflow, no line count can change and no card can
            # move.
            for _j, (_w, _c, _h, _r) in enumerate(row):
                if not _h:
                    continue
                if _j and row[_j - 1][0] in CURRENCY_TOK:
                    row[_j - 1] = (row[_j - 1][0], (184, 192, 206), False, "cur")
                if _j + 1 < len(row) and row[_j + 1][0] in UNIT_TOK:
                    row[_j + 1] = (row[_j + 1][0], (184, 192, 206), False, "unit")
            _plan.append(row)
        _asc = pf.getmetrics()[0]
        _uf = F("SemiBold", 22)   # the hero figure's own currency / unit (v2.25)
        for row in _plan:
            _bump = False
            if any(h for _, _, h, _ in row):
                _bump = sum((pfh.getbbox(w + " ")[2] if h else
                             (_uf.getbbox(w + " ")[2] if r else pf.getbbox(w + " ")[2]))
                            for w, _, h, r in row) <= CW - 240
            x = M + 226
            for w, col, h, r in row:
                f = pfh if (h and _bump) else (_uf if r else pf)
                # v2.9 (05/12/2026): the hero figure is drawn LIT (tone ramp +
                # quiet halo) instead of a flat accent fill, the same treatment
                # the beat card's figure has carried since v2.3. Same xy, same
                # baseline, same advance - the layout cannot move.
                if h:
                    d = lit_text(img, (x, ty + _asc), w, f, acc, deep)
                else:
                    d.text((x, ty + _asc), w, font=f, fill=col + (255,), anchor="ls")
                x += f.getbbox(w + " ")[2]
            ty += 39
        cy += ch + gap

    # v2.13 (13/12/2026): the slide's disclaimer could leave the frame.
    # A chart-bearing slide ran 24 px past the bottom edge, so the second
    # compliance line ("Investments carry risk.") shipped cut in half - the
    # 188 px chart panel sits in the same vertical stack as the question chip,
    # the CTA, the contact boxes and the disclaimer, and nothing above it can
    # give way. The stack is now MEASURED before it is drawn: when it would
    # overrun, the lift comes out of the three gaps under the question chip
    # (never out of a drawn element's size), and only as a last resort out of
    # the chart panel's height. Every gap keeps its shipped value when there
    # is nothing to lift, so a slide that already fitted renders byte-identical.
    _df = F("Regular", 19)
    _dl = wrap(spec["disclaimer"], _df, CW + 20)[:2] or [""]
    _need = (len(_dl) - 1) * 24 + 22          # last baseline + one glyph box
    _gap_qc, _gap_cc, _gap_cd = 14, 20, 20    # chip(78)->CTA, CTA(92)->contacts, contacts->disclaimer
    _chart_h = 188
    _bottom = (cy + (6 + _chart_h if has_chart else 0) + 14 + 78 + _gap_qc
               + 92 + _gap_cc + 104 + _gap_cd + _need)
    _lift = _bottom - (H - 12)
    # The chart panel gives the first 12 px: its 2-3 bar rows stay >= 34 px, so
    # the 24 px value size of v2.11 is kept. The gaps then give 6/8/8 px, in
    # that order, and never below 8/12/12 - the question chip must not touch
    # the CTA pill. Only a still-overflowing spec shrinks the chart further.
    if _lift > 0 and has_chart:
        _t = min(_lift, 12); _chart_h -= _t; _lift -= _t
    if _lift > 0:
        _t = min(_lift, 6); _gap_qc -= _t; _lift -= _t
    if _lift > 0:
        _t = min(_lift, 8); _gap_cc -= _t; _lift -= _t
    if _lift > 0:
        _t = min(_lift, 8); _gap_cd -= _t; _lift -= _t
    if _lift > 0 and has_chart:
        _t = min(_lift, _chart_h - 150); _chart_h -= _t; _lift -= _t
    if _lift > 0:
        print("WARN: slide furniture overruns the frame by %d px - shorten the subheadline" % _lift)
    if has_chart:
        img = chart_panel(img, spec["chart"], pal, cy + 6, _chart_h)
        if bands is not None:
            bands.append({"label": "chart", "top": cy + 6,
                          "bottom": cy + 6 + _chart_h})
        cy += 6 + _chart_h
    # fixed furniture: contacts + disclaimer sit at the same spot in every frame
    qy = cy + 14
    if bands is not None:
        bands.append({"label": "question", "top": qy - 18, "bottom": qy + 96})
    by = qy + 78 + _gap_qc
    ky, kh = by + 92 + _gap_cc, 104
    img = glass(img, (M, ky, W / 2 - 12, ky + kh)); d = ImageDraw.Draw(img)
    icon_badge(img, M + 52, ky + kh / 2, "chat", pal); d = ImageDraw.Draw(img)
    d.text((M + 100, ky + 26), "Questions on any topic I cover?", font=F("Medium", 23), fill=(230, 234, 242, 255))
    d.text((M + 100, ky + 58), "Comment below or send a DM.", font=F("Medium", 23), fill=(230, 234, 242, 255))
    img = glass(img, (W / 2 + 12, ky, W - M, ky + kh)); d = ImageDraw.Draw(img)
    icon_badge(img, W / 2 + 64, ky + kh / 2, "phone", pal); d = ImageDraw.Draw(img)
    d.text((W / 2 + 112, ky + 22), "EDUCATIONAL QUERIES", font=F("Bold", 20), fill=acc + (255,))
    d.text((W / 2 + 112, ky + 46), "9049547427", font=F("Bold", 36), fill=(255, 255, 255, 255))
    df = F("Regular", 19)
    dy = ky + kh + _gap_cd
    for line in _dl:
        d.text((W / 2, dy), line, font=df, fill=(148, 156, 170, 235), anchor="ma")
        dy += 24

    if show_cta:
        # ---- question brush
        qf = F("Bold", 38)
        qw = min(qf.getbbox(spec["question"])[2] + 80, CW)
        lay = Image.new("RGBA", (qw + 40, 110), (0, 0, 0, 0))
        ImageDraw.Draw(lay).rounded_rectangle([20, 16, 20 + qw, 94], 18, fill=acc + (255,))
        lay = lay.rotate(-1.4, resample=Image.BICUBIC, expand=False)
        img.alpha_composite(lay, (int((W - qw) / 2) - 20, qy - 16)); d = ImageDraw.Draw(img)
        d.text((W / 2, qy + 39), spec["question"], font=qf, fill=on, anchor="mm")

        # ---- CTA pill
        box = [M + 34, by, W - M - 34, by + 92]
        grad = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        gd = ImageDraw.Draw(grad)
        for yy in range(box[1], box[3]):
            t = (yy - box[1]) / (box[3] - box[1])
            gd.line([(box[0], yy), (box[2], yy)], fill=lerp(acc, deep, t * 0.85) + (255,))
        mask = Image.new("L", (W, H), 0)
        ImageDraw.Draw(mask).rounded_rectangle(box, 46, fill=255)
        img.paste(grad, (0, 0), mask)
        d = ImageDraw.Draw(img)
        cf = F("Bold", 35)
        d.text((W / 2 - 24, by + 46), spec["cta"], font=cf, fill=on, anchor="mm")
        icon_badge(img, box[2] - 56, by + 46, "bell", dict(accent=on, deep=on, on=on))

    img.convert("RGB").save(out, quality=95)
    print("saved", out, "| reveal", reveal, "| cta", show_cta)



# ---------------- hook / beat / send cards ----------------
DISC = ("Views are personal and do not represent my employer. "
        "Educational only - not investment advice. Investments carry risk.")


def header_static(img, d, pal, tag):
    acc, on = pal["accent"], pal["on"]
    try:
        logo = Image.open(LOGO_PATH).convert("RGBA").resize((58, 51), Image.LANCZOS)
        img.alpha_composite(logo, (62, 60)); hx = 136
    except Exception:
        hx = 68
    wf = F("SemiBold", 32)
    d.text((hx, 74), "ASSET RAMA", font=wf, fill=(255, 255, 255, 245))
    tw = wf.getbbox("ASSET RAMA")[2]
    d.line([(hx + tw + 24, 64), (hx + tw + 24, 108)], fill=(255, 255, 255, 85), width=2)
    tf = F("Bold", 26)
    tpw = tf.getbbox(tag)[2] + 44
    tx0 = hx + tw + 46
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(lay).rounded_rectangle([tx0, 60, tx0 + tpw, 110], 25, fill=acc + (255,))
    img.alpha_composite(lay); d = ImageDraw.Draw(img)
    d.text((tx0 + tpw / 2, 85), tag, font=tf, fill=on, anchor="mm")
    ff = F("SemiBold", 24)
    fpw = ff.getbbox("+ FOLLOW")[2] + 38
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(lay).rounded_rectangle([W - 62 - fpw, 60, W - 62, 110], 23,
                                          fill=(255, 255, 255, 12), outline=acc + (200,), width=2)
    img.alpha_composite(lay); d = ImageDraw.Draw(img)
    d.text((W - 62 - fpw / 2, 85), "+ FOLLOW", font=ff, fill=acc + (255,), anchor="mm")
    return img, d


def footer(img, d, disc=None):
    # v2.27 (27/12/2026): the hook, beat and send cards printed the module
    # DISC and ignored the spec's own disclaimer, so every run that sets a
    # different disclaimer in the spec (e.g. the no-employer-line version)
    # had to patch DISC locally. The card now draws spec["disclaimer"] when
    # the spec carries one; with no spec disclaimer the text is DISC, so the
    # output is byte-identical.
    df = F("Regular", 19)
    dy = H - 62
    for line in wrap(disc or DISC, df, W - 120)[:2]:
        d.text((W / 2, dy), line, font=df, fill=(148, 156, 170, 235), anchor="ma")
        dy += 24


def hook_plan(spec, hf=None):
    """Word layout of the hook, shared with scripts/kinetic_hook.py so the
    kinetic frames and the still stay pixel-identical (v70 rule).

    Returns (plan, y_end, hf) where plan is a list of
    (line_top_y, word, x, is_accent)."""
    hf = hf or F("Bold", 118)
    words = spec["hook"]["line"].split()
    # v2.29 (30/12/2026): the accent match ignores TRAILING PUNCTUATION, the way
    # the slide headline's highlight match has since v2. The headline compares
    # `w.strip(".,:;?!")` against its highlight set; the hook compared the bare
    # token, so on a NUMBER-LED hook - the shape the baseline (v63) requires -
    # a spec that names the figure as its accent ("0.80x") while the line reads
    # "0.80x: biggest IPO still unfilled" matched NOTHING: the whole hook card
    # drew in plain white with no accent phrase at all, and hook_marker() fell
    # back to its nameless 300 px rule (the exact defect v2.8 fixed for the
    # split-accent case) - on frame 0, the cover of both the film and the reel.
    # Shipped evidence: 29/12/2026 money story, frame 0 of
    # videos/291226-moneystory.mp4 is entirely white. Both sides are normalised
    # here, so a spec that wrote the accent WITH the colon matches too. A hook
    # whose accent already matched renders byte-identical (the normalised set
    # is the same set), and kinetic_hook.py imports this function, so the
    # kinetic settle stays pixel-identical with the still.
    _hacc = lambda t: t.strip(".,:;?!")
    acc_set = {_hacc(a) for a in spec["hook"].get("accent", "").split()} - {""}
    # v2.12 (12/12/2026): the hook is number-led by rule, so it is the frame
    # most likely to hold "Rs 1,35,884 crore" - it wraps through the same
    # currency/figure/unit groups the slide does, so a 3-7 word hook can never
    # open a line on a bare "Rs" or on a stranded "crore". Singleton groups
    # (a hook with no figure pair) take the identical path as before, and the
    # kinetic hook imports this function, so its settle stays pixel-identical.
    groups = _groups(words)
    if any(hf.getbbox(" ".join(g))[2] > W - 132 for g in groups):
        groups = [[w] for w in words]
    lines, cur = [], []
    for g in groups:
        if hf.getbbox(" ".join(cur + g))[2] <= W - 132 or not cur:
            cur.extend(g)
        else:
            lines.append(cur); cur = list(g)
    lines.append(cur)
    if len(lines) > 2:
        print("WARN: hook needs %d lines, 2 fit at 118 px - shorten it: %r"
              % (len(lines), spec["hook"]["line"]), file=sys.stderr)
    plan, y = [], 470
    for line in lines[:3]:
        x = 66
        for w in line:
            plan.append((y, w, x, _hacc(w) in acc_set))
            x += hf.getbbox(w + " ")[2]
        y += 128
    return plan, y, hf


def hook_sub_plan(sub, maxw=None):
    """Font + wrapped lines for the hook's sub-line (v2.9, 07/12/2026).

    The sub-line used to be ONE unwrapped string drawn at 40 px from x=66, so
    any sub longer than ~44 characters ran off the right edge of the frame and
    was clipped mid-word - on frame 0, which is the cover of both the LinkedIn
    film and the Instagram reel. The sub now wraps inside the same 66 px inset
    the hook line uses, and shrinks in 2 px steps (40 -> 30) only when it needs
    a third line. A sub that still needs three lines at 30 px is drawn to two
    lines and the caller prints a WARN - the same discipline as a cut point.

    Shared with scripts/kinetic_hook.py so the kinetic settle lands on exactly
    this layout (v2.8 rule). A sub that already fit on one line is returned
    unchanged at 40 px, so the still is byte-identical for every old spec.
    """
    maxw = maxw or (W - 132)
    sf = F("Medium", 40)
    lines = wrap(sub, sf, maxw)
    while len(lines) > 2 and sf.size > 30:
        sf = F("Medium", sf.size - 2)
        lines = wrap(sub, sf, maxw)
    return sf, lines


def hook_marker(plan, y_end, hf):
    """Geometry of the accent marker under the hook: (x0, x1, y0, y1).

    v2.8 (04/12/2026): the marker used to be a fixed 300 px rule sitting under
    the LAST line of the hook, whatever the accent phrase was. When the accent
    sat on line 1 and the hook ran to three lines, the card highlighted TWO
    different things - the accent phrase in tone colour at the top and a
    nameless rule at the bottom - and the spotlight the hook is built on was
    split. The marker now underlines the accent phrase's own line, exactly the
    way the slide headline's marker swipe works (v42), so the hook marks ONE
    thing. Geometry is unchanged for a last-line accent (the old rule sat 4 px
    below the block, the new one 4 px below that line's baseline box), and a
    hook with no accent match keeps the old 300 px rule. No word, font, wrap
    or line-height moves.
    """
    acc_words = [p for p in plan if p[3]]
    if acc_words:
        ly = acc_words[-1][0]
        row = [p for p in plan if p[0] == ly]
        hits = [p for p in row if p[3]]
        x0 = hits[0][2]
        x1 = hits[-1][2] + hf.getbbox(hits[-1][1])[2] + 4
        return x0, x1, ly + 132, ly + 146
    return 66, 66 + 300, y_end + 4, y_end + 18


def hook_card(spec, out, show_header=True):
    pal = TONES[spec.get("tone", "neutral")]; acc = pal["accent"]
    img = background(acc, seed=sum(map(ord, spec["hook"]["line"])) & 0xFFFF); d = ImageDraw.Draw(img)
    if show_header:
        img, d = header_static(img, d, pal, spec["tag"])
    plan, y, hf = hook_plan(spec)
    # marker first, words over it, so a descender in the accent phrase crosses
    # the rule instead of being cut by it
    mx0, mx1, my0, my1 = hook_marker(plan, y, hf)
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(lay).rounded_rectangle([mx0, my0, mx1, my1], 7, fill=acc + (235,))
    img.alpha_composite(lay); d = ImageDraw.Draw(img)
    # v2.31 (01/01/2027): the accent phrase is drawn LIT (tone ramp + soft
    # halo) through draw_hook_words, the same treatment the slide hero figure
    # (v2.9) and the beat figure (v2.3) carry - the hook is the cover and it
    # is number-led, so its figure is the one thing on it that must read as the
    # hero. White words, geometry, wrap and marker are untouched.
    d = draw_hook_words(img, plan, hf, acc, pal["deep"])
    if spec["hook"].get("sub"):
        _sf, _lines = hook_sub_plan(spec["hook"]["sub"])
        if len(_lines) > 2:
            print("WARN: hook sub needs %d lines, 2 fit at %d px - shorten it: %r"
                  % (len(_lines), _sf.size, spec["hook"]["sub"]), file=sys.stderr)
        for _i, _ln in enumerate(_lines[:2]):
            d.text((66, y + 44 + _i * 54), _ln, font=_sf, fill=(184, 192, 206, 255))
    footer(img, d, spec.get("disclaimer"))
    img.convert("RGB").save(out, quality=95)


def beat_card(spec, out, show_header=True):
    pal = TONES[spec.get("tone", "neutral")]; acc = pal["accent"]
    b = spec["beat"]
    img = background(acc, seed=sum(map(ord, str(b.get("value")))) & 0xFFFF); d = ImageDraw.Draw(img)
    if show_header:
        img, d = header_static(img, d, pal, spec["tag"])
    d.text((W / 2, 430), " ".join(b.get("kicker", "THE NUMBER").upper()),
           font=F("SemiBold", 30), fill=(176, 184, 198, 255), anchor="mm")
    val = str(b.get("value", ""))
    # split the figure into a leading sign/currency prefix, the digits, and a
    # trailing unit - so the unit always reads AFTER the number ("1.45%", not
    # "% 1.45") and a negative uses a real minus sign (v56 rule, 17/11/2026).
    _m = re.match(r"^(\D*?)([\d.,]+)(.*)$", val)
    prefix, digits, suffix = (_m.group(1), _m.group(2), _m.group(3).strip()) if _m else ("", val, "")
    prefix = numdash(prefix).strip()
    suffix = numdash(suffix)
    # v2.2 (28/11/2026): the SIGN belongs to the figure, not to the label row.
    # A negative beat used to draw its real minus in WHITE at 0.4x, so it read
    # as a stray white dash floating beside the accent number (worst on the
    # bearish card, where it looked like a loading bar). The sign is now drawn
    # in the tone accent at 0.5x and optically centred on the digits, so
    # "-989.33" lands as ONE figure. A currency word in the prefix ("Rs", "$")
    # stays white and small, exactly as before.
    sign = "\u2212" if prefix.startswith("\u2212") else ("+" if prefix.startswith("+") else "")
    word = prefix[len(sign):].strip() if sign else prefix

    def _figw(size):
        f_s, f_g, f_b = F("Bold", int(size * 0.4)), F("Bold", int(size * 0.5)), F("Bold", size)
        w = f_b.getbbox(digits or val)[2]
        if sign:
            w += f_g.getbbox(sign)[2] + 10
        if word:
            w += f_s.getbbox(word + " ")[2]
        if suffix:
            w += f_s.getbbox(suffix)[2] + 12
        return w

    # auto-fit the hero figure so a long number can never run off the frame
    big = 240
    while big > 72 and _figw(big) > W - 200:
        big -= 8
    f_small, f_sign, f_big = F("Bold", int(big * 0.4)), F("Bold", int(big * 0.5)), F("Bold", big)
    tw_sg = f_sign.getbbox(sign)[2] + 10 if sign else 0
    tw_wd = f_small.getbbox(word + " ")[2] if word else 0
    tw_b = f_big.getbbox(digits or val)[2]
    tw_u = f_small.getbbox(suffix)[2] + 12 if suffix else 0
    total = tw_sg + tw_wd + tw_b + tw_u
    val_top = 470 + int((240 - big) * 0.9)
    x0 = (W - total) / 2
    _db = f_big.getbbox(digits or val)
    _cy = val_top + (_db[1] + _db[3]) / 2.0        # optical centre of the digits
    if sign:
        _sb = f_sign.getbbox(sign)
        d.text((x0, _cy - (_sb[1] + _sb[3]) / 2.0), sign, font=f_sign, fill=acc + (255,))
    # v2.26 (27/12/2026): the beat card's own CURRENCY word and UNIT word step
    # back to the template's quiet grey. They were drawn at pure #FFFFFF, so on
    # the one card whose whole job is a single number the two words that are NOT
    # the number were the brightest things on it: measured on the shipped card,
    # "Rs" sat at 19.6:1 and "crore" at 19.2:1 against the plate while the lit
    # accent digits they belong to measure 5.1-6.5:1 (bearish) - the same defect
    # v2.17 fixed for the point body copy and v2.25 fixed for the point hero's
    # currency and unit. 2026 dark-theme practice is to reserve the brightest
    # treatment for the one figure you want remembered. The ink is now
    # (184, 192, 206) - the exact grey v2.25 gives the point hero's currency and
    # unit and the subheadline has carried since v2 - measured 10.2-10.7:1 on
    # the plate, far above AA. Colour only: same font, size, x, y and advance
    # width, so nothing on the card can move.
    _uink = (184, 192, 206, 255)
    if word:
        d.text((x0 + tw_sg, val_top + 90), word, font=f_small, fill=_uink)
    # v2.3 (29/11/2026): the hero figure gets depth. It used to be one flat
    # accent fill, which on a dark plate reads as a sticker rather than a lit
    # figure (2026 dashboard practice: gradient numerals + a faint glow). The
    # digits are now drawn through a mask in a tone gradient - accent at the
    # top down to a 45 % blend toward the tone's deep shade at the baseline -
    # with a very soft accent halo behind them. The blend stops at 45 % because
    # a full accent->deep ramp drops the bearish card to 4.3:1 against the
    # plate; 45 % keeps every tone >= 5.2:1 (measured 29/11/2026). Size, bbox,
    # auto-fit and the sign/unit placement are untouched.
    _fgl = lerp(acc, pal["deep"], 0.45)
    _mask = Image.new("L", (W, H), 0)
    ImageDraw.Draw(_mask).text((x0 + tw_sg + tw_wd, val_top), digits or val, font=f_big, fill=255)
    _halo = Image.new("RGBA", (W, H), acc + (255,))
    _halo.putalpha(_mask.filter(ImageFilter.GaussianBlur(30)).point(lambda v: int(v * 0.32)))
    img.alpha_composite(_halo)
    _grad = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    _gd = ImageDraw.Draw(_grad)
    _gy0, _gy1 = max(0, _db[1] + val_top), min(H - 1, _db[3] + val_top)
    for _y in range(_gy0, _gy1 + 1):
        _gd.line([(0, _y), (W, _y)], fill=lerp(acc, _fgl, (_y - _gy0) / max(1, _gy1 - _gy0)) + (255,))
    _grad.putalpha(_mask)
    img.alpha_composite(_grad)
    d = ImageDraw.Draw(img)
    if suffix:
        d.text((x0 + tw_sg + tw_wd + tw_b + 12, val_top + 90), suffix, font=f_small,
               fill=_uink)
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(lay).rounded_rectangle([x0, 790, x0 + total, 802], 6, fill=acc + (235,))
    img.alpha_composite(lay); d = ImageDraw.Draw(img)
    lf = F("Medium", 36)
    yy = 840
    for line in wrap_balanced(b.get("label", ""), lf, W - 220)[:2]:
        d.text((W / 2, yy), line, font=lf, fill=(196, 204, 216, 255), anchor="ma"); yy += 50
    footer(img, d, spec.get("disclaimer"))
    img.convert("RGB").save(out, quality=95)


def send_card(spec, out, show_header=True):
    pal = TONES[spec.get("tone", "neutral")]; acc, on = pal["accent"], pal["on"]
    s = spec.get("send") or {}
    img = background(acc, seed=sum(map(ord, s.get("to", "send"))) & 0xFFFF); d = ImageDraw.Draw(img)
    if show_header:
        img, d = header_static(img, d, pal, spec["tag"])
    d.text((W / 2, 430), " ".join(s.get("kicker", "ONE SMALL THING").upper()),
           font=F("SemiBold", 30), fill=(176, 184, 198, 255), anchor="mm")
    d.text((W / 2, 540), s.get("hero", "SEND THIS"), font=F("Bold", 126),
           fill=(255, 255, 255, 255), anchor="mm")
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(lay).rounded_rectangle([W / 2 - 170, 620, W / 2 + 170, 632], 6, fill=acc + (235,))
    img.alpha_composite(lay); d = ImageDraw.Draw(img)
    tf = F("Medium", 40)
    yy = 680
    for line in wrap_balanced(s.get("to", ""), tf, W - 260)[:2]:
        d.text((W / 2, yy), line, font=tf, fill=(196, 204, 216, 255), anchor="ma"); yy += 54
    cf = F("Bold", 32)
    a, b2 = s.get("chip_a", "SEND"), s.get("chip_b", "SAVE FOR LATER")
    w1, w2 = cf.getbbox(a)[2] + 96, cf.getbbox(b2)[2] + 84
    gap = 24
    x = (W - (w1 + w2 + gap)) / 2
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ld = ImageDraw.Draw(lay)
    ld.rounded_rectangle([x, 800, x + w1, 892], 46, fill=acc + (255,))
    ld.rounded_rectangle([x + w1 + gap, 800, x + w1 + gap + w2, 892], 46,
                         fill=(255, 255, 255, 10), outline=acc + (210,), width=2)
    img.alpha_composite(lay); d = ImageDraw.Draw(img)
    d.text((x + w1 / 2, 846), a, font=cf, fill=on, anchor="mm")
    d.text((x + w1 + gap + w2 / 2, 846), b2, font=cf, fill=acc + (255,), anchor="mm")
    footer(img, d, spec.get("disclaimer"))
    img.convert("RGB").save(out, quality=95)


if __name__ == "__main__":
    spec = json.load(open(sys.argv[1]))
    spec.setdefault("disclaimer", DISC)
    render(spec, sys.argv[2])
    if "--cards" in sys.argv:
        base = os.path.dirname(os.path.abspath(sys.argv[2])) or "."
        if spec.get("hook"):
            hook_card(spec, os.path.join(base, "hook.png"))
        if spec.get("beat"):
            beat_card(spec, os.path.join(base, "beat.png"))
        if spec.get("send"):
            send_card(spec, os.path.join(base, "send.png"))
        print("cards written")
