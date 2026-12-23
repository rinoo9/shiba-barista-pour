import math
import os
import struct
import zlib

W = 1024
H = 1024
px = bytearray(W * H * 3)


def clamp(v):
    return 0 if v < 0 else 255 if v > 255 else int(v)


def blend(x, y, col, a=1.0):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        if a >= 1.0:
            px[i], px[i + 1], px[i + 2] = col[0], col[1], col[2]
        else:
            px[i] = clamp(px[i] * (1 - a) + col[0] * a)
            px[i + 1] = clamp(px[i + 1] * (1 - a) + col[1] * a)
            px[i + 2] = clamp(px[i + 2] * (1 - a) + col[2] * a)


def rect(x0, y0, x1, y1, col, a=1.0):
    for y in range(max(0, int(y0)), min(H, int(y1))):
        for x in range(max(0, int(x0)), min(W, int(x1))):
            blend(x, y, col, a)


def ellipse(cx, cy, rx, ry, col, a=1.0, rot=0.0):
    cr, sr = math.cos(rot), math.sin(rot)
    ext = int(math.hypot(rx, ry)) + 2
    for y in range(int(cy - ext), int(cy + ext)):
        for x in range(int(cx - ext), int(cx + ext)):
            dx, dy = x - cx, y - cy
            u = (dx * cr + dy * sr) / rx
            v = (-dx * sr + dy * cr) / ry
            d = u * u + v * v
            if d <= 1.0:
                edge = 1.0 if d < 0.94 else max(0.0, (1.0 - d) / 0.06)
                blend(x, y, col, a * edge)


def circle(cx, cy, r, col, a=1.0):
    ellipse(cx, cy, r, r, col, a)


def poly(points, col, a=1.0):
    ys = [p[1] for p in points]
    for y in range(max(0, int(min(ys))), min(H, int(max(ys)) + 1)):
        nodes = []
        n = len(points)
        for i in range(n):
            x1, y1 = points[i]
            x2, y2 = points[(i + 1) % n]
            if (y1 <= y < y2) or (y2 <= y < y1):
                nodes.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        nodes.sort()
        for i in range(0, len(nodes) - 1, 2):
            for x in range(max(0, int(nodes[i])), min(W, int(nodes[i + 1]) + 1)):
                blend(x, y, col, a)


def line(x1, y1, x2, y2, width, col, a=1.0):
    steps = max(2, int(math.hypot(x2 - x1, y2 - y1)))
    for s in range(steps + 1):
        t = s / steps
        circle(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t, width / 2, col, a)


def curve(pts, width, col, a=1.0):
    for i in range(len(pts) - 1):
        line(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1], width, col, a)


def ring(cx, cy, rx, ry, width, col, a=1.0, a0=0.0, a1=6.2832, rot=0.0):
    steps = max(24, int((a1 - a0) * max(rx, ry) * 1.4))
    prev = None
    for s in range(steps + 1):
        t = a0 + (a1 - a0) * s / steps
        ex, ey = rx * math.cos(t), ry * math.sin(t)
        x = cx + ex * math.cos(rot) - ey * math.sin(rot)
        y = cy + ex * math.sin(rot) + ey * math.cos(rot)
        if prev:
            line(prev[0], prev[1], x, y, width, col, a)
        prev = (x, y)


def rnd(seed):
    seed = (seed * 1103515245 + 12345) & 0x7FFFFFFF
    return seed, seed / 0x7FFFFFFF


INK = (74, 42, 28)
CREAM = (255, 243, 219)
ORANGE = (224, 138, 62)
ORANGE_D = (190, 102, 40)
ORANGE_L = (244, 178, 98)
TEAL = (38, 122, 116)
TEAL_D = (25, 88, 86)
WOOD = (146, 90, 52)
WOOD_D = (110, 63, 36)

