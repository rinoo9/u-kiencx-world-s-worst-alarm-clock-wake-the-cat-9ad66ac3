"""World's Worst Alarm Clock: Wake the Cat.

Pure-stdlib rasterizer: a frantic red alarm clock trampolines on the
belly of an orange cat that is sleeping belly-up, blissfully unmoved.
No text anywhere in the picture.
"""

import math
import os
import struct
import zlib

W = 1024
H = 1024
SS = 2  # supersample factor for smooth edges
SW = W * SS
SH = H * SS

# framebuffer at supersampled resolution, RGB bytes per row
ROWS = [bytearray(SW * 3) for _ in range(SH)]


def _span(y, x0, x1, rgb):
    """Fill one horizontal span on supersampled row y."""
    if y < 0 or y >= SH:
        return
    x0 = max(0, int(round(x0 * SS)))
    x1 = min(SW - 1, int(round(x1 * SS)))
    if x1 < x0:
        return
    row = ROWS[y]
    seg = bytes(rgb) * (x1 - x0 + 1)
    row[x0 * 3:(x1 + 1) * 3] = seg


def rect(x0, y0, x1, y1, rgb):
    for yy in range(int(y0 * SS), int(y1 * SS) + 1):
        _span(yy, x0, x1, rgb)


def ellipse(cx, cy, rx, ry, rgb):
    y_lo = int((cy - ry) * SS)
    y_hi = int((cy + ry) * SS)
    for yy in range(y_lo, y_hi + 1):
        dy = (yy / SS - cy) / ry
        if abs(dy) >= 1.0:
            continue
        dx = rx * math.sqrt(1.0 - dy * dy)
        _span(yy, cx - dx, cx + dx, rgb)


def circle(cx, cy, r, rgb):
    ellipse(cx, cy, r, r, rgb)


def ring(cx, cy, r, thick, rgb, a0=0.0, a1=360.0):
    """Arc of a circle: angles in degrees, 0 = east, growing clockwise."""
    steps = max(24, int(abs(a1 - a0) * 2))
    for i in range(steps + 1):
        a = math.radians(a0 + (a1 - a0) * i / steps)
        circle(cx + r * math.cos(a), cy + r * math.sin(a), thick / 2.0, rgb)


def polygon(points, rgb):
    ys = [p[1] for p in points]
    y_lo = int(min(ys) * SS)
    y_hi = int(max(ys) * SS)
    n = len(points)
    for yy in range(y_lo, y_hi + 1):
        y = yy / SS
        nodes = []
        for i in range(n):
            x1, y1 = points[i]
            x2, y2 = points[(i + 1) % n]
            if (y1 <= y < y2) or (y2 <= y < y1):
                nodes.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        nodes.sort()
        for i in range(0, len(nodes) - 1, 2):
            _span(yy, nodes[i], nodes[i + 1], rgb)


def capsule(x1, y1, x2, y2, thick, rgb):
    dist = math.hypot(x2 - x1, y2 - y1)
    steps = max(2, int(dist * SS / 2))
    for i in range(steps + 1):
        t = i / steps
        circle(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t, thick / 2.0, rgb)


def teardrop(cx, cy, r, rgb):
    """Sweat drop: round bottom, pointed top."""
    circle(cx, cy + r * 0.35, r * 0.8, rgb)
    polygon([(cx - r * 0.72, cy + r * 0.35),
             (cx + r * 0.72, cy + r * 0.35),
             (cx, cy - r * 1.5)], rgb)


# palette
NAVY_TOP = (24, 32, 74)
NAVY_BOT = (52, 74, 128)
STAR = (255, 240, 190)
MOON = (250, 226, 150)
RUG = (38, 96, 110)
RUG_EDGE = (28, 74, 88)
BLANKET = (64, 140, 150)
BLANKET_DK = (48, 112, 124)
PILLOW = (238, 232, 214)
CAT = (244, 141, 44)
CAT_DK = (214, 104, 26)
CREAM = (255, 228, 184)
PINK = (244, 130, 150)
INK = (46, 30, 34)
RED = (216, 44, 52)
RED_DK = (168, 28, 38)
FACE = (255, 246, 224)
GOLD = (250, 188, 62)
GOLD_DK = (216, 146, 32)
SOUND = (255, 214, 84)
SWEAT = (120, 200, 245)
WHITE = (255, 255, 255)


