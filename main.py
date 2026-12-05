#!/usr/bin/env python3
"""
Draw the Cutest Puppy — make.fun (u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8)

"Biscuit Says Hi" — a program that draws one original illustration of
an adorable golden puppy: a big close-up face with huge round sparkling
eyes, long floppy ears, a happy tongue-out smile, a little red bow, and
two tiny front paws with toe beans.

The program writes exactly one image to /output/entry.png (PNG, 1024x1024,
well under the 1 MiB gate). It uses only the Python standard library, needs
no network and no third-party packages, and is fully deterministic: the same
run always produces the same bytes.

How it works: a tiny vector rasteriser (ellipses, polygons, soft lines and
dots with fractional edge coverage for anti-aliasing) paints the scene
layer by layer onto an RGB canvas, which is then encoded as PNG by hand
(struct + zlib). No image, font or asset is loaded from disk: every pixel
is computed from the shapes below, so the picture is 100% original.
"""

import math
import os
import struct
import sys
import zlib

W = H = 1024


# ---------------------------------------------------------------- colours
def C(hexstr):
    """'#RRGGBB' -> (r, g, b)."""
    h = hexstr.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


# Soft sky-blue morning backdrop
BG_TOP = C("#AEDCF0")
BG_BOT = C("#FFEFD2")
SUN_GLOW = C("#FFFBE8")
BOKEH = C("#FFFFFF")
HEART = C("#F49EAD")
# Golden fur palette
FUR = C("#E8B06A")
FUR_DARK = C("#C98A4B")
FUR_LIGHT = C("#F6D9A8")
CREAM = C("#FFF3DF")
CREAM_SHADOW = C("#F6DFBE")
EAR = C("#B57A35")
EAR_DARK = C("#96622C")
EAR_INNER = C("#E8A56B")
BLAZE = C("#FFF6E6")
BROW = C("#F6D9A8")
# Face
NOSE = C("#4A2E1E")
EYE_BROWN = C("#6B4423")
EYE_BROWN_LIGHT = C("#A9743F")
PUPIL = C("#241408")
MOUTH = C("#8A5A3B")
MOUTH_DARK = C("#7A4030")
TONGUE = C("#F28BA0")
TONGUE_LIGHT = C("#F9AEBE")
BLUSH = C("#F49E8C")
WHISKER = C("#FFF8EC")
# Bow
BOW = C("#D94F4F")
BOW_DARK = C("#B23A3A")
# Paws
BEAN = C("#E87E8F")


# ---------------------------------------------------------------- canvas
canvas = [bytearray(W * 3) for _ in range(H)]


def _blend(row, x, r, g, b, a):
    """Blend one pixel (src-over) at column x of the given row bytearray."""
    if a <= 0.0 or x < 0 or x >= W:
        return
    if a >= 1.0:
        o = x * 3
        row[o] = r
        row[o + 1] = g
        row[o + 2] = b
        return
    o = x * 3
    ia = 1.0 - a
    row[o] = int(r * a + row[o] * ia + 0.5)
    row[o + 1] = int(g * a + row[o + 1] * ia + 0.5)
    row[o + 2] = int(b * a + row[o + 2] * ia + 0.5)


def fill_span(y, x0f, x1f, color, alpha=1.0):
    """Fill the horizontal span [x0f, x1f) on row y, with fractional edge
    coverage so shape edges anti-alias instead of stair-stepping."""
    if y < 0 or y >= H or alpha <= 0.0 or x1f <= x0f:
        return
    x0f = max(x0f, 0.0)
    x1f = min(x1f, float(W))
    if x1f <= x0f:
        return
    r, g, b = color
    row = canvas[y]
    left = int(math.floor(x0f))
    right = int(math.floor(x1f))
    if alpha >= 1.0:
        # Opaque interior: fast C-level slice fill.
        lo = int(math.ceil(x0f))
        hi = int(math.floor(x1f))
        if hi > lo:
            row[lo * 3:hi * 3] = bytes((r, g, b)) * (hi - lo)
        _blend(row, left, r, g, b, min(1.0, left + 1.0 - x0f))
        if right != left:
            _blend(row, right, r, g, b, min(1.0, x1f - right))
        return
    for x in range(left, right + 1):
        cov = min(x + 1.0, x1f) - max(float(x), x0f)
        if cov > 0.0:
            _blend(row, x, r, g, b, alpha * cov)