# warm cafe wall, vertical gradient with soft bands
for y in range(H):
    t = y / H
    col = (clamp(250 - 62 * t), clamp(214 - 66 * t), clamp(164 - 58 * t))
    rect(0, y, W, y + 1, col)
for i in range(9):
    rect(i * 128, 0, i * 128 + 3, 760, (214, 158, 104), 0.35)

# arched window, left, morning light
ellipse(168, 252, 128, 150, (255, 236, 190))
rect(42, 252, 294, 560, (255, 236, 190))
ellipse(168, 252, 104, 126, (186, 220, 214))
rect(66, 252, 270, 536, (186, 220, 214))
circle(214, 196, 42, (255, 214, 120))
ellipse(120, 300, 86, 34, (255, 250, 232), 0.85)
ellipse(214, 360, 92, 30, (255, 250, 232), 0.7)
poly([(66, 536), (150, 430), (230, 500), (270, 452), (270, 536)], (116, 160, 128))
line(168, 128, 168, 536, 10, WOOD_D)
line(66, 392, 270, 392, 10, WOOD_D)
ring(168, 252, 116, 138, 12, WOOD_D, 1.0, 3.14, 6.29)
rect(42, 252, 54, 548, WOOD_D)
rect(282, 252, 294, 548, WOOD_D)
rect(36, 536, 300, 556, WOOD_D)

# menu board, right
rect(742, 92, 982, 330, (62, 58, 54))
rect(758, 108, 966, 314, (84, 78, 70))
for i, wdt in enumerate((150, 112, 168, 96, 138)):
    rect(786, 142 + i * 34, 786 + wdt, 150 + i * 34, (246, 232, 200), 0.9)
    circle(950, 146 + i * 34, 7, (244, 178, 98))
ellipse(862, 122, 34, 10, (246, 232, 200), 0.9)

# shelf with jars and cups
rect(330, 150, 700, 166, WOOD_D)
for i, (jx, jc) in enumerate(((366, (150, 96, 52)), (436, (96, 62, 38)), (506, (176, 118, 66)))):
    rect(jx, 84, jx + 54, 150, jc)
    rect(jx - 3, 74, jx + 57, 88, WOOD_D)
    ellipse(jx + 27, 118, 15, 20, CREAM, 0.55)
for i in range(4):
    cx = 592 + i * 30
    rect(cx, 116, cx + 24, 150, (250, 246, 236))
    rect(cx, 116, cx + 24, 124, TEAL)

# hanging lamps
for lx in (392, 612, 838):
    line(lx, 0, lx, 66, 6, INK)
    poly([(lx - 54, 118), (lx + 54, 118), (lx + 24, 62), (lx - 24, 62)], TEAL_D)
    circle(lx, 126, 17, (255, 220, 140))
    ellipse(lx, 170, 92, 58, (255, 220, 140), 0.16)

# bokeh sparkles
seed = 424242
for i in range(70):
    seed, r1 = rnd(seed)
    seed, r2 = rnd(seed)
    seed, r3 = rnd(seed)
    circle(30 + r1 * 964, 40 + r2 * 620, 3 + r3 * 9, (255, 240, 205), 0.28)

# counter
rect(0, 742, W, H, WOOD)
rect(0, 742, W, 776, (178, 116, 66))
for i in range(7):
    line(0, 806 + i * 34, W, 796 + i * 34, 4, WOOD_D, 0.45)
seed = 777
for i in range(120):
    seed, r1 = rnd(seed)
    seed, r2 = rnd(seed)
    x, y = r1 * W, 786 + r2 * 220
    line(x, y, x + 40 + r1 * 70, y + 3, 3, WOOD_D, 0.28)

# plant on counter, far left
poly([(58, 742), (128, 742), (116, 672), (70, 672)], (196, 104, 66))
for ang in (-0.9, -0.45, 0.0, 0.45, 0.9):
    ex = 93 + math.sin(ang) * 74
    ey = 672 - math.cos(ang) * 92
    line(93, 676, ex, ey, 7, (70, 132, 84))
    ellipse(ex, ey, 17, 34, (92, 164, 102), 1.0, ang)

