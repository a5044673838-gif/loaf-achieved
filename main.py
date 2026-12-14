#!/usr/bin/env python3
"""Loaf Achieved: a flour-dusted kitchen robot proudly hoists its first
lopsided sourdough. Pure standard library; hand-rasterised with 2x
supersampling and a hand-written PNG encoder. Deterministic output."""
import binascii
import math
import os
import struct
import zlib

W = H = 1024
SS = 2
SW, SH = W * SS, H * SS


class Canvas:
    def __init__(self):
        self.px = bytearray(SW * SH * 3)

    def span(self, y, x0, x1, color, alpha=255):
        if y < 0 or y >= SH:
            return
        x0 = max(0, int(x0))
        x1 = min(SW - 1, int(x1))
        if x1 < x0:
            return
        base = (y * SW + x0) * 3
        n = x1 - x0 + 1
        if alpha >= 255:
            self.px[base:base + n * 3] = bytes(color) * n
        else:
            a = alpha / 255.0
            ia = 1.0 - a
            r, g, b = color
            px = self.px
            for i in range(base, base + n * 3, 3):
                px[i] = int(px[i] * ia + r * a)
                px[i + 1] = int(px[i + 1] * ia + g * a)
                px[i + 2] = int(px[i + 2] * ia + b * a)

    def rect(self, x0, y0, x1, y1, color, alpha=255):
        for y in range(int(y0 * SS), int(y1 * SS)):
            self.span(y, x0 * SS, x1 * SS, color, alpha)

    def ellipse(self, cx, cy, rx, ry, color, alpha=255):
        cx, cy, rx, ry = cx * SS, cy * SS, rx * SS, ry * SS
        for y in range(int(cy - ry), int(cy + ry) + 1):
            t = (y - cy) / ry
            if abs(t) > 1:
                continue
            dx = rx * math.sqrt(1 - t * t)
            self.span(y, cx - dx, cx + dx, color, alpha)

    def rot_ellipse(self, cx, cy, rx, ry, deg, color, alpha=255):
        """Ellipse rotated by deg degrees (positive = clockwise, y down)."""
        cx, cy, rx, ry = cx * SS, cy * SS, rx * SS, ry * SS
        th = math.radians(deg)
        c, s = math.cos(th), math.sin(th)
        ext = math.sqrt((rx * c) ** 2 + (ry * s) ** 2)
        exty = math.sqrt((rx * s) ** 2 + (ry * c) ** 2)
        # Point (x,y) in ellipse frame: u = dx*c + dy*s, v = -dx*s + dy*c
        # (u/rx)^2 + (v/ry)^2 = 1  -> quadratic in dx for each dy.
        A = (c / rx) ** 2 + (s / ry) ** 2
        for y in range(int(cy - exty), int(cy + exty) + 1):
            dy = y - cy
            B = 2 * dy * c * s * (1 / rx ** 2 - 1 / ry ** 2)
            C = (dy * s / rx) ** 2 + (dy * c / ry) ** 2 - 1
            disc = B * B - 4 * A * C
            if disc < 0:
                continue
            root = math.sqrt(disc)
            self.span(y, cx + (-B - root) / (2 * A),
                      cx + (-B + root) / (2 * A), color, alpha)

    def polygon(self, pts, color, alpha=255):
        pts = [(x * SS, y * SS) for x, y in pts]
        ys = [p[1] for p in pts]
        for y in range(int(min(ys)), int(max(ys)) + 1):
            xs = []
            for i in range(len(pts)):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % len(pts)]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                self.span(y, xs[i], xs[i + 1], color, alpha)

    def capsule(self, x0, y0, x1, y1, r, color, alpha=255):
        dx, dy = x1 - x0, y1 - y0
        length = math.hypot(dx, dy) or 1
        nx, ny = -dy / length * r, dx / length * r
        self.polygon([(x0 + nx, y0 + ny), (x1 + nx, y1 + ny),
                      (x1 - nx, y1 - ny), (x0 - nx, y0 - ny)], color, alpha)
        self.ellipse(x0, y0, r, r, color, alpha)
        self.ellipse(x1, y1, r, r, color, alpha)

    def arc(self, cx, cy, rx, ry, a0, a1, r, color, alpha=255):
        steps = max(8, int(abs(a1 - a0) * 2))
        prev = None
        for i in range(steps + 1):
            a = math.radians(a0 + (a1 - a0) * i / steps)
            p = (cx + rx * math.cos(a), cy + ry * math.sin(a))
            if prev:
                self.capsule(prev[0], prev[1], p[0], p[1], r, color, alpha)
            prev = p

    def rrect(self, x0, y0, x1, y1, r, color, alpha=255):
        self.rect(x0 + r, y0, x1 - r, y1, color, alpha)
        self.rect(x0, y0 + r, x1, y1 - r, color, alpha)
        for cx, cy in ((x0 + r, y0 + r), (x1 - r, y0 + r),
                       (x0 + r, y1 - r), (x1 - r, y1 - r)):
            self.ellipse(cx, cy, r, r, color, alpha)


