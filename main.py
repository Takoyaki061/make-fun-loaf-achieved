#!/usr/bin/env python3
"""Loaf Achieved: a flour-dusted robot hoists its first lopsided sourdough.

Stdlib-only vector-style renderer writing a 1024x1024 PNG.
Charm first (hopeful squinting face), comedy second (sagging loaf sliding
off a tilted board, flour everywhere), clarity always (one focal pair).
"""
import math
import os
import random
import struct
import sys
import zlib

W = H = 1024
px = bytearray(W * H * 3)


def blend(x, y, col, a=1.0):
    if 0 <= x < W and 0 <= y < H and a > 0:
        i = (y * W + x) * 3
        if a >= 1.0:
            px[i], px[i + 1], px[i + 2] = col
        else:
            px[i] = int(px[i] * (1 - a) + col[0] * a)
            px[i + 1] = int(px[i + 1] * (1 - a) + col[1] * a)
            px[i + 2] = int(px[i + 2] * (1 - a) + col[2] * a)


def ellipse(cx, cy, rx, ry, col, a=1.0, rot=0.0):
    c, s = math.cos(rot), math.sin(rot)
    ext = int(math.hypot(rx, ry)) + 2
    for y in range(int(cy - ext), int(cy + ext) + 1):
        for x in range(int(cx - ext), int(cx + ext) + 1):
            dx, dy = x - cx, y - cy
            u = (dx * c + dy * s) / rx
            v = (-dx * s + dy * c) / ry
            if u * u + v * v <= 1.0:
                blend(x, y, col, a)


def rrect(x0, y0, x1, y1, r, col, a=1.0):
    for y in range(int(y0), int(y1) + 1):
        for x in range(int(x0), int(x1) + 1):
            qx = max(x0 + r - x, 0, x - (x1 - r))
            qy = max(y0 + r - y, 0, y - (y1 - r))
            if qx * qx + qy * qy <= r * r:
                blend(x, y, col, a)


def poly(pts, col, a=1.0):
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    n = len(pts)
    for y in range(int(min(ys)), int(max(ys)) + 1):
        for x in range(int(min(xs)), int(max(xs)) + 1):
            inside = False
            j = n - 1
            for i in range(n):
                xi, yi = pts[i]
                xj, yj = pts[j]
                if (yi > y) != (yj > y) and x < (xj - xi) * (y - yi) / (yj - yi) + xi:
                    inside = not inside
                j = i
            if inside:
                blend(x, y, col, a)


def capsule(x1, y1, x2, y2, r, col, a=1.0):
    steps = max(2, int(math.hypot(x2 - x1, y2 - y1) / 3))
    for k in range(steps + 1):
        t = k / steps
        ellipse(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t, r, r, col, a)


def arc(cx, cy, rx, ry, a0, a1, r, col, alpha=1.0):
    steps = 90
    for k in range(steps + 1):
        t = a0 + (a1 - a0) * k / steps
        ellipse(cx + rx * math.cos(t), cy + ry * math.sin(t), r, r, col, alpha)