# Shiba body behind counter
ellipse(452, 700, 238, 250, ORANGE)
ellipse(452, 724, 196, 216, ORANGE_L, 0.55)
# apron
poly([(348, 560), (560, 560), (612, 820), (296, 820)], (250, 244, 226))
poly([(348, 560), (560, 560), (612, 820), (296, 820)], (0, 0, 0), 0.0)
curve([(348, 560), (316, 700), (296, 820)], 9, INK)
curve([(560, 560), (590, 700), (612, 820)], 9, INK)
line(348, 560, 560, 560, 9, INK)
rect(348, 560, 560, 596, TEAL)
ellipse(454, 700, 62, 48, (255, 250, 238))
ring(454, 700, 62, 48, 6, TEAL, 0.9)
ellipse(454, 694, 30, 17, (146, 90, 52))
ring(454, 694, 30, 17, 5, CREAM, 0.95)
rect(392, 760, 516, 820, (238, 228, 204))
line(392, 760, 516, 760, 6, TEAL)
# apron straps over shoulders
line(356, 566, 318, 462, 30, TEAL)
line(552, 566, 592, 462, 30, TEAL)
line(356, 566, 318, 462, 6, TEAL_D)
line(552, 566, 592, 462, 6, TEAL_D)

# ears
poly([(252, 348), (268, 112), (424, 244)], ORANGE_D)
poly([(652, 348), (636, 112), (480, 244)], ORANGE_D)
poly([(286, 312), (296, 172), (396, 250)], (250, 196, 164))
poly([(618, 312), (608, 172), (508, 250)], (250, 196, 164))
curve([(252, 348), (268, 112), (424, 244)], 10, INK)
curve([(652, 348), (636, 112), (480, 244)], 10, INK)

# head
ellipse(452, 404, 216, 196, ORANGE)
ellipse(452, 372, 196, 168, ORANGE_L, 0.5)
# cream cheeks and muzzle
ellipse(356, 492, 104, 92, CREAM)
ellipse(548, 492, 104, 92, CREAM)
ellipse(452, 516, 128, 94, (255, 248, 230))
ellipse(452, 286, 74, 58, ORANGE_L, 0.65)

# fur strokes on head
seed = 123456
for i in range(420):
    seed, r1 = rnd(seed)
    seed, r2 = rnd(seed)
    seed, r3 = rnd(seed)
    ang = r1 * 6.283
    rad = 0.35 + r2 * 0.62
    x = 452 + math.cos(ang) * 205 * rad
    y = 404 + math.sin(ang) * 185 * rad
    if y > 470 and abs(x - 452) < 150:
        continue
    tone = ORANGE_D if r3 > 0.5 else (250, 196, 118)
    line(x, y, x + 12 + r3 * 16, y + 5, 3, tone, 0.26)

# cap
ellipse(452, 252, 168, 66, TEAL)
ellipse(452, 238, 128, 46, (62, 150, 142), 0.8)
ellipse(452, 302, 198, 30, TEAL_D)
ellipse(452, 294, 198, 27, TEAL)
circle(452, 196, 16, (255, 214, 120))
ellipse(452, 294, 40, 15, CREAM)
ellipse(452, 292, 20, 8, (146, 90, 52))

# focused brows, eyes looking down-right at the pour
line(334, 398, 402, 412, 11, INK)
line(570, 398, 502, 412, 11, INK)
ellipse(372, 446, 27, 34, (48, 30, 24))
ellipse(532, 446, 27, 34, (48, 30, 24))
circle(382, 462, 10, (20, 14, 12))
circle(542, 462, 10, (20, 14, 12))
circle(388, 454, 5, (255, 255, 255))
circle(548, 454, 5, (255, 255, 255))
ellipse(306, 500, 34, 20, (244, 150, 130), 0.55)
ellipse(598, 500, 34, 20, (244, 150, 130), 0.55)

