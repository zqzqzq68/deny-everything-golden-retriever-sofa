#!/usr/bin/env python3
"""Deny Everything: a golden retriever, an exploded cushion, total innocence.

Pure standard library. Draws one 1024x1024 editorial cartoon to
$MAKEFUN_OUTPUT_DIR/entry.png (falling back to /output/entry.png).
Rendered at 2x and box-downscaled for clean cartoon edges.
"""
import math
import os
import struct
import zlib

S = 2                      # supersample factor
W = H = 1024
CW, CH = W * S, H * S
px = bytearray(CW * CH * 3)

INK = (38, 32, 40)
WALL = (246, 231, 205)
WALL2 = (238, 216, 178)
FLOOR = (176, 116, 72)
FLOOR2 = (158, 100, 60)
RUG = (178, 58, 62)
RUG2 = (146, 42, 52)
TEAL = (23, 128, 124)
TEAL_D = (15, 96, 96)
TEAL_L = (52, 160, 152)
GOLD = (232, 168, 76)
GOLD_D = (196, 128, 52)
GOLD_L = (248, 200, 116)
CREAM = (252, 236, 196)
FLUFF = (255, 253, 248)
FLUFF_SH = (214, 220, 228)
PINK = (240, 150, 150)


def put(x, y, c):
    if 0 <= x < CW and 0 <= y < CH:
        i = (y * CW + x) * 3
        px[i:i + 3] = bytes(c)


def rect(x0, y0, x1, y1, c):
    x0, y0, x1, y1 = int(x0 * S), int(y0 * S), int(x1 * S), int(y1 * S)
    row = bytes(c) * max(0, x1 - x0)
    for y in range(max(0, y0), min(CH, y1)):
        i = (y * CW + max(0, x0)) * 3
        px[i:i + len(row)] = row


def ellipse(cx, cy, rx, ry, c):
    cx, cy, rx, ry = cx * S, cy * S, rx * S, ry * S
    for y in range(int(cy - ry), int(cy + ry) + 1):
        if not 0 <= y < CH:
            continue
        t = (y - cy) / ry
        if abs(t) >= 1:
            continue
        dx = rx * math.sqrt(1 - t * t)
        x0, x1 = max(0, int(cx - dx)), min(CW, int(cx + dx))
        i = (y * CW + x0) * 3
        px[i:i + (x1 - x0) * 3] = bytes(c) * (x1 - x0)


def poly(points, c):
    pts = [(x * S, y * S) for x, y in points]
    ys = [p[1] for p in pts]
    for y in range(max(0, int(min(ys))), min(CH, int(max(ys)) + 1)):
        nodes = []
        for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]):
            if (y0 <= y < y1) or (y1 <= y < y0):
                nodes.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
        nodes.sort()
        for a, b in zip(nodes[::2], nodes[1::2]):
            x0, x1 = max(0, int(a)), min(CW, int(b))
            i = (y * CW + x0) * 3
            px[i:i + (x1 - x0) * 3] = bytes(c) * (x1 - x0)


def line(x0, y0, x1, y1, w, c):
    steps = max(2, int(math.hypot(x1 - x0, y1 - y0) * S))
    for i in range(steps + 1):
        t = i / steps
        ellipse(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, w / 2, w / 2, c)


def curve(points, w, c):
    for a, b in zip(points, points[1:]):
        line(a[0], a[1], b[0], b[1], w, c)


def rrect(x0, y0, x1, y1, r, c):
    rect(x0 + r, y0, x1 - r, y1, c)
    rect(x0, y0 + r, x1, y1 - r, c)
    for cx, cy in ((x0 + r, y0 + r), (x1 - r, y0 + r),
                   (x0 + r, y1 - r), (x1 - r, y1 - r)):
        ellipse(cx, cy, r, r, c)


def puff(cx, cy, r, outline=True):
    """One cloud of cushion stuffing: shadow base, white lobes, ink hint."""
    if outline:
        ellipse(cx, cy + r * 0.16, r * 1.04, r * 0.72, FLUFF_SH)
    for dx, dy, rr in ((-0.55, 0.12, 0.55), (0.0, -0.28, 0.72),
                       (0.58, 0.10, 0.58), (-0.18, 0.28, 0.62),
                       (0.30, 0.30, 0.55)):
        ellipse(cx + dx * r, cy + dy * r, rr * r, rr * r * 0.82, FLUFF)
    # one soft fibre curve, offset per puff so they do not stamp alike
    k = ((int(cx) * 7 + int(cy) * 13) % 5 - 2) * 0.09
    curve([(cx + (k - 0.36) * r, cy + r * 0.22), (cx + k * r, cy + r * 0.34),
           (cx + (k + 0.38) * r, cy + r * 0.2)], max(3, r * 0.06), FLUFF_SH)