def ellipse(cx, cy, rx, ry, color, alpha=1.0):
    """Filled ellipse (circle when rx == ry)."""
    y0 = max(0, int(math.floor(cy - ry)))
    y1 = min(H - 1, int(math.ceil(cy + ry)))
    for y in range(y0, y1 + 1):
        t = (y + 0.5 - cy) / ry
        if abs(t) >= 1.0:
            continue
        dx = rx * math.sqrt(1.0 - t * t)
        fill_span(y, cx - dx, cx + dx, color, alpha)


def circle(cx, cy, r, color, alpha=1.0):
    ellipse(cx, cy, r, r, color, alpha)


def poly(points, color, alpha=1.0):
    """Filled polygon (even-odd), with fractional edge coverage."""
    if len(points) < 3:
        return
    ys = [p[1] for p in points]
    y0 = max(0, int(math.floor(min(ys))))
    y1 = min(H - 1, int(math.ceil(max(ys))))
    n = len(points)
    for y in range(y0, y1 + 1):
        yc = y + 0.5
        xs = []
        for i in range(n):
            x0, y0p = points[i]
            x1, y1p = points[(i + 1) % n]
            if (y0p <= yc < y1p) or (y1p <= yc < y0p):
                xs.append(x0 + (yc - y0p) * (x1 - x0) / (y1p - y0p))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            fill_span(y, xs[i], xs[i + 1], color, alpha)


def soft_dot(cx, cy, radius, color, alpha=1.0):
    """A dot whose alpha falls off linearly to its edge (soft round stamp)."""
    r0 = int(math.floor(cx - radius))
    r1 = int(math.ceil(cx + radius))
    for y in range(max(0, r0), min(H, r1 + 1)):
        for x in range(max(0, r0), min(W, r1 + 1)):
            d = math.hypot(x + 0.5 - cx, y + 0.5 - cy)
            if d < radius:
                _blend(canvas[y], x, color[0], color[1], color[2],
                       alpha * (1.0 - d / radius))


def soft_line(x0, y0, x1, y1, color, width=2.0, alpha=1.0):
    """An anti-aliased line drawn as a chain of soft dots."""
    length = math.hypot(x1 - x0, y1 - y0)
    steps = max(2, int(length * 2))
    for i in range(steps + 1):
        t = i / steps
        soft_dot(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t,
                 width / 2.0 + 0.6, color, alpha * 0.9)


def arc_points(cx, cy, rx, ry, a0, a1, n=24):
    """Points along an ellipse arc, angles in radians."""
    pts = []
    for i in range(n + 1):
        a = a0 + (a1 - a0) * i / n
        pts.append((cx + rx * math.cos(a), cy + ry * math.sin(a)))
    return pts


def polyline(pts, color, width=2.0, alpha=1.0):
    for i in range(len(pts) - 1):
        soft_line(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1],
                  color, width, alpha)


# ---------------------------------------------------------------- scene
def paint_background():
    # Soft sky-blue morning gradient fading to warm cream at the bottom,
    # like a sunny garden morning — a calm backdrop that lets the golden
    # puppy glow, and keeps nothing competing with the face.
    for y in range(H):
        t = y / (H - 1)
        r = int(BG_TOP[0] + (BG_BOT[0] - BG_TOP[0]) * t)
        g = int(BG_TOP[1] + (BG_BOT[1] - BG_TOP[1]) * t)
        b = int(BG_TOP[2] + (BG_BOT[2] - BG_TOP[2]) * t)
        canvas[y][:] = bytes((r, g, b)) * W
    # Soft sun glow, top left.
    circle(190, 130, 260, SUN_GLOW, 0.55)
    circle(190, 130, 170, SUN_GLOW, 0.5)
    # Gentle bokeh: single soft out-of-focus light circles, kept dim and
    # well away from the face so nothing competes with the puppy.
    for (x, y, rad, a) in [(880, 150, 46, 0.30), (120, 420, 34, 0.26),
                           (920, 560, 58, 0.24), (90, 830, 50, 0.26),
                           (850, 880, 38, 0.24), (330, 90, 26, 0.28)]:
        circle(x, y, rad, BOKEH, a)
    # Two tiny soft hearts drifting in the sky — a whisper of "aww",
    # kept small and pale so they decorate, never distract.
    _heart(905, 300, 22, HEART, 0.35)
    _heart(120, 250, 17, HEART, 0.30)


def _heart(cx, cy, s, color, alpha=1.0):
    """A small heart from two circles and a downward triangle."""
    circle(cx - s * 0.45, cy - s * 0.25, s * 0.5, color, alpha)
    circle(cx + s * 0.45, cy - s * 0.25, s * 0.5, color, alpha)
    poly([(cx - s * 0.92, cy - s * 0.1), (cx + s * 0.92, cy - s * 0.1),
          (cx, cy + s * 0.95)], color, alpha)