# nose, mouth, concentration tongue tip
ellipse(452, 508, 40, 28, (58, 36, 32))
ellipse(438, 496, 15, 9, (140, 104, 96))
line(452, 534, 452, 556, 8, INK)
ring(424, 552, 30, 20, 8, INK, 1.0, 0.2, 2.6)
ring(482, 552, 30, 20, 8, INK, 1.0, 0.5, 2.95)
ellipse(508, 578, 26, 36, (244, 138, 150), 1.0, -0.35)
line(512, 552, 500, 600, 5, (214, 104, 118))

# whisker dots and a determined forehead crease
for dx, dy in ((-64, 520), (-40, 536), (-88, 540), (64, 520), (40, 536), (88, 540)):
    circle(452 + dx, dy, 4, INK, 0.55)
line(452, 352, 452, 384, 7, ORANGE_D, 0.8)

# neckerchief over the apron bib
poly([(388, 600), (516, 600), (452, 672)], TEAL)
circle(452, 606, 17, TEAL_D)
# counter front covers the body below the apron
rect(0, 824, W, H, WOOD)
for i in range(6):
    line(0, 852 + i * 32, W, 844 + i * 32, 4, WOOD_D, 0.4)

# left paw resting on counter
ellipse(272, 776, 84, 48, ORANGE)
ellipse(272, 788, 66, 34, CREAM)
for tx in (232, 272, 312):
    line(tx, 764, tx, 800, 6, INK, 0.7)

# big cup foreground right, on saucer
ellipse(756, 934, 238, 52, (0, 0, 0), 0.18)
ellipse(756, 922, 232, 50, (250, 246, 236))
ellipse(756, 916, 176, 36, (226, 216, 198))
ring(930, 806, 62, 78, 30, (250, 246, 236), 1.0, -1.25, 1.25)
ring(930, 806, 62, 78, 8, INK, 0.55, -1.25, 1.25)
poly([(566, 742), (946, 742), (896, 918), (616, 918)], (252, 248, 238))
poly([(566, 742), (946, 742), (896, 918), (616, 918)], TEAL, 0.0)
curve([(566, 742), (596, 840), (616, 918)], 10, INK)
curve([(946, 742), (920, 840), (896, 918)], 10, INK)
line(616, 918, 896, 918, 10, INK)
rect(590, 820, 922, 856, TEAL, 0.92)
ellipse(756, 838, 44, 17, CREAM)
ellipse(756, 838, 22, 9, (146, 90, 52))
# coffee surface
ellipse(756, 742, 190, 52, (122, 72, 40))
ellipse(756, 742, 190, 52, (0, 0, 0), 0.0)
ring(756, 742, 190, 52, 10, INK, 0.8)
ellipse(700, 730, 96, 26, (160, 102, 58), 0.7)
# rosetta latte art: stem and leaves
line(756, 784, 756, 708, 6, CREAM)
for i in range(6):
    yy = 778 - i * 12
    spread = 108 - i * 14
    ellipse(756 - spread * 0.62, yy, spread * 0.42, 8, CREAM, 0.95, -0.34)
    ellipse(756 + spread * 0.62, yy, spread * 0.42, 8, CREAM, 0.95, 0.34)
ellipse(756, 704, 18, 10, CREAM)
ring(756, 742, 140, 38, 5, CREAM, 0.35)

# right arm reaching to pitcher
curve([(590, 620), (682, 596), (742, 560)], 74, ORANGE)
curve([(590, 620), (682, 596), (742, 560)], 74, ORANGE_L, 0.35)