def room():
    rect(0, 0, W, 760, WALL)
    rect(0, 700, W, 760, WALL2)
    rect(0, 760, W, H, FLOOR)
    for x in range(-200, 1200, 170):
        line(x, 1024, x + 90, 762, 5, FLOOR2)
    line(0, 760, W, 760, 7, INK)
    # crooked picture frame, knocked askew by the blast
    poly([(96, 96), (286, 70), (302, 238), (112, 264)], INK)
    poly([(112, 110), (272, 88), (286, 224), (126, 246)], (250, 244, 224))
    ellipse(198, 168, 44, 34, GOLD)          # the dog in happier times
    ellipse(166, 150, 16, 30, GOLD_D)
    ellipse(232, 150, 16, 30, GOLD_D)
    ellipse(198, 184, 22, 15, CREAM)
    ellipse(198, 176, 8, 6, INK)
    # wall clock, hands stopped at the moment of the crime
    ellipse(838, 158, 66, 66, INK)
    ellipse(838, 158, 56, 56, (252, 250, 240))
    line(838, 158, 838, 118, 7, INK)
    line(838, 158, 872, 176, 7, INK)
    ellipse(838, 158, 7, 7, RUG)
    # rug
    ellipse(512, 946, 470, 84, RUG2)
    ellipse(512, 940, 440, 74, RUG)
    ellipse(512, 940, 372, 56, (196, 84, 80))


def sofa():
    # shadow, legs
    ellipse(512, 884, 430, 44, (120, 74, 44))
    for x in (168, 826):
        poly([(x, 820), (x + 34, 820), (x + 26, 892), (x + 6, 892)], INK)
    # back
    rrect(128, 330, 896, 700, 70, INK)
    rrect(140, 342, 884, 692, 62, TEAL)
    rrect(170, 368, 854, 560, 48, TEAL_L)
    rrect(186, 382, 838, 548, 42, TEAL)
    # back cushions: left and right intact, middle one has seen things
    for x0, x1 in ((196, 396), (628, 828)):
        rrect(x0, 392, x1, 586, 34, INK)
        rrect(x0 + 8, 400, x1 - 8, 578, 28, TEAL_L)
        line(x0 + 26, 424, x1 - 26, 424, 6, TEAL_D)
    # base
    rrect(120, 640, 904, 846, 44, INK)
    rrect(132, 652, 892, 834, 38, TEAL_D)
    # seat cushions left / right
    for x0, x1 in ((196, 402), (622, 828)):
        rrect(x0, 612, x1, 726, 30, INK)
        rrect(x0 + 8, 620, x1 - 8, 718, 24, TEAL)
        line(x0 + 30, 648, x1 - 30, 648, 6, TEAL_L)
    # the exploded middle cushion: dark crater, torn flaps, burst seam
    poly([(386, 600), (638, 600), (656, 736), (370, 736)], INK)
    poly([(398, 612), (626, 612), (642, 724), (384, 724)], (40, 46, 54))
    # jagged fabric flaps peeling outward, big enough to read at a glance
    poly([(398, 612), (478, 656), (430, 690), (462, 716), (392, 706),
          (378, 648)], TEAL_L)
    poly([(626, 612), (548, 658), (598, 692), (564, 718), (634, 708),
          (648, 650)], TEAL_L)
    poly([(440, 724), (512, 668), (586, 724), (512, 740)], TEAL)
    # torn white lining strips hanging from the burst seam
    poly([(420, 614), (452, 614), (438, 676), (424, 640)], FLUFF)
    poly([(578, 614), (606, 614), (600, 646), (590, 678)], FLUFF)
    # burst stitching: little white dashes flying off the seam
    for x, y, dx, dy in ((428, 606, -16, -12), (486, 600, -6, -18),
                         (548, 600, 8, -18), (600, 608, 18, -10),
                         (404, 668, -22, 2), (624, 668, 22, 2)):
        line(x, y, x + dx, y + dy, 6, FLUFF)
    # arms
    for x0, x1 in ((104, 222), (802, 920)):
        rrect(x0, 500, x1, 830, 52, INK)
        rrect(x0 + 10, 512, x1 - 10, 820, 44, TEAL)
        ellipse((x0 + x1) / 2, 540, 46, 30, TEAL_L)


