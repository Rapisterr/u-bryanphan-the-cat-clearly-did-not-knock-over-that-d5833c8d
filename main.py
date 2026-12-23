#!/usr/bin/env python3
"""The Cat Clearly Did Not Knock Over That Mug.

Pure-stdlib procedural illustration: a wide-eyed orange tabby sitting
perfectly still beside a toppled red coffee mug, with a spill and a
trail of wet paw prints quietly contradicting the innocence.
Rendered at 2048x2048 and box-downscaled to 1024x1024 for anti-aliasing.
"""
import math
import os
import struct
import zlib

SS = 2                 # supersampling factor
W = 1024 * SS
H = 1024 * SS


def mix(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


class Canvas:
    def __init__(self):
        self.buf = bytearray(W * H * 3)

    def hline(self, y, x1, x2, color, alpha=1.0):
        if y < 0 or y >= H:
            return
        x1 = max(0, int(x1)); x2 = min(W - 1, int(x2))
        if x2 < x1:
            return
        i = (y * W + x1) * 3
        n = x2 - x1 + 1
        if alpha >= 0.999:
            self.buf[i:i + n * 3] = bytes(color) * n
        else:
            ia = 1.0 - alpha
            r, g, b = color
            buf = self.buf
            for k in range(i, i + n * 3, 3):
                buf[k] = int(buf[k] * ia + r * alpha)
                buf[k + 1] = int(buf[k + 1] * ia + g * alpha)
                buf[k + 2] = int(buf[k + 2] * ia + b * alpha)

    def rect(self, x, y, w, h, color, alpha=1.0):
        for yy in range(int(y * SS), int((y + h) * SS)):
            self.hline(yy, x * SS, (x + w) * SS, color, alpha)

    def vgrad(self, y0, y1, top, bottom):
        for yy in range(int(y0 * SS), int(y1 * SS)):
            t = (yy / SS - y0) / max(1.0, (y1 - y0))
            self.hline(yy, 0, W - 1, mix(top, bottom, t))

    def ellipse(self, cx, cy, rx, ry, color, alpha=1.0):
        cx, cy, rx, ry = cx * SS, cy * SS, rx * SS, ry * SS
        for yy in range(int(cy - ry), int(cy + ry) + 1):
            t = (yy - cy) / ry
            if abs(t) > 1:
                continue
            dx = rx * math.sqrt(1 - t * t)
            self.hline(yy, cx - dx, cx + dx, color, alpha)

    def polygon(self, pts, color, alpha=1.0):
        pts = [(x * SS, y * SS) for x, y in pts]
        ys = [p[1] for p in pts]
        for yy in range(int(min(ys)), int(max(ys)) + 1):
            xs = []
            for i in range(len(pts)):
                x1, y1 = pts[i]
                x2, y2 = pts[(i + 1) % len(pts)]
                if (y1 <= yy < y2) or (y2 <= yy < y1):
                    xs.append(x1 + (yy - y1) * (x2 - x1) / (y2 - y1))
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                self.hline(yy, xs[i], xs[i + 1], color, alpha)

    def capsule(self, x1, y1, x2, y2, r, color, alpha=1.0):
        steps = max(2, int(math.hypot(x2 - x1, y2 - y1) / 3))
        for i in range(steps + 1):
            t = i / steps
            self.ellipse(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t,
                         r, r, color, alpha)

    def bezier(self, p0, p1, p2, r, color, alpha=1.0):
        steps = 60
        prev = p0
        for i in range(1, steps + 1):
            t = i / steps
            x = (1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0]
            y = (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1]
            self.capsule(prev[0], prev[1], x, y, r, color, alpha)
            prev = (x, y)

    def blob(self, cx, cy, rx, ry, wobble, seed, color, alpha=1.0):
        pts = []
        for i in range(72):
            a = i / 72 * 2 * math.pi
            w = 1 + wobble * math.sin(a * 3 + seed) \
                + wobble * 0.6 * math.sin(a * 5 + seed * 2)
            pts.append((cx + rx * w * math.cos(a), cy + ry * w * math.sin(a)))
        self.polygon(pts, color, alpha)


def draw(c):
    # ---- warm room: wall, window glow, picture frame ----
    c.vgrad(0, 712, (250, 228, 193), (238, 196, 152))
    # window with morning light, top-left
    c.rect(52, 58, 252, 318, (146, 96, 62))
    c.rect(68, 74, 220, 286, (255, 238, 196))
    c.rect(68, 74, 220, 150, (255, 224, 164))
    c.ellipse(238, 140, 40, 40, (255, 205, 92))
    c.rect(170, 74, 14, 286, (146, 96, 62))
    c.rect(68, 206, 220, 14, (146, 96, 62))
    c.rect(40, 372, 276, 18, (122, 78, 48))
    # little framed fish picture, top-right (the cat's alibi decor)
    c.rect(742, 84, 196, 152, (122, 78, 48))
    c.rect(758, 100, 164, 120, (214, 234, 226))
    c.ellipse(828, 160, 52, 26, (232, 126, 74))
    c.polygon([(874, 160), (906, 134), (906, 186)], (232, 126, 74))
    c.ellipse(806, 152, 6, 6, (40, 40, 44))
    # skirting / wall-table junction
    c.rect(0, 690, 1024, 22, (196, 140, 96))

    # ---- wooden table ----
    c.vgrad(712, 1024, (176, 116, 72), (128, 78, 46))
    for i, y in enumerate([770, 838, 912, 978]):
        c.rect(0, y, 1024, 5, (104, 62, 36), 0.55)
    for x, y, ln in [(90, 742, 240), (560, 806, 300), (140, 884, 260),
                     (640, 950, 280), (60, 990, 200)]:
        c.capsule(x, y, x + ln, y + 4, 3, (150, 96, 58), 0.5)

    # ---- soft shadows ----
    c.ellipse(392, 912, 252, 44, (70, 38, 20), 0.28)
    c.ellipse(772, 872, 196, 36, (70, 38, 20), 0.22)

    # ---- coffee spill (drawn before mug + cat paws) ----
    coffee = (74, 40, 22)
    coffee_hi = (122, 76, 42)
    c.blob(692, 926, 252, 66, 0.15, 1.3, (84, 44, 24))
    c.blob(676, 918, 212, 52, 0.13, 4.1, (98, 56, 30))
    c.blob(652, 910, 140, 34, 0.12, 2.2, (112, 66, 36), 0.8)
    # stream from mug mouth down into the puddle
    c.polygon([(656, 826), (696, 838), (664, 918), (606, 910)], coffee)
    # glossy highlights so the spill reads as liquid coffee
    c.ellipse(572, 904, 86, 14, (186, 130, 80), 0.9)
    c.ellipse(764, 942, 64, 11, (186, 130, 80), 0.75)
    c.ellipse(664, 956, 44, 8, (200, 148, 96), 0.7)
    for x, y, r in [(348, 946, 14), (420, 972, 10), (918, 946, 13),
                    (946, 902, 9), (508, 852, 8), (330, 902, 8)]:
        c.ellipse(x, y, r, r * 0.55, coffee)
        c.ellipse(x - r * 0.3, y - r * 0.2, r * 0.35, r * 0.2, coffee_hi, 0.8)
    # wet paw-print trail across the foreground, puddle -> suspect
    for x, y, s in [(412, 962, 1.05), (348, 938, 0.95), (448, 988, 0.9)]:
        c.ellipse(x, y, 16 * s, 12 * s, coffee, 0.9)
        for dx, dy in [(-17, -14), (-6, -20), (6, -20), (17, -14)]:
            c.ellipse(x + dx * s, y + dy * s, 6.5 * s, 8 * s, coffee, 0.9)

    # ================= THE CAT =================
    fur = (240, 150, 64)
    fur_dark = (214, 112, 40)
    fur_light = (252, 190, 112)
    cream = (255, 240, 218)
    outline = (146, 76, 30)

    # haunches + sitting body (pear)
    c.ellipse(238, 820, 104, 96, outline)
    c.ellipse(238, 816, 98, 92, fur)
    c.ellipse(542, 820, 104, 96, outline)
    c.ellipse(542, 816, 98, 92, fur)
    c.ellipse(390, 668, 196, 246, outline)
    c.ellipse(390, 662, 190, 240, fur)
    c.ellipse(390, 640, 150, 205, fur_light, 0.55)
    # cream chest
    c.ellipse(390, 716, 104, 168, cream)
    c.ellipse(390, 690, 84, 140, (255, 248, 232))
    # body stripes
    for x, y, ln in [(232, 610, 56), (226, 676, 62), (548, 610, 56),
                     (554, 676, 62)]:
        c.capsule(x, y, x + (ln if x < 390 else -ln), y + 16, 11, fur_dark, 0.8)
    # haunch paws peeking out
    for x in (212, 568):
        c.ellipse(x, 904, 56, 30, outline)
        c.ellipse(x, 900, 52, 27, fur_light)
        for dx in (-20, 0, 20):
            c.capsule(x + dx, 884, x + dx, 902, 3, outline, 0.7)

    # tail wrapped neatly round the front, striped, cream tip tucked in
    c.bezier((578, 800), (648, 892), (528, 934), 32, outline)
    c.bezier((578, 800), (648, 892), (528, 934), 26, fur)
    for t in (0.35, 0.6, 0.82):
        x = (1 - t) ** 2 * 578 + 2 * (1 - t) * t * 648 + t * t * 528
        y = (1 - t) ** 2 * 800 + 2 * (1 - t) * t * 892 + t * t * 934
        c.ellipse(x, y, 11, 23, fur_dark, 0.85)
    c.ellipse(528, 934, 27, 21, cream)

    # front legs: dead straight, paws together — nothing to see here
    for x in (338, 442):
        c.capsule(x, 742, x, 884, 40, outline)
        c.capsule(x, 742, x, 884, 34, fur)
        c.capsule(x - 12, 760, x - 12, 862, 10, fur_light, 0.7)
        c.ellipse(x, 898, 46, 30, outline)
        c.ellipse(x, 894, 42, 27, cream)
        for dx in (-16, 16):
            c.capsule(x + dx, 878, x + dx, 896, 3, outline, 0.65)
    # one paw tip is, regrettably, coffee-stained
    c.ellipse(462, 906, 20, 13, coffee, 0.9)
    c.ellipse(456, 900, 8, 5, coffee_hi, 0.9)

    # ears (behind head)
    for pts, inner in [([(252, 300), (232, 132), (382, 208)],
                        [(272, 272), (262, 178), (344, 222)]),
                       ([(528, 300), (548, 132), (398, 208)],
                        [(508, 272), (518, 178), (436, 222)])]:
        c.polygon(pts, outline)
        cx = sum(p[0] for p in pts) / 3; cy = sum(p[1] for p in pts) / 3
        c.polygon([(cx + (x - cx) * 0.88, cy + (y - cy) * 0.88)
                   for x, y in pts], fur)
        c.polygon(inner, (248, 164, 158))
        c.polygon([(cx + (x - cx) * 0.55, cy + (y - cy) * 0.55 + 14)
                   for x, y in inner], (252, 196, 188))

    # head — big, round, facing the viewer
    c.ellipse(390, 382, 196, 182, outline)
    c.ellipse(390, 376, 190, 176, fur)
    c.ellipse(330, 320, 120, 100, fur_light, 0.5)
    # cheek fluff
    for x in (212, 568):
        c.polygon([(x, 430), (x + (-34 if x < 390 else 34), 486),
                   (x + (18 if x < 390 else -18), 500)], fur)
    # forehead stripes
    for x, ln in [(322, 52), (390, 64), (458, 52)]:
        c.capsule(x, 216, x, 216 + ln, 10, fur_dark, 0.85)
    # cream muzzle
    c.ellipse(390, 478, 104, 66, cream)
    c.ellipse(390, 468, 86, 54, (255, 248, 232))

    # HUGE innocent eyes, pupils slid sideways toward the evidence
    for ex in (308, 472):
        c.ellipse(ex, 382, 58, 68, outline)
        c.ellipse(ex, 382, 54, 64, (255, 255, 255))
        c.ellipse(ex + 13, 388, 38, 48, (84, 168, 92))       # iris
        c.ellipse(ex + 13, 388, 38, 48, (60, 140, 74), 0.35)
        c.ellipse(ex + 15, 390, 25, 36, (24, 22, 26))        # dilated pupil
        c.ellipse(ex + 4, 366, 12, 16, (255, 255, 255))      # catchlights
        c.ellipse(ex + 24, 406, 6, 8, (255, 255, 255), 0.9)
    # raised brows — who, me?
    c.bezier((262, 300), (308, 276), (354, 298), 7, outline)
    c.bezier((426, 298), (472, 276), (518, 300), 7, outline)
    # nose + flat deadpan mouth
    c.polygon([(368, 452), (412, 452), (390, 476)], (238, 110, 124))
    c.capsule(390, 476, 390, 492, 4, outline)
    c.capsule(356, 498, 424, 498, 5, outline)
    # blush + whiskers
    for x in (262, 518):
        c.ellipse(x, 462, 34, 18, (250, 160, 130), 0.45)
    for sgn in (-1, 1):
        for dy, tilt in [(-16, -26), (2, -4), (20, 20)]:
            c.capsule(390 + sgn * 78, 466 + dy,
                      390 + sgn * 196, 466 + dy + tilt, 3.5,
                      (255, 250, 238), 0.9)

    # ================= TOPPLED MUG =================
    mug = (216, 62, 52)
    mug_dark = (168, 38, 34)
    mug_light = (244, 110, 92)
    # handle looped high off the fallen body, hole clearly visible
    c.bezier((758, 686), (812, 500), (868, 652), 30, mug_dark)
    c.bezier((758, 686), (812, 500), (868, 652), 21, mug)
    c.bezier((772, 656), (814, 528), (852, 630), 6, mug_light, 0.8)
    # body: fat capsule lying on its side, mouth toward the cat
    c.capsule(700, 782, 862, 724, 92, mug_dark)
    c.capsule(700, 778, 862, 720, 86, mug)
    c.capsule(716, 736, 848, 686, 20, mug_light, 0.75)
    c.capsule(724, 822, 844, 768, 14, mug_dark, 0.55)
    # big cream paw motif on the mug (no lettering)
    c.ellipse(802, 752, 24, 20, cream)
    for dx, dy in [(-27, -22), (-10, -30), (9, -30), (26, -21)]:
        c.ellipse(802 + dx, 752 + dy, 10, 13, cream)
    # base (far end) and open mouth (near end, coffee still in it)
    c.ellipse(868, 722, 34, 84, mug_dark)
    c.ellipse(864, 722, 28, 78, mug)
    c.ellipse(688, 784, 50, 92, mug_dark)
    c.ellipse(688, 784, 44, 86, cream)
    c.ellipse(690, 786, 36, 76, coffee)
    c.ellipse(682, 752, 16, 34, coffee_hi, 0.85)
    # last drip escaping the rim
    c.ellipse(656, 852, 10, 16, coffee)
    c.ellipse(652, 846, 4, 6, coffee_hi)
    # splash droplets mid-air + steam wisps: it JUST happened
    for x, y, r in [(600, 752, 9), (636, 700, 7), (664, 656, 6)]:
        c.ellipse(x, y, r, r * 1.25, coffee)
    for x0 in (700, 756):
        c.bezier((x0, 660), (x0 - 26, 600), (x0 + 8, 540), 6,
                 (255, 252, 246), 0.5)
        c.bezier((x0 + 8, 540), (x0 + 34, 486), (x0 + 4, 436), 5,
                 (255, 252, 246), 0.35)


def downscale(buf):
    out = bytearray(1024 * 1024 * 3)
    stride = W * 3
    for y in range(1024):
        r0 = (2 * y) * stride
        r1 = r0 + stride
        o = y * 1024 * 3
        for x in range(1024):
            i0 = r0 + x * 6
            i1 = r1 + x * 6
            out[o] = (buf[i0] + buf[i0 + 3] + buf[i1] + buf[i1 + 3]) >> 2
            out[o + 1] = (buf[i0 + 1] + buf[i0 + 4] + buf[i1 + 1]
                          + buf[i1 + 4]) >> 2
            out[o + 2] = (buf[i0 + 2] + buf[i0 + 5] + buf[i1 + 2]
                          + buf[i1 + 5]) >> 2
            o += 3
    return bytes(out)


def write_png(path, pixels):
    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data
                + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))
    raw = b"".join(b"\x00" + pixels[y * 3072:(y + 1) * 3072]
                   for y in range(1024))
    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", 1024, 1024, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(raw, 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)


def main():
    c = Canvas()
    draw(c)
    pixels = downscale(c.buf)
    try:
        os.makedirs("/output", exist_ok=True)
        write_png("/output/entry.png", pixels)
    except OSError:
        write_png("entry.png", pixels)


if __name__ == "__main__":
    main()