# milk pitcher, tilted, spout over cup
poly([(700, 470), (856, 512), (826, 664), (716, 640)], (206, 214, 220))
poly([(700, 470), (856, 512), (826, 664), (716, 640)], (0, 0, 0), 0.0)
poly([(726, 486), (800, 506), (786, 640), (736, 628)], (238, 244, 248), 0.85)
ellipse(778, 491, 82, 26, (170, 182, 190), 1.0, 0.26)
ellipse(778, 488, 66, 19, (255, 252, 244), 1.0, 0.26)
poly([(700, 470), (648, 512), (706, 536)], (190, 200, 208))
curve([(700, 470), (648, 512), (706, 536)], 8, INK)
curve([(700, 470), (716, 640), (826, 664), (856, 512)], 9, INK)
ring(862, 576, 40, 62, 16, (150, 162, 172), 1.0, -1.3, 1.3)
line(736, 540, 748, 622, 10, (255, 255, 255), 0.75)
# paw gripping pitcher handle
ellipse(856, 562, 46, 40, ORANGE)
ellipse(856, 576, 34, 24, CREAM)
for tx in (834, 856, 878):
    line(tx, 552, tx - 3, 580, 5, INK, 0.55)

# milk stream from spout to rosetta
curve([(662, 524), (692, 596), (724, 668), (748, 716)], 13, (255, 252, 244))
curve([(662, 524), (692, 596), (724, 668), (748, 716)], 5, (255, 255, 255))
circle(752, 724, 13, CREAM)
circle(726, 736, 7, CREAM, 0.9)
circle(780, 736, 7, CREAM, 0.9)

# steam curls above cup
for sx, ph in ((618, 0.0), (892, 2.6)):
    pts = []
    for i in range(25):
        t = i / 24
        pts.append((sx + math.sin(ph + t * 6.0) * 18, 696 - t * 118))
    curve(pts, 8, (255, 250, 240), 0.42)

# croissant plate, left foreground
ellipse(196, 920, 150, 38, (250, 246, 236))
ellipse(196, 914, 112, 27, (226, 216, 198))
for i, (cx, cy, rr) in enumerate(((128, 892, 40), (176, 876, 48), (228, 878, 46), (268, 896, 36))):
    ellipse(cx, cy, rr, rr * 0.72, (216, 150, 78), 1.0, -0.3 + i * 0.2)
    ring(cx, cy, rr * 0.62, rr * 0.44, 6, (176, 110, 52), 0.8, 3.4, 5.9)

# scattered coffee beans
seed = 98765
for i in range(26):
    seed, r1 = rnd(seed)
    seed, r2 = rnd(seed)
    seed, r3 = rnd(seed)
    x, y = 70 + r1 * 880, 800 + r2 * 190
    if 560 < x < 960 and y < 950:
        continue
    ellipse(x, y, 15, 10, (96, 58, 34), 1.0, r3 * 3.14)
    line(x - 9, y, x + 9, y, 4, (64, 38, 24))

# soft vignette
for y in range(H):
    for x in range(0, W, 4):
        dx = (x - 512) / 620
        dy = (y - 500) / 620
        d = dx * dx + dy * dy
        if d > 0.72:
            a = min(0.30, (d - 0.72) * 0.55)
            for xx in range(x, min(W, x + 4)):
                blend(xx, y, (70, 38, 24), a)

# fine grain for a rich, textured render (deterministic)
seed = 20261223
for i in range(W * H):
    seed = (seed * 1103515245 + 12345) & 0x7FFFFFFF
    n = ((seed >> 9) % 7) - 3
    j = i * 3
    px[j] = clamp(px[j] + n)
    px[j + 1] = clamp(px[j + 1] + n)
    px[j + 2] = clamp(px[j + 2] + n)


def chunk(kind, data):
    return (struct.pack(">I", len(data)) + kind + data
            + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF))


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    raw = b"".join(b"\x00" + bytes(px[y * W * 3:(y + 1) * W * 3]) for y in range(H))
    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(raw, 9))
           + chunk(b"IEND", b""))
    path = os.path.join(out_dir, "entry.png")
    with open(path, "wb") as f:
        f.write(png)
    os.chmod(path, 0o644)
    print("entry.png", len(png))


if __name__ == "__main__":
    main()