def dog():
    cx = 512
    # tail thumping happily against the wreckage (right side), wag arcs
    curve([(618, 740), (700, 706), (756, 640)], 46, INK)
    curve([(618, 738), (698, 704), (752, 640)], 35, GOLD_D)
    ellipse(758, 634, 32, 25, GOLD_L)
    # haunches spread wide, planted in the crater
    ellipse(cx - 118, 724, 96, 84, INK)
    ellipse(cx + 118, 724, 96, 84, INK)
    ellipse(cx - 118, 718, 86, 76, GOLD)
    ellipse(cx + 118, 718, 86, 76, GOLD)
    # hind paws splayed out front, toes up
    for sx in (-1, 1):
        ellipse(cx + sx * 168, 796, 58, 30, INK)
        ellipse(cx + sx * 168, 790, 50, 24, GOLD_L)
        for t in (-26, 0, 26):
            line(cx + sx * 168 + t, 776, cx + sx * 168 + t, 792, 5, GOLD_D)
    # torso: chest out, posture of a dog with nothing to hide
    poly([(cx - 118, 800), (cx - 108, 580), (cx - 76, 462),
          (cx + 76, 462), (cx + 108, 580), (cx + 118, 800)], INK)
    poly([(cx - 108, 794), (cx - 98, 582), (cx - 68, 474),
          (cx + 68, 474), (cx + 98, 582), (cx + 108, 794)], GOLD)
    # cream chest bib with a feathery ruff up to the chin
    poly([(cx - 62, 790), (cx - 70, 590), (cx - 44, 492),
          (cx + 44, 492), (cx + 70, 590), (cx + 62, 790)], CREAM)
    ellipse(cx, 506, 46, 30, CREAM)
    # front legs: ramrod straight, paws placed neatly together
    for sx in (-1, 1):
        rrect(cx + sx * 52 - 27, 620, cx + sx * 52 + 27, 806, 24, INK)
        rrect(cx + sx * 52 - 19, 628, cx + sx * 52 + 19, 798, 18, GOLD_L)
        ellipse(cx + sx * 52, 806, 34, 20, INK)
        ellipse(cx + sx * 52, 802, 28, 16, CREAM)
        for t in (-14, 0, 14):
            line(cx + sx * 52 + t, 792, cx + sx * 52 + t, 806, 4, GOLD_D)
    # one paw pinning a torn scrap of teal fabric. Coincidence, surely.
    poly([(cx + 24, 812), (cx + 118, 796), (cx + 132, 830),
          (cx + 52, 842)], TEAL_L)
    line(cx + 40, 824, cx + 116, 812, 5, TEAL_D)
    # ears: long, floppy, feathery
    for sx in (-1, 1):
        poly([(cx + sx * 78, 268), (cx + sx * 148, 300),
              (cx + sx * 140, 452), (cx + sx * 104, 486),
              (cx + sx * 74, 430)], INK)
        poly([(cx + sx * 80, 282), (cx + sx * 136, 310),
              (cx + sx * 128, 444), (cx + sx * 104, 468),
              (cx + sx * 80, 424)], GOLD_D)
        curve([(cx + sx * 104, 330), (cx + sx * 112, 400),
               (cx + sx * 106, 452)], 7, (170, 106, 42))
    # head held high
    ellipse(cx, 360, 118, 112, INK)
    ellipse(cx, 354, 108, 104, GOLD)
    ellipse(cx, 300, 84, 58, GOLD_L)          # forehead sheen
    # muzzle
    ellipse(cx, 424, 66, 50, INK)
    ellipse(cx, 420, 58, 44, CREAM)
    ellipse(cx, 398, 30, 21, INK)             # nose
    ellipse(cx - 10, 390, 10, 6, (120, 116, 128))
    # mouth: a tiny smug smirk, lifted on one side. Nothing happened.
    line(cx, 418, cx, 434, 6, INK)
    curve([(cx - 36, 442), (cx - 14, 450), (cx + 8, 448),
           (cx + 34, 436)], 7, INK)
    # a single wisp of stuffing stuck to the chin. Evidence? What evidence.
    puff(cx + 44, 452, 20)
    # cheeks
    ellipse(cx - 84, 420, 22, 14, PINK)
    ellipse(cx + 84, 420, 22, 14, PINK)
    # eyes: wide, innocent, looking pointedly off to the side
    for sx in (-1, 1):
        ellipse(cx + sx * 52, 352, 27, 31, INK)
        ellipse(cx + sx * 52, 350, 22, 27, (255, 255, 255))
        ellipse(cx + sx * 52 + 11, 348, 12, 15, INK)   # pupils slid sideways
        ellipse(cx + sx * 52 + 15, 342, 4, 5, (255, 255, 255))
        # heavy, unbothered eyelid line over the top of each eye
        curve([(cx + sx * 52 - 24, 338), (cx + sx * 52, 326),
               (cx + sx * 52 + 24, 338)], 8, GOLD_D)
        # brows arched high and level: who, me?
        curve([(cx + sx * 20, 292), (cx + sx * 40, 284),
               (cx + sx * 62, 286), (cx + sx * 84, 298)], 8, GOLD_D)
    # fluff toupee, worn with dignity
    puff(cx - 6, 244, 52)
    puff(cx + 52, 262, 30)