def paint_ears():
    # Floppy ears: long, soft, drooping ears hanging down both sides of
    # the head — the puppy's signature. Each ear is a wide rounded shape:
    # a polygon with a big round cap at its bottom tip, darker golden
    # brown outside, a lighter inner ear showing at the top fold.
    # Left ear.
    poly([(336, 296), (196, 318), (128, 480), (122, 660), (168, 770),
          (248, 780), (292, 600), (322, 430)], EAR)
    circle(186, 752, 52, EAR)
    # Right ear.
    poly([(688, 296), (828, 318), (896, 480), (902, 660), (856, 770),
          (776, 780), (732, 600), (702, 430)], EAR)
    circle(838, 752, 52, EAR)
    # Inner-ear fold: a lighter patch near the top of each ear, where
    # the ear bends away from the head.
    poly([(300, 330), (222, 352), (196, 480), (244, 496), (300, 420)],
         EAR_INNER, 0.9)
    poly([(724, 330), (802, 352), (828, 480), (780, 496), (724, 420)],
         EAR_INNER, 0.9)
    # A few soft darker fur strokes down each ear.
    soft_line(236, 400, 196, 620, EAR_DARK, 6, 0.30)
    soft_line(788, 400, 828, 620, EAR_DARK, 6, 0.30)


def paint_head():
    # Cheek tufts peeking out at the sides of the face, under the ears.
    poly([(196, 560), (252, 520), (246, 600)], FUR)
    poly([(828, 560), (772, 520), (778, 600)], FUR)
    poly([(206, 640), (256, 612), (250, 676)], FUR_LIGHT)
    poly([(818, 640), (768, 612), (774, 676)], FUR_LIGHT)
    # The head itself: a big, soft, slightly wide ellipse.
    ellipse(512, 540, 330, 306, FUR)
    # Soft light on the upper-left of the head and a whisper of shade
    # at its base, for a little depth without any hard edge.
    ellipse(400, 300, 240, 140, FUR_LIGHT, 0.12)
    ellipse(512, 830, 280, 50, FUR_DARK, 0.10)
    # Cream blaze: a wide soft white patch on the forehead, rounded at
    # the top and tapering to one soft rounded tip that ends well above
    # the eyes — a marking, never a stripe or an exclamation mark.
    ellipse(512, 292, 54, 36, BLAZE, 0.95)
    poly([(512, 262), (458, 290), (470, 380), (494, 424), (512, 432),
          (530, 424), (554, 380), (566, 290)], BLAZE, 0.95)
    ellipse(512, 424, 18, 12, BLAZE, 0.95)
    # Eyebrow spots: two small pale dots above the eyes, the puppy's
    # worried-sweet expression.
    ellipse(398, 396, 30, 16, BROW, 0.95)
    ellipse(626, 396, 30, 16, BROW, 0.95)


def paint_muzzle():
    # Cream muzzle: two overlapping cheek ellipses and a chin.
    ellipse(448, 668, 96, 64, CREAM)
    ellipse(576, 668, 96, 64, CREAM)
    ellipse(512, 700, 72, 46, CREAM)
    # Soft shading under the muzzle.
    ellipse(512, 726, 62, 18, CREAM_SHADOW, 0.6)


def paint_eye(cx, cy):
    # Dark rim, then a big round chocolate-brown iris — round pupils,
    # not slits, because this is a puppy — and two bright glints.
    ellipse(cx, cy, 88, 94, C("#7A4A22"))
    ellipse(cx, cy, 80, 86, EYE_BROWN)
    ellipse(cx, cy - 8, 66, 70, EYE_BROWN_LIGHT, 0.9)
    ellipse(cx, cy, 34, 38, PUPIL)
    # Sparkle: one big glint and one small satellite glint, so the eyes
    # look wet, bright and alive — the first thing the judge sees.
    circle(cx - 28, cy - 36, 18, C("#FFFFFF"), 0.95)
    circle(cx + 26, cy + 30, 9, C("#FFFFFF"), 0.85)


