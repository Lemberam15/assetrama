#!/usr/bin/env python3
"""read_along_v2.py - READ-ALONG SPOTLIGHT for the v2 glass slide (proposal 29/12/2026).

WHY
v80 (12/12/2026) gave the v9 20 s film a read-along: the slide lights one text
band at a time through the hold so the eye has a job for the whole 50 s instead
of looking at a frozen frame (Reels are ranked on completion and rewatch, and a
static document is what a thumb is trained to skip). v2 - the approved renderer
since 24/11/2026 - never got it: its hold is one static image under the
animated header.

WHY NOT scripts/read_along.py
The v9 module finds text bands from a row ink profile. On a v2 slide the glass
point cards, their icon badges and the card borders connect every row of type
into one ink block: measured on a real v2 slide, the v9 detector returned 4
bands (headline+subheadline, all three points, the chart, question+CTA) - not
one band per block. So the v2 edition takes the band boxes from the renderer
itself: render_slide_v2.render(spec, out, bands=log) appends one box per block
it draws. Same measured spotlight, exact geometry.

WHAT IT DOES
- One band at a time sits at full brightness; the rest of the body steps back
  to a MEASURED dim (the smallest dim that still keeps the dimmed text at
  >= 3.5:1 against its own plate - the v9 bar).
- The header, the CTA pill, the contact boxes and the disclaimer are NEVER
  dimmed: they are furniture, like the header, and the follow ask must not be
  muted.
- The pass starts `start_delay` (1.0 s) after the slide appears, so frame 0 is
  the full-brightness slide (thumbnail rule).
- The pass CYCLES with a short all-lit breath, so a 50 s hold keeps reading.
- The lit band wipes in left -> right over 0.28 s, then holds (the v9
  underline's reading motion, without a rule that would collide with the
  glass cards' own borders).

BACKWARD COMPATIBLE: pure addition. render() draws the same pixels when
`bands` is None (verified byte-identical), and build_film_v2.py only builds the
spotlight when it is called with --spotlight.
"""
import numpy as np
from PIL import Image, ImageDraw, ImageEnhance

CONTRAST_BAR = 3.5
DIM_RANGE = (0.50, 0.86)


def _rel_lum(rgb):
    a = np.asarray(rgb, dtype=np.float64) / 255.0
    a = np.where(a <= 0.03928, a / 12.92, ((a + 0.055) / 1.055) ** 2.4)
    return 0.2126 * a[..., 0] + 0.7152 * a[..., 1] + 0.0722 * a[..., 2]


def _contrast(lt, lb):
    hi, lo = (lt, lb) if lt >= lb else (lb, lt)
    return (hi + 0.05) / (lo + 0.05)


def _ink_extent(img, band, thr=0.45):
    """Left/right ink extent of a band, used only to size its dwell."""
    W, H = img.size
    a = np.asarray(img.crop((0, band["top"], W, min(H, band["bottom"]))),
                   dtype=np.float64) / 255.0
    lum = 0.2126 * a[..., 0] + 0.7152 * a[..., 1] + 0.0722 * a[..., 2]
    cols = np.where((lum > thr).any(axis=0))[0]
    if len(cols) == 0:
        return 0, W - 1
    return int(cols.min()), int(cols.max())