def torn_flaps():
    """Burst-cushion evidence drawn over the dog's haunches so it reads:
    dark crater mouths, jagged teal flaps and hanging white lining."""
    for sx in (-1, 1):
        cx = 512 + sx * 150
        # jagged crater mouth: torn top edge, not a neat rectangle
        poly([(cx - sx * 58, 626), (cx - sx * 30, 606), (cx, 630),
              (cx + sx * 34, 608), (cx + sx * 66, 634),
              (cx + sx * 56, 726), (cx - sx * 50, 730)], INK)
        poly([(cx - sx * 46, 632), (cx - sx * 24, 618), (cx, 638),
              (cx + sx * 28, 620), (cx + sx * 54, 640),
              (cx + sx * 46, 714), (cx - sx * 40, 718)], (40, 46, 54))
        # jagged fabric flap peeling outward and down
        poly([(cx + sx * 50, 652), (cx + sx * 122, 692),
              (cx + sx * 70, 706), (cx + sx * 108, 748),
              (cx + sx * 40, 726)], TEAL_L)
        line(cx + sx * 56, 668, cx + sx * 104, 696, 5, TEAL_D)
        # white lining strip hanging out of the tear
        poly([(cx + sx * 6, 626), (cx + sx * 34, 630),
              (cx + sx * 22, 700), (cx + sx * 2, 668)], FLUFF)
        # snapped stitches along the burst seam
        for i in range(4):
            x = cx - sx * 40 + sx * i * 30
            line(x, 606, x + sx * 10, 592, 6, FLUFF)


def fluff_storm():
    # stuffing erupting around the dog, throne-like, paws left visible
    for cx, cy, r in ((330, 664, 48), (694, 664, 48), (512, 846, 58),
                      (372, 782, 48), (656, 782, 48), (316, 726, 40),
                      (712, 726, 40)):
        puff(cx, cy, r)
    # drifts on the intact cushions and arms
    for cx, cy, r in ((280, 616, 40), (748, 616, 42), (162, 512, 36),
                      (862, 512, 38), (238, 700, 34), (792, 702, 34)):
        puff(cx, cy, r)
    # floor drifts and a trail of paw prints through the fluff
    for cx, cy, r in ((150, 906, 58), (874, 900, 62), (300, 948, 52),
                      (726, 950, 54), (512, 972, 60), (96, 848, 38),
                      (934, 842, 40)):
        puff(cx, cy, r)
    for x, y in ((356, 902), (420, 928), (610, 930), (676, 904)):
        ellipse(x, y, 17, 12, FLUFF_SH)
        for dx in (-16, -6, 6, 16):
            ellipse(x + dx, y - 15, 6, 8, FLUFF_SH)
    # airborne puffs, still settling
    for cx, cy, r in ((214, 330, 30), (806, 318, 34), (330, 196, 26),
                      (700, 178, 28), (512, 128, 24), (140, 470, 26),
                      (890, 452, 28), (404, 282, 20), (628, 270, 21),
                      (262, 560, 22), (766, 556, 23)):
        puff(cx, cy, r)
    # loose strands drifting down
    for x, y in ((300, 420), (724, 410), (448, 168), (584, 150),
                 (196, 640), (838, 636)):
        curve([(x, y), (x + 14, y + 22), (x + 4, y + 44)], 5, FLUFF_SH)


def write_png(path):
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        for x in range(W):
            r = g = b = 0
            for dy in range(S):
                base = ((y * S + dy) * CW + x * S) * 3
                for dx in range(S):
                    i = base + dx * 3
                    r += px[i]; g += px[i + 1]; b += px[i + 2]
            n = S * S
            raw += bytes((r // n, g // n, b // n))

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)


def main():
    room()
    sofa()
    dog()
    torn_flaps()
    fluff_storm()
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    write_png(os.path.join(out_dir, "entry.png"))


if __name__ == "__main__":
    main()