def background():
    top, bot = (255, 226, 178), (244, 164, 116)
    for y in range(H):
        t = y / H
        col = tuple(int(top[i] * (1 - t) + bot[i] * t) for i in range(3))
        row = bytes(col) * W
        px[y * W * 3:(y + 1) * W * 3] = row
    # arched window glow behind the hero pair
    ellipse(512, 470, 400, 430, (255, 240, 205), 0.85)
    ellipse(512, 470, 350, 380, (255, 248, 224), 0.9)
    # faint wall tiles at the edges only (keep centre clean)
    for gx in range(40, W, 128):
        capsule(gx, 60, gx, 760, 2, (232, 170, 120), 0.25)
    for gy in range(120, 760, 128):
        capsule(30, gy, 994, gy, 2, (232, 170, 120), 0.18)
    # shelves with two jars each side, small and warm
    for sx in (88, 800):
        rrect(sx, 300, sx + 140, 316, 6, (146, 90, 58))
        rrect(sx + 14, 238, 58 + sx, 300, 10, (196, 116, 78))
        rrect(sx + 72, 252, sx + 118, 300, 10, (112, 152, 138))
        ellipse(sx + 36, 238, 24, 9, (120, 72, 44))
        ellipse(sx + 95, 252, 25, 9, (84, 118, 106))
    # hanging pans, silhouettes in the top corners
    for cx, cy in ((150, 128), (874, 118)):
        capsule(cx, 20, cx, cy - 46, 5, (120, 76, 52))
        ellipse(cx, cy, 58, 58, (104, 96, 104))
        ellipse(cx, cy, 44, 44, (140, 132, 140))
        ellipse(cx - 14, cy - 16, 16, 10, (196, 188, 196), 0.8, -0.6)
    # counter
    poly([(0, 800), (1024, 800), (1024, 1024), (0, 1024)], (168, 102, 64))
    poly([(0, 800), (1024, 800), (1024, 838), (0, 838)], (196, 128, 80))
    for gx in range(60, W, 170):
        capsule(gx, 852, gx - 26, 1010, 3, (146, 86, 52), 0.6)


def flour_puff(cx, cy, scale, alpha=0.95):
    for dx, dy, r in ((-46, 8, 34), (0, -14, 46), (48, 10, 36), (6, 20, 40)):
        ellipse(cx + dx * scale, cy + dy * scale, r * scale, r * 0.78 * scale,
                (255, 253, 248), alpha)