def lerp(c0, c1, t):
    return tuple(int(a + (b - a) * t) for a, b in zip(c0, c1))


def draw(cv):
    # ---- warm kitchen wall: vertical gradient --------------------------
    top, mid, low = (255, 226, 178), (250, 199, 143), (238, 166, 110)
    for y in range(H):
        t = y / H
        col = lerp(top, mid, t * 1.6) if t < 0.625 else lerp(mid, low, (t - 0.625) / 0.375)
        cv.rect(0, y, W, y + 1, col)

    # ---- window, upper left, with sun glow -----------------------------
    cv.rrect(52, 58, 300, 356, 26, (146, 92, 58))
    cv.rrect(70, 76, 282, 338, 18, (255, 240, 196))
    cv.ellipse(140, 150, 58, 58, (255, 214, 110))          # sun
    cv.ellipse(140, 150, 40, 40, (255, 232, 150))
    cv.ellipse(196, 314, 82, 24, (214, 230, 178))          # distant hill
    cv.ellipse(122, 326, 50, 14, (190, 216, 154))
    cv.rect(168, 76, 184, 338, (146, 92, 58))              # mullions
    cv.rect(70, 198, 282, 214, (146, 92, 58))
    # light beam slanting into the room
    cv.polygon([(282, 120), (282, 330), (760, 1024), (300, 1024)],
               (255, 238, 190), alpha=24)

    # ---- shelf with jars, upper right (kept minimal) ------------------
    cv.rect(742, 300, 992, 322, (150, 94, 58))
    cv.rect(742, 322, 992, 332, (122, 74, 44))
    for jx, jw, jh, jc in ((766, 54, 86, (206, 96, 74)),
                           (838, 62, 112, (240, 198, 120)),
                           (918, 52, 76, (122, 168, 150))):
        cv.rrect(jx, 300 - jh, jx + jw, 300, 12, jc)
        cv.rrect(jx + 4, 300 - jh - 16, jx + jw - 4, 300 - jh + 4, 7,
                 (110, 70, 46))
        cv.rect(jx + 8, 300 - jh + 18, jx + 16, 292, (255, 255, 255), alpha=70)
    # hanging ladle + whisk silhouettes
    cv.capsule(880, 360, 880, 440, 6, (120, 84, 60))
    cv.ellipse(880, 462, 26, 30, (168, 120, 84))
    cv.ellipse(880, 458, 18, 22, (196, 148, 104))

    # ---- counter -------------------------------------------------------
    cv.rect(0, 852, W, H, (172, 106, 66))
    cv.rect(0, 852, W, 876, (198, 130, 84))
    for gx in range(60, W, 170):
        cv.rect(gx, 900, gx + 110, 906, (150, 90, 54), alpha=120)
    cv.ellipse(512, 946, 330, 52, (90, 48, 28), alpha=52)   # soft shadow

    # ---- burst flour bag, lower left, slumped and spilling ------------
    cv.polygon([(92, 984), (124, 828), (254, 796), (304, 984)],
               (236, 214, 176))
    cv.polygon([(124, 828), (254, 796), (266, 852), (140, 884)],
               (214, 188, 146))
    cv.ellipse(192, 814, 58, 20, (255, 252, 244))           # flour heaped in mouth
    cv.ellipse(178, 802, 30, 13, (255, 255, 250))
    cv.polygon([(244, 836), (262, 844), (292, 956), (268, 960)],
               (255, 252, 244), alpha=220)                  # spill down the front
    cv.ellipse(192, 902, 46, 52, (196, 84, 64))             # label disc
    cv.ellipse(192, 902, 34, 40, (240, 222, 190))
    cv.capsule(192, 876, 192, 928, 4, (206, 150, 74))       # wheat stalk
    for wy in (884, 898, 912):
        cv.rot_ellipse(178, wy, 13, 6, -38, (222, 170, 92))
        cv.rot_ellipse(206, wy, 13, 6, 38, (222, 170, 92))
    # spill of flour pouring from the bag mouth toward the robot
    cv.ellipse(330, 962, 130, 30, (255, 252, 244))
    cv.ellipse(268, 940, 84, 26, (255, 252, 244))
    cv.ellipse(404, 972, 90, 22, (255, 252, 244), alpha=210)
    for fx, fy, fr in ((310, 900, 9), (352, 924, 7), (292, 872, 6),
                       (386, 902, 5), (250, 916, 6)):
        cv.ellipse(fx, fy, fr, fr, (255, 252, 244), alpha=200)

    # ---- robot body ----------------------------------------------------
    body = (120, 178, 186)        # soft teal enamel
    body_dark = (84, 140, 150)
    cream = (248, 240, 224)
    # little feet / base
    cv.ellipse(448, 938, 56, 24, (70, 96, 104))
    cv.ellipse(588, 938, 56, 24, (70, 96, 104))
    # torso: plump rounded shape
    cv.ellipse(518, 742, 196, 208, body)
    cv.ellipse(518, 742, 196, 208, body_dark, alpha=0)
    cv.ellipse(448, 660, 120, 140, (158, 208, 214), alpha=120)  # sheen
    # belly panel seam
    cv.arc(518, 742, 168, 180, 20, 160, 4, body_dark, alpha=140)

    # apron: trapezoid with rounded bottom, straps, pocket
    cv.polygon([(428, 640), (608, 640), (656, 908), (380, 908)],
               (250, 246, 236))
    cv.ellipse(518, 908, 138, 26, (250, 246, 236))
    cv.capsule(452, 646, 470, 560, 13, (250, 246, 236))     # straps
    cv.capsule(584, 646, 566, 560, 13, (250, 246, 236))
    cv.rrect(466, 786, 570, 872, 16, (238, 230, 214))       # pocket
    cv.rect(466, 786, 570, 800, (222, 210, 190))
    cv.capsule(428, 640, 608, 640, 8, (232, 222, 202))      # apron top edge
    # flour dust all over the apron
    for fx, fy, frx, fry, fa in ((468, 702, 46, 26, 190), (584, 738, 38, 22, 180),
                                 (448, 828, 34, 40, 165), (616, 850, 32, 20, 175),
                                 (536, 666, 30, 16, 185), (500, 892, 52, 18, 180)):
        cv.ellipse(fx, fy, frx, fry, (255, 255, 250), alpha=fa)
    for fx, fy, fr in ((512, 716, 10), (556, 780, 8), (462, 768, 7),
                       (596, 700, 7), (486, 856, 6)):
        cv.ellipse(fx, fy, fr, fr, (255, 255, 252), alpha=200)
    # a proud handprint-ish smear on the pocket
    cv.ellipse(518, 834, 22, 25, (255, 255, 252), alpha=215)
    for hx in (496, 510, 526, 540):
        cv.capsule(hx, 818, hx - 2, 796, 6, (255, 255, 252), alpha=215)

    # ---- arms raised high, hoisting the board -------------------------
    for sx, hx, hy, ex in ((356, 292, 322, 314), (680, 748, 376, 722)):
        cv.capsule(sx, 668, ex, 542, 34, body_dark)         # upper arm
        cv.ellipse(ex, 542, 32, 32, (96, 152, 160))         # elbow joint
        cv.ellipse(ex, 542, 15, 15, body_dark)
        cv.capsule(ex, 542, hx, hy, 28, body)               # forearm
        cv.ellipse(sx, 668, 48, 48, body)                   # shoulder ball
        cv.ellipse(sx - 14, 650, 18, 14, (190, 224, 228), alpha=160)

    # ---- head ----------------------------------------------------------
    cv.ellipse(518, 486, 178, 162, cream)
    cv.ellipse(518, 486, 178, 162, (0, 0, 0), alpha=0)
    cv.ellipse(452, 404, 96, 66, (255, 252, 244), alpha=150)   # sheen
    # ear caps / antenna with a flour-dusted bobble
    cv.ellipse(346, 512, 20, 34, body)
    cv.ellipse(690, 512, 20, 34, body)
    # a floury handprint smear on top of the head instead of an antenna
    cv.ellipse(452, 352, 30, 15, (255, 255, 250), alpha=200)
    # dark face screen
    cv.rrect(392, 396, 644, 580, 84, (44, 52, 66))
    cv.rrect(404, 408, 632, 568, 76, (56, 66, 82))
    # flour splodges on the screen edges and head
    for fx, fy, frx, fry, fa in ((424, 414, 32, 18, 200), (618, 562, 36, 19, 195),
                                 (520, 350, 64, 20, 210), (390, 522, 20, 32, 185),
                                 (652, 448, 24, 30, 180), (556, 604, 42, 15, 190)):
        cv.ellipse(fx, fy, frx, fry, (255, 255, 250), alpha=fa)
    for fx, fy, fr in ((470, 388, 8), (600, 410, 7), (410, 470, 6),
                       (634, 512, 6), (492, 616, 7)):
        cv.ellipse(fx, fy, fr, fr, (255, 255, 252), alpha=210)
    # glowing eyes: left wide and shining, right squinting with pride
    glow = (255, 196, 84)
    cv.ellipse(468, 482, 40, 46, glow, alpha=70)            # halo
    cv.ellipse(468, 482, 27, 34, glow)
    cv.ellipse(468, 486, 15, 20, (255, 226, 150))
    cv.ellipse(459, 470, 7, 9, (255, 252, 240))             # sparkle
    cv.arc(574, 470, 34, 26, 200, 340, 11, glow)            # squinting arc eye
    cv.arc(574, 470, 34, 26, 215, 325, 5, (255, 226, 150))
    # proud little smile + rosy cheeks
    cv.arc(518, 516, 34, 26, 25, 155, 8, (255, 214, 140))
    cv.ellipse(428, 530, 24, 14, (244, 140, 120), alpha=150)
    cv.ellipse(612, 530, 24, 14, (244, 140, 120), alpha=150)
    # faint chin shadow tucked under the head
    cv.ellipse(518, 632, 52, 10, (120, 90, 60), alpha=45)

    # ---- the board, tilted, and the gloriously lopsided loaf ----------
    # board: rotated plank leaning down to the right, clear of the head
    cv.polygon([(226, 284), (812, 352), (806, 386), (222, 318)],
               (178, 122, 76))
    cv.polygon([(226, 284), (812, 352), (810, 364), (224, 296)],
               (208, 152, 98))
    for gx0, gy0, gx1, gy1 in ((290, 300, 460, 320), (570, 332, 740, 352)):
        cv.capsule(gx0, gy0, gx1, gy1, 3, (150, 100, 60), alpha=150)

    # loaf: huge, sagging, leaning hard to the right like it may slide off.
    # Built from overlapping tilted masses so it reads as one slumped loaf,
    # high and narrow on the left, heavy and drooping on the right.
    crust = (196, 116, 52)
    crust_dark = (154, 82, 34)
    crumb = (246, 202, 136)
    cv.rot_ellipse(552, 214, 246, 118, 17, crust_dark)      # shadowed underside
    cv.rot_ellipse(544, 198, 248, 120, 17, crust)           # main body
    cv.rot_ellipse(392, 158, 128, 88, 10, crust)            # raised left shoulder
    cv.rot_ellipse(510, 162, 196, 92, 17, (216, 140, 70))   # lit top
    cv.rot_ellipse(448, 132, 124, 56, 14, (234, 172, 100))  # highlight crown
    # the heavy right end sagging over the board edge
    cv.rot_ellipse(736, 276, 92, 70, 42, crust)
    cv.rot_ellipse(722, 258, 68, 50, 42, (212, 136, 68))
    cv.rot_ellipse(776, 330, 42, 34, 50, crust)             # droop tip
    # a single soft shadow where the heavy end folds over the board edge
    cv.rot_ellipse(712, 300, 62, 26, 42, crust_dark, alpha=80)
    # scoring slashes: thin diagonal cuts across the crown
    for sx, sy in ((396, 128), (498, 122), (598, 142)):
        cv.capsule(sx - 42, sy + 14, sx + 42, sy - 16, 10, crumb)
        cv.capsule(sx - 36, sy + 10, sx + 36, sy - 13, 4, (254, 228, 178))
    # a light flour dusting on the crust (subtle, not spots)
    for fx, fy, frx, fry, fa in ((462, 108, 58, 15, 120), (618, 152, 46, 13, 105),
                                 (352, 168, 36, 12, 95), (700, 222, 38, 13, 90)):
        cv.ellipse(fx, fy, frx, fry, (255, 250, 238), alpha=fa)
    # hands gripping the board at both ends, fingers over the top edge
    for hx, hy in ((284, 322), (754, 378)):
        cv.ellipse(hx, hy, 36, 30, body)
        for fx in (-22, 0, 22):
            cv.capsule(hx + fx, hy - 8, hx + fx + 4, hy - 38, 9, body)
        cv.ellipse(hx - 10, hy - 16, 18, 11, (255, 255, 250), alpha=200)
    # a few flour puffs still hanging in the air
    for fx, fy, fr, fa in ((252, 210, 20, 150), (806, 190, 16, 140),
                           (700, 96, 13, 130), (330, 110, 12, 120),
                           (880, 300, 11, 110), (196, 430, 12, 110)):
        cv.ellipse(fx, fy, fr, fr * 0.8, (255, 252, 244), alpha=fa)

    # warm vignette corners
    for cx, cy in ((0, H), (W, H)):
        cv.ellipse(cx, cy, 300, 220, (120, 60, 30), alpha=22)