class Spotlight(object):
    """Precomputed spotlight for ONE v2 slide. Build once, ask for a frame by time."""

    def __init__(self, slide_path, bands, start_delay=1.0,
                 bar=CONTRAST_BAR, cycle_gap=1.5):
        self.ok = False
        self.reason = ""
        self.start_delay = start_delay
        try:
            img = Image.open(slide_path).convert("RGB")
        except Exception as exc:                       # pragma: no cover
            self.reason = "cannot open slide: %s" % exc
            return
        self.W, self.H = img.size
        bands = [b for b in (bands or [])
                 if b.get("bottom", 0) - b.get("top", 0) >= 8]
        bands = sorted(bands, key=lambda b: b["top"])
        if len(bands) < 2:
            self.reason = "fewer than 2 bands (%d) - nothing to read along" % len(bands)
            return

        pad = max(8, int(self.H * 0.008))
        z0 = max(0, bands[0]["top"] - pad)
        z1 = min(self.H, bands[-1]["bottom"] + pad)
        if z1 - z0 < 40:
            self.reason = "body zone too small"
            return
        self.z0, self.z1 = z0, z1

        body = img.crop((0, z0, self.W, z1))

        def _measure(d):
            dim_l = _rel_lum(np.asarray(ImageEnhance.Brightness(body).enhance(d),
                                        dtype=np.uint8))
            return _contrast(float(np.percentile(dim_l, 97)),
                             float(np.percentile(dim_l, 25)))

        # The search starts at the DARKEST candidate and takes the first dim
        # that still clears the bar, so the spotlight is as strong as the
        # measured contrast allows (the v9 module started at 0.62 and so
        # could never dim further than that, even when 0.55 passed).
        dim = None
        d = DIM_RANGE[0]
        while d <= DIM_RANGE[1] + 1e-9:
            if _measure(d) >= bar:
                dim = round(d, 2)
                break
            d += 0.02
        if dim is None:
            self.reason = ("no safe dim: dimmed contrast only %.2f:1 at %.2f (bar %.1f:1)"
                           % (_measure(DIM_RANGE[1]), DIM_RANGE[1], bar))
            return

        lit_l = _rel_lum(np.asarray(body, dtype=np.uint8))
        self.dim = dim
        self.contrast_lit = round(_contrast(float(np.percentile(lit_l, 97)),
                                            float(np.percentile(lit_l, 25))), 2)
        self.contrast_dim = round(_measure(dim), 2)
        self.bands = bands

        # ---- dwell per band: a wider block gets a longer look ----
        dwells = []
        for b in bands:
            x0, x1 = _ink_extent(img, b)
            wf = (x1 - x0 + 1) / float(self.W)
            dwells.append(min(2.10, max(0.85, 0.85 + 1.70 * wf)))
        self.dwells = [round(x, 3) for x in dwells]
        self.cues, t = [], 0.0
        for x in self.dwells:
            self.cues.append(round(t, 3))
            t += x
        self.total = round(t, 3)
        self.cycle = round(self.total + cycle_gap, 3)

        # ---- precomputed layers: one dim base + one lit strip per band ----
        self._img = img
        dimmed = ImageEnhance.Brightness(img).enhance(dim)
        base = img.copy()
        hh = z1 - z0
        fade = min(max(8, int(self.H * 0.020)), max(1, hh // 3))
        am = np.full(hh, 255.0)
        am[-fade:] = np.linspace(255.0, 0.0, fade)
        dmask = Image.fromarray(np.repeat(am[:, None].astype(np.uint8),
                                          self.W, axis=1), "L")
        base.paste(dimmed.crop((0, z0, self.W, z1)), (0, z0), dmask)
        self._dim_base = base

        self._strips = []
        feather = max(6, int(self.H * 0.008))
        for b in bands:
            t0 = max(z0, b["top"] - pad)
            t1 = min(z1, b["bottom"] + pad)
            h2 = t1 - t0
            a = np.full(h2, 255.0)
            k = min(feather, max(1, h2 // 2))
            ramp = np.linspace(0.0, 255.0, k)
            a[:k] = ramp
            a[-k:] = ramp[::-1]
            mask = np.repeat((a / 255.0)[:, None], self.W, axis=1)
            self._strips.append((t0, t1, img.crop((0, t0, self.W, t1)), mask))

        self.ok = True
        self.reason = "ok"

    def active(self, el):
        if not self.ok or el < 0:
            return None
        for i, c in enumerate(self.cues):
            if c <= el < c + self.dwells[i]:
                return i
        return None

    def apply(self, frame, el):
        """Return `frame` with the spotlight at elapsed time `el` (s into the hold).

        The lit band wipes in left -> right over 0.28 s (the v9 underline's
        "reading" motion, without a rule that would collide with the glass
        cards' own borders), then holds at full brightness for its dwell."""
        if not self.ok:
            return frame
        el = el - self.start_delay
        if el < 0:
            return frame
        if self.cycle > 0 and el >= self.cycle:
            el = el % self.cycle
        idx = self.active(el)
        if idx is None:
            return frame
        t0, t1, strip, mask = self._strips[idx]
        out = self._dim_base.copy()
        prog = min(1.0, max(0.0, (el - self.cues[idx]) / 0.28))
        if prog >= 1.0:
            m = Image.fromarray((mask * 255).astype(np.uint8), "L")
        else:
            x = np.arange(self.W)
            edge = max(40.0, self.W * 0.12)
            ramp = np.clip((prog * (self.W + edge) - x) / edge, 0.0, 1.0)
            m = Image.fromarray((mask * ramp[None, :] * 255).astype(np.uint8), "L")
        out.paste(strip, (0, t0), m)
        return out

    def describe(self):
        return ("read-along v2: %d bands %s, dim %.2f, contrast lit %.2f:1 / dim "
                "%.2f:1, pass %.2f s (cycle %.2f s), dwells %s"
                % (len(self.bands), [b.get("label", "?") for b in self.bands],
                   self.dim, self.contrast_lit, self.contrast_dim,
                   self.total, self.cycle, self.dwells))


def _cli():
    """QC: python read_along_v2.py spec.json outdir  -> band boxes + one lit frame."""
    import json
    import os
    import sys
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import render_slide_v2 as R
    spec = json.load(open(sys.argv[1]))
    spec.setdefault("disclaimer", R.DISC)
    outdir = sys.argv[2] if len(sys.argv) > 2 else "."
    os.makedirs(outdir, exist_ok=True)
    bands = []
    slide = os.path.join(outdir, "ra2_slide.png")
    R.render(spec, slide, bands=bands)
    pal = R.TONES[spec.get("tone", "neutral")]
    sp = Spotlight(slide, bands)
    accent = pal["accent"]
    if not sp.ok:
        print("read-along v2 DISABLED:", sp.reason)
        return 2
    print(sp.describe())
    dbg = sp._img.copy()
    dd = ImageDraw.Draw(dbg)
    for i, b in enumerate(sp.bands):
        dd.rectangle([4, b["top"], sp.W - 5, b["bottom"]], outline=accent, width=3)
        dd.text((10, max(2, b["top"] - 16)), "%d %s" % (i + 1, b.get("label", "")),
                fill=(255, 255, 255))
    dbg.save(os.path.join(outdir, "ra2_bands.png"))
    mid = sp.cues[0] + sp.dwells[0] * 0.9
    sp.apply(sp._img.copy(), mid + sp.start_delay).save(os.path.join(outdir, "ra2_lit1.png"))
    return 0


if __name__ == "__main__":
    raise SystemExit(_cli())