def robot():
    teal, teal_d = (74, 160, 156), (48, 118, 118)
    cream, ink = (255, 238, 214), (44, 48, 64)
    # ground shadow + flour spill under feet
    ellipse(512, 918, 300, 44, (120, 66, 40), 0.45)
    flour_puff(360, 902, 1.15, 0.9)
    flour_puff(668, 908, 1.0, 0.9)
    # legs and big earnest shoes
    capsule(452, 800, 442, 884, 30, teal_d)
    capsule(572, 800, 584, 884, 30, teal_d)
    ellipse(428, 900, 66, 30, (196, 84, 70))
    ellipse(600, 900, 66, 30, (196, 84, 70))
    ellipse(410, 888, 34, 14, (226, 128, 108), 0.9, -0.2)
    ellipse(582, 888, 34, 14, (226, 128, 108), 0.9, -0.2)
    # arms raised in a V to the board (drawn before body so shoulders tuck in)
    capsule(392, 640, 252, 356, 34, teal_d)
    capsule(632, 640, 786, 392, 34, teal_d)
    capsule(392, 640, 252, 356, 24, teal)
    capsule(632, 640, 786, 392, 24, teal)
    # body
    rrect(372, 578, 652, 832, 96, teal_d)
    rrect(386, 590, 638, 820, 86, teal)
    ellipse(462, 652, 74, 44, (128, 198, 190), 0.65, -0.5)
    # apron, flour-dusted
    poly([(448, 612), (576, 612), (616, 812), (408, 812)], (255, 250, 238))
    poly([(448, 612), (576, 612), (588, 680), (436, 680)], (246, 236, 218))
    capsule(448, 614, 420, 560, 9, (255, 250, 238))
    capsule(576, 614, 604, 560, 9, (255, 250, 238))
    rrect(472, 720, 552, 786, 16, (238, 226, 204))
    ellipse(512, 656, 26, 20, (232, 118, 96))          # little heart badge
    ellipse(499, 648, 14, 13, (232, 118, 96))
    ellipse(525, 648, 14, 13, (232, 118, 96))
    # neck + head
    rrect(482, 540, 542, 596, 16, teal_d)
    ellipse(352, 478, 34, 48, (232, 118, 96))            # ear knobs
    ellipse(672, 478, 34, 48, (232, 118, 96))
    ellipse(352, 478, 17, 28, (246, 170, 140))
    ellipse(672, 478, 17, 28, (246, 170, 140))
    rrect(352, 356, 672, 584, 110, (214, 196, 178))
    rrect(364, 366, 660, 574, 102, cream)
    ellipse(446, 414, 96, 44, (255, 250, 238), 0.8, -0.35)
    # antenna with a wheat sprig
    capsule(512, 362, 512, 300, 8, teal_d)
    ellipse(512, 288, 20, 20, (255, 190, 74))
    ellipse(506, 281, 8, 8, (255, 228, 150))
    # face visor
    rrect(404, 410, 620, 548, 66, ink)
    rrect(416, 420, 608, 538, 58, (58, 64, 86))
    ellipse(478, 448, 72, 26, (104, 116, 148), 0.55, -0.3)
    # eyes: left wide and hopeful, right squinting with pride
    ellipse(468, 478, 27, 34, (255, 196, 84))
    ellipse(468, 486, 15, 20, (255, 226, 150))
    ellipse(458, 464, 9, 11, (255, 255, 255))
    arc(556, 486, 30, 20, math.pi * 1.08, math.pi * 1.92, 9, (255, 196, 84))
    # proud brows + determined little mouth
    arc(468, 442, 34, 18, math.pi * 1.15, math.pi * 1.85, 7, (255, 220, 160))
    capsule(526, 440, 586, 452, 7, (255, 220, 160))
    arc(512, 506, 26, 18, math.pi * 0.12, math.pi * 0.72, 7, (255, 214, 170))
    ellipse(430, 522, 24, 13, (248, 150, 140), 0.85)     # cheeks
    ellipse(596, 522, 24, 13, (248, 150, 140), 0.85)
    # flour cap + dusting on face and apron (lost fight with the bag)
    flour_puff(452, 372, 0.95)
    flour_puff(574, 360, 0.8)
    for cx, cy, r in ((420, 430, 20), (612, 446, 16), (452, 742, 30),
                      (572, 780, 24), (500, 806, 28), (428, 668, 18)):
        ellipse(cx, cy, r, r * 0.7, (255, 255, 252), 0.92)
    # hands gripping the board ends
    ellipse(248, 350, 38, 34, cream)
    ellipse(790, 386, 38, 34, cream)
    for fx in (-20, 0, 20):
        capsule(248 + fx, 330, 248 + fx, 364, 9, (238, 220, 196))
        capsule(790 + fx, 366, 790 + fx, 400, 9, (238, 220, 196))