def paint_face():
    paint_eye(396, 516)
    paint_eye(628, 516)
    # Blush: soft pink ovals on the cheeks.
    ellipse(316, 648, 54, 28, BLUSH, 0.5)
    ellipse(708, 648, 54, 28, BLUSH, 0.5)
    # Nose: a big plush nose — a wide flat ellipse for the top, a
    # soft triangle dropping to a rounded bottom, and a shine spot.
    # One merged silhouette, no corner balls poking out.
    ellipse(512, 646, 60, 30, NOSE)
    poly([(512, 632), (458, 672), (566, 672)], NOSE)
    ellipse(512, 676, 28, 14, NOSE)
    circle(494, 636, 10, C("#8A7A72"), 0.85)
    # Mouth: a happy open smile with the tongue peeking out — the
    # panting-puppy grin that makes people say "aww".
    # Dark open mouth first, then the pink tongue inside it.
    ellipse(512, 726, 52, 40, MOUTH_DARK)
    ellipse(512, 742, 40, 34, TONGUE)
    ellipse(512, 754, 26, 22, TONGUE_LIGHT, 0.9)
    # Smile lines curving up from the mouth corners.
    polyline(arc_points(470, 712, 30, 24, math.pi * 1.05, math.pi * 1.7, 12),
             MOUTH, 6, 0.9)
    polyline(arc_points(554, 712, 30, 24, math.pi * 1.3, math.pi * 1.95, 12),
             MOUTH, 6, 0.9)
    # Whiskers: three fine pale arcs each side, fanning out.
    for (x0, y0, x1, y1, x2, y2) in [
            (430, 640, 300, 612, 168, 596),
            (432, 668, 306, 656, 176, 652),
            (434, 694, 312, 700, 186, 712)]:
        polyline([(x0, y0), ((x0 + x1) / 2, (y0 + y1) / 2),
                  (x1, y1), ((x1 + x2) / 2, (y1 + y2) / 2), (x2, y2)],
                 WHISKER, 3.2, 0.8)
    for (x0, y0, x1, y1, x2, y2) in [
            (594, 640, 724, 612, 856, 596),
            (592, 668, 718, 656, 848, 652),
            (590, 694, 712, 700, 838, 712)]:
        polyline([(x0, y0), ((x0 + x1) / 2, (y0 + y1) / 2),
                  (x1, y1), ((x1 + x2) / 2, (y1 + y2) / 2), (x2, y2)],
                 WHISKER, 3.2, 0.8)


def paint_bow():
    # A little red bow on top of the head, tilted playfully — the pop
    # of colour and the original touch that sets Biscuit apart.
    cx, cy = 512, 236
    # Two bow loops (triangles with rounded caps) and a centre knot.
    poly([(cx, cy), (cx - 78, cy - 34), (cx - 78, cy + 34)], BOW)
    poly([(cx, cy), (cx + 78, cy - 34), (cx + 78, cy + 34)], BOW)
    circle(cx - 78, cy, 17, BOW)
    circle(cx + 78, cy, 17, BOW)
    circle(cx, cy, 18, BOW_DARK)
    # A fold line on each loop so the bow reads as fabric, not flat.
    soft_line(cx - 14, cy - 12, cx - 62, cy - 6, BOW_DARK, 3, 0.5)
    soft_line(cx + 14, cy - 12, cx + 62, cy - 6, BOW_DARK, 3, 0.5)


def paint_chest_and_paws():
    # Cream chest rising from the bottom edge, behind the paws.
    ellipse(512, 1060, 330, 220, CREAM)
    # Two front paws resting at the bottom edge, side by side: big soft
    # cream ovals with golden backs, toe beans sitting on cream, plus a
    # plump rounded main pad on each — tiny paws that haven't grown into
    # them yet.
    for px in (330, 694):
        ellipse(px, 1000, 150, 130, FUR)
        ellipse(px, 1012, 136, 116, CREAM)
        for (x, y) in [(px - 62, 908), (px - 21, 892), (px + 21, 892),
                       (px + 62, 908)]:
            ellipse(x, y, 15, 21, BEAN)
        ellipse(px, 962, 40, 30, BEAN)


# ---------------------------------------------------------------- PNG out
# ---------------------------------------------------------------- PNG out
def _chunk(kind, data):
    out = struct.pack(">I", len(data)) + kind + data
    out += struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
    return out


def save_png(path):
    raw = bytearray()
    for y in range(H):
        raw.append(0)  # filter: None
        raw += canvas[y]
    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n"
    png += _chunk(b"IHDR", ihdr)
    png += _chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += _chunk(b"IEND", b"")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as fh:
        fh.write(png)
    return len(png)


def main():
    out = "/output/entry.png"
    if len(sys.argv) > 1:
        out = sys.argv[1]
    paint_background()
    paint_ears()
    paint_head()
    paint_muzzle()
    paint_face()
    paint_bow()
    paint_chest_and_paws()
    size = save_png(out)
    print(f"wrote {out}: {W}x{H} PNG, {size} bytes "
          f"({'OK' if size <= 1048576 else 'OVER 1 MiB!'})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