def background():
    for yy in range(SH):
        t = yy / SH
        rgb = tuple(int(NAVY_TOP[i] + (NAVY_BOT[i] - NAVY_TOP[i]) * t)
                    for i in range(3))
        _span(yy, 0, W, rgb)
    # stars: fixed scatter, denser up top
    stars = [(70, 90, 5), (210, 60, 4), (330, 120, 5), (470, 70, 4),
             (610, 110, 5), (740, 60, 4), (880, 100, 5), (960, 180, 4),
             (120, 220, 4), (900, 300, 4), (60, 360, 4), (970, 430, 4),
             (540, 160, 3), (400, 210, 3), (800, 210, 3)]
    for sx, sy, sr in stars:
        circle(sx, sy, sr, STAR)
        capsule(sx - sr * 2.2, sy, sx + sr * 2.2, sy, 3, STAR)
        capsule(sx, sy - sr * 2.2, sx, sy + sr * 2.2, 3, STAR)
    # full moon with craters, top right
    circle(884, 128, 60, MOON)
    circle(862, 108, 13, (238, 204, 118))
    circle(902, 148, 10, (238, 204, 118))
    circle(896, 100, 8, (238, 204, 118))
    # floor rug
    ellipse(512, 946, 560, 120, RUG_EDGE)
    ellipse(512, 934, 540, 108, RUG)


def bed():
    # pillow under the cat's head
    ellipse(268, 716, 196, 92, PILLOW)
    ellipse(268, 700, 180, 78, WHITE)
    # mattress / blanket mound the cat sprawls on
    ellipse(540, 880, 470, 150, BLANKET_DK)
    ellipse(540, 862, 462, 142, BLANKET)


def cat():
    # tail curling out to the right, striped tip
    capsule(838, 780, 946, 700, 54, CAT)
    capsule(946, 700, 952, 596, 50, CAT)
    circle(952, 588, 30, CAT)
    capsule(940, 640, 968, 636, 16, CAT_DK)
    capsule(934, 700, 962, 688, 16, CAT_DK)
    # big belly-up body
    ellipse(596, 724, 336, 196, CAT)
    # back haunch shading
    ellipse(806, 762, 150, 128, CAT_DK)
    ellipse(790, 748, 138, 116, CAT)
    # cream belly, the trampoline
    ellipse(590, 716, 238, 150, CREAM)
    # belly button swirl the clock is bouncing beside
    ring(668, 742, 17, 7, CAT_DK, 20, 330)
    # hind legs kicked up in the air, paws curled
    capsule(806, 640, 884, 520, 74, CAT)
    ellipse(892, 500, 52, 44, CREAM)
    capsule(726, 612, 768, 486, 70, CAT)
    ellipse(772, 466, 50, 42, CREAM)
    # toe beans on the raised hind paws
    for px, py in ((892, 500), (772, 466)):
        ellipse(px, py + 8, 20, 15, PINK)
        for dx in (-30, 0, 30):
            circle(px + dx, py - 22, 10, PINK)
    # one front paw draped over the belly edge, utterly relaxed
    capsule(452, 668, 420, 760, 56, CAT)
    ellipse(416, 778, 44, 38, CREAM)
    for px, py in ((416, 778),):
        ellipse(px, py + 6, 16, 12, PINK)
        for dx in (-24, 0, 24):
            circle(px + dx, py - 18, 8, PINK)
    # head resting sideways on the pillow
    circle(322, 640, 138, CAT)
    # ears
    polygon([(226, 560), (196, 428), (316, 500)], CAT)
    polygon([(238, 540), (222, 462), (292, 502)], PINK)
    polygon([(404, 528), (462, 416), (470, 556)], CAT)
    polygon([(416, 522), (450, 456), (454, 540)], PINK)
    # forehead stripes
    for sx in (282, 322, 362):
        capsule(sx, 516, sx, 552, 13, CAT_DK)
    # cheek stripes
    capsule(206, 640, 248, 648, 12, CAT_DK)
    capsule(212, 684, 252, 682, 12, CAT_DK)
    # cream muzzle
    ellipse(322, 706, 86, 58, CREAM)
    # closed, blissful eyes: two downward arcs
    ring(262, 622, 30, 11, INK, 15, 165)
    ring(382, 622, 30, 11, INK, 15, 165)
    # nose and tiny contented mouth, tongue tip out
    polygon([(306, 682), (338, 682), (322, 700)], PINK)
    ring(306, 700, 17, 8, INK, 10, 150)
    ring(338, 700, 17, 8, INK, 30, 170)
    ellipse(322, 736, 20, 26, PINK)
    # whiskers
    for wy, tilt in ((676, -16), (700, 0), (724, 16)):
        capsule(238, wy, 128, wy + tilt, 6, WHITE)
        capsule(406, wy, 516, wy + tilt, 6, WHITE)
    # sleep bubbles drifting from the nose
    for bx, by, br in ((352, 648, 12), (388, 606, 17), (432, 556, 23)):
        ring(bx, by, br, 6, SWEAT)