def loaf_and_board():
    # tilted board held high, low on the right: the loaf is sliding that way,
    # and the robot's whole proud face stays visible underneath
    poly([(196, 320), (838, 374), (826, 416), (188, 362)], (150, 96, 56))
    poly([(196, 320), (838, 374), (834, 392), (192, 338)], (186, 128, 76))
    capsule(300, 342, 720, 380, 4, (128, 80, 46), 0.7)
    # lopsided loaf: proud dome on the left, sagging landslide on the right
    crust, crust_d, crumb = (216, 138, 66), (176, 98, 44), (248, 206, 140)
    ellipse(492, 262, 252, 104, crust_d, 1.0, 0.10)
    ellipse(430, 232, 202, 100, crust, 1.0, 0.06)
    ellipse(682, 298, 122, 88, crust, 1.0, 0.55)         # the sag
    ellipse(736, 354, 58, 54, crust_d, 1.0, 0.4)         # droop over the edge
    ellipse(746, 400, 28, 42, crumb, 1.0, 0.2)           # dough drip
    ellipse(398, 190, 130, 54, (238, 172, 96), 0.95, -0.12)
    ellipse(612, 258, 88, 46, (232, 160, 86), 0.9, 0.35)
    arc(470, 300, 210, 62, 0.25, 2.7, 10, crust_d, 0.55)  # bottom crust shade
    # score slashes opening like a grin
    for cx, cy, rot in ((340, 212, -0.5), (452, 188, -0.35), (562, 202, -0.15)):
        ellipse(cx, cy, 52, 15, crumb, 1.0, rot)
        ellipse(cx, cy - 4, 44, 8, (255, 236, 196), 1.0, rot)
    # flour dusting + cracks on the crust
    for cx, cy, r in ((300, 262, 34), (512, 156, 38), (642, 232, 28), (420, 288, 26)):
        ellipse(cx, cy, r, r * 0.55, (255, 250, 240), 0.75, -0.2)
    arc(654, 320, 44, 26, 0.2, 2.4, 5, crust_d, 0.8)
    # thin steam S-curls
    for cx, cy in ((356, 104), (512, 82), (664, 112)):
        arc(cx, cy, 20, 34, math.pi * 0.7, math.pi * 2.1, 6, (255, 255, 255), 0.65)
        arc(cx + 6, cy - 42, 15, 24, math.pi * 1.1, math.pi * 2.6, 5, (255, 255, 255), 0.5)
    # falling crumb + motion ticks at the sliding edge
    ellipse(806, 468, 13, 11, crust)
    ellipse(838, 524, 9, 8, crumb)
    for dx, dy in ((862, 348), (884, 390), (862, 432)):
        capsule(dx, dy, dx + 34, dy + 10, 6, (255, 250, 240), 0.9)


def extras():
    # tipped flour sack, bottom left: the opponent in the fight
    poly([(96, 806), (238, 770), (282, 886), (140, 922)], (238, 224, 198))
    poly([(96, 806), (238, 770), (254, 812), (118, 848)], (220, 200, 168))
    ellipse(268, 884, 74, 30, (255, 253, 248))
    flour_puff(300, 872, 0.8, 0.95)
    ellipse(176, 842, 30, 24, (216, 138, 66))            # wheat stamp
    capsule(176, 866, 176, 818, 5, (176, 98, 44))
    # rolling pin + bowl, bottom right, kept quiet
    capsule(792, 884, 940, 852, 26, (206, 152, 100))
    capsule(762, 892, 796, 884, 11, (150, 96, 56))
    capsule(936, 854, 968, 846, 11, (150, 96, 56))
    poly([(806, 758), (946, 758), (916, 824), (836, 824)], (112, 152, 138))
    ellipse(876, 758, 70, 16, (140, 182, 166))
    ellipse(876, 752, 52, 12, (255, 250, 238))
    # airborne flour + sparkles, deterministic
    rng = random.Random(7)
    for _ in range(240):
        x = rng.uniform(60, 964)
        y = rng.uniform(70, 860)
        r = rng.uniform(1.5, 5.0)
        ellipse(x, y, r, r, (255, 255, 252), rng.uniform(0.35, 0.9))
    for cx, cy, s in ((206, 250, 20), (828, 252, 24), (724, 130, 16), (300, 120, 15)):
        capsule(cx - s, cy, cx + s, cy, 5, (255, 214, 110))
        capsule(cx, cy - s, cx, cy + s, 5, (255, 214, 110))
        ellipse(cx, cy, 7, 7, (255, 236, 170))


def write_png(path):
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        raw += px[y * W * 3:(y + 1) * W * 3]

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
           + chunk(b"IEND", b""))
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with open(path, "wb") as fh:
        fh.write(png)
    return len(png)


def main():
    background()
    extras_back = None  # shelves/pans already in background
    robot()
    loaf_and_board()
    extras()
    out = sys.argv[1] if len(sys.argv) > 1 else "/output/entry.png"
    try:
        size = write_png(out)
    except OSError:
        out = os.path.join(os.getcwd(), "output", "entry.png")
        size = write_png(out)
    print(f"wrote {out} {W}x{H} {size} bytes")


if __name__ == "__main__":
    main()