def downsample(cv):
    out = bytearray(W * H * 3)
    px = cv.px
    row = SW * 3
    for y in range(H):
        r0 = (2 * y) * row
        r1 = r0 + row
        o = y * W * 3
        for x in range(W):
            i = x * 6
            j = o + x * 3
            out[j] = (px[r0 + i] + px[r0 + i + 3] + px[r1 + i] + px[r1 + i + 3] + 2) >> 2
            out[j + 1] = (px[r0 + i + 1] + px[r0 + i + 4] + px[r1 + i + 1] + px[r1 + i + 4] + 2) >> 2
            out[j + 2] = (px[r0 + i + 2] + px[r0 + i + 5] + px[r1 + i + 2] + px[r1 + i + 5] + 2) >> 2
    return out


def write_png(path, rgb):
    raw = bytearray()
    stride = W * 3
    for y in range(H):
        raw.append(0)
        raw += rgb[y * stride:(y + 1) * stride]

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data +
                struct.pack(">I", binascii.crc32(tag + data) & 0xFFFFFFFF))

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)


def main():
    cv = Canvas()
    draw(cv)
    rgb = downsample(cv)
    os.makedirs("/output", exist_ok=True)
    write_png("/output/entry.png", rgb)


if __name__ == "__main__":
    main()