def clock():
    cx, cy = 612, 386
    # sound arcs blasting sideways from the bells
    for side in (-1, 1):
        for i, rr in enumerate((198, 254, 310)):
            if side < 0:
                ring(cx, cy, rr, 17 - i * 3, SOUND, 156, 204)
            else:
                ring(cx, cy, rr, 17 - i * 3, SOUND, -24, 24)
    # flailing stick arms, thrown up in despair
    capsule(cx - 138, cy + 30, cx - 238, cy - 96, 30, RED_DK)
    circle(cx - 246, cy - 108, 30, RED)
    capsule(cx + 138, cy + 30, cx + 244, cy - 78, 30, RED_DK)
    circle(cx + 252, cy - 90, 30, RED)
    # legs mid-jump, feet about to land on the belly again
    capsule(cx - 74, cy + 138, cx - 104, cy + 196, 32, RED_DK)
    ellipse(cx - 112, cy + 206, 44, 22, INK)
    capsule(cx + 74, cy + 138, cx + 112, cy + 192, 32, RED_DK)
    ellipse(cx + 122, cy + 202, 44, 22, INK)
    # bell struts and bells, shaking
    capsule(cx - 96, cy - 112, cx - 148, cy - 168, 20, GOLD_DK)
    capsule(cx + 96, cy - 112, cx + 148, cy - 168, 20, GOLD_DK)
    ellipse(cx - 166, cy - 176, 74, 52, GOLD)
    ellipse(cx + 166, cy - 176, 74, 52, GOLD)
    ellipse(cx - 186, cy - 194, 30, 16, (255, 226, 150))
    ellipse(cx + 146, cy - 194, 30, 16, (255, 226, 150))
    # hammer between the bells, blurred by speed
    capsule(cx, cy - 148, cx - 34, cy - 212, 16, INK)
    circle(cx - 40, cy - 220, 22, RED_DK)
    capsule(cx, cy - 148, cx + 34, cy - 212, 16, INK)
    circle(cx + 40, cy - 220, 22, RED_DK)
    # body and face
    circle(cx, cy, 164, RED)
    circle(cx, cy, 164, RED)
    ring(cx, cy, 158, 10, RED_DK)
    circle(cx, cy, 134, FACE)
    # tick marks only, never numerals
    for k in range(12):
        a = math.radians(k * 30)
        r1 = 108 if k % 3 else 100
        capsule(cx + r1 * math.sin(a), cy - r1 * math.cos(a),
                cx + 122 * math.sin(a), cy - 122 * math.cos(a),
                9 if k % 3 else 13, INK)
    # hands: minute hand straight up, hour hand straining at seven
    capsule(cx, cy, cx, cy - 96, 15, INK)
    capsule(cx, cy, cx - 52, cy + 58, 19, INK)
    # squeezed-shut shouting eyes
    capsule(cx - 74, cy - 52, cx - 34, cy - 34, 13, INK)
    capsule(cx - 74, cy - 16, cx - 34, cy - 34, 13, INK)
    capsule(cx + 74, cy - 52, cx + 34, cy - 34, 13, INK)
    capsule(cx + 74, cy - 16, cx + 34, cy - 34, 13, INK)
    # wide-open screaming mouth under the hands' hub
    ellipse(cx, cy + 66, 46, 38, (120, 22, 30))
    ellipse(cx, cy + 84, 30, 18, PINK)
    circle(cx, cy, 15, RED)
    # sweat flying off in every direction
    for sx, sy, sr in ((cx - 216, cy - 210, 20), (cx + 224, cy - 196, 18),
                       (cx - 258, cy - 40, 16), (cx + 262, cy - 16, 15),
                       (cx - 120, cy - 262, 15), (cx + 128, cy - 256, 16)):
        teardrop(sx, sy, sr, SWEAT)
    # squash ripples in the belly where the feet keep landing
    ring(cx - 112, cy + 196, 62, 9, (240, 206, 156), 25, 155)
    ring(cx + 122, cy + 192, 62, 9, (240, 206, 156), 25, 155)
    ring(cx + 5, cy + 210, 120, 8, (240, 206, 156), 35, 145)


def downsample():
    """Box-downsample the supersampled framebuffer to final size."""
    out = bytearray(W * H * 3)
    n = SS * SS
    for y in range(H):
        rows = ROWS[y * SS:(y + 1) * SS]
        base = y * W * 3
        for x in range(W):
            r = g = b = 0
            for row in rows:
                i = x * SS * 3
                for k in range(SS):
                    r += row[i + k * 3]
                    g += row[i + k * 3 + 1]
                    b += row[i + k * 3 + 2]
            j = base + x * 3
            out[j] = r // n
            out[j + 1] = g // n
            out[j + 2] = b // n
    return bytes(out)


def png_bytes(rgb):
    raw = bytearray()
    stride = W * 3
    for y in range(H):
        raw.append(0)
        raw += rgb[y * stride:(y + 1) * stride]

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data
                + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + chunk(b"IEND", b""))


def main():
    background()
    bed()
    cat()
    clock()
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    with open(path, "wb") as fh:
        fh.write(png_bytes(downsample()))
    os.chmod(path, 0o644)


if __name__ == "__main__":
    main()
