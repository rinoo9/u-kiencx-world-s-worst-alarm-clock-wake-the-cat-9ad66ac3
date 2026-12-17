"""The Belly Trampoline: a red alarm clock bouncing on a sleeping cat."""
import math, os, struct, zlib

W = H = 1024
px = bytearray(W * H * 3)

CREAM = (255, 243, 214)
PEACH = (255, 214, 165)
SKY = (174, 226, 232)
TEAL = (64, 145, 152)
DARKTEAL = (38, 102, 112)
ORANGE = (244, 141, 52)
DEEPORANGE = (214, 102, 32)
BELLY = (255, 231, 196)
PINK = (244, 143, 160)
RED = (216, 44, 52)
DARKRED = (158, 26, 38)
GOLD = (250, 193, 66)
INK = (58, 42, 48)
WHITE = (255, 252, 244)


def blend(i, col, a):
    if a >= 1.0:
        px[i], px[i + 1], px[i + 2] = col
    else:
        px[i] = int(px[i] * (1 - a) + col[0] * a)
        px[i + 1] = int(px[i + 1] * (1 - a) + col[1] * a)
        px[i + 2] = int(px[i + 2] * (1 - a) + col[2] * a)


def span(y, x0, x1, col, a=1.0):
    if y < 0 or y >= H:
        return
    x0 = max(0, int(round(x0)))
    x1 = min(W - 1, int(round(x1)))
    base = y * W * 3
    for x in range(x0, x1 + 1):
        blend(base + x * 3, col, a)


def ellipse(cx, cy, rx, ry, col, a=1.0):
    for y in range(int(cy - ry), int(cy + ry) + 1):
        t = (y - cy) / ry
        if abs(t) > 1:
            continue
        dx = rx * math.sqrt(1 - t * t)
        span(y, cx - dx, cx + dx, col, a)


def disc(cx, cy, r, col, a=1.0):
    ellipse(cx, cy, r, r, col, a)


def poly(points, col, a=1.0):
    ys = [p[1] for p in points]
    for y in range(int(min(ys)), int(max(ys)) + 1):
        hits = []
        n = len(points)
        for k in range(n):
            x1, y1 = points[k]
            x2, y2 = points[(k + 1) % n]
            if (y1 <= y < y2) or (y2 <= y < y1):
                hits.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        hits.sort()
        for k in range(0, len(hits) - 1, 2):
            span(y, hits[k], hits[k + 1], col, a)


def thick_line(x1, y1, x2, y2, width, col, a=1.0):
    steps = max(2, int(math.hypot(x2 - x1, y2 - y1) / 3))
    for s in range(steps + 1):
        t = s / steps
        disc(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t, width / 2, col, a)


def arc(cx, cy, rx, ry, start, end, width, col, a=1.0):
    steps = max(8, int(abs(end - start) * max(rx, ry) / 3))
    prev = None
    for s in range(steps + 1):
        t = start + (end - start) * s / steps
        pt = (cx + rx * math.cos(t), cy + ry * math.sin(t))
        if prev:
            thick_line(prev[0], prev[1], pt[0], pt[1], width, col, a)
        prev = pt


def star(cx, cy, r, col):
    pts = []
    for k in range(8):
        ang = k * math.pi / 4 - math.pi / 2
        rad = r if k % 2 == 0 else r * 0.42
        pts.append((cx + rad * math.cos(ang), cy + rad * math.sin(ang)))
    poly(pts, col)


def backdrop():
    for y in range(H):
        t = y / H
        col = tuple(int(SKY[i] * (1 - t) + CREAM[i] * t) for i in range(3))
        span(y, 0, W - 1, col)
    disc(512, 430, 360, PEACH, 0.55)
    disc(512, 430, 300, CREAM, 0.45)
    ellipse(512, 880, 470, 120, TEAL)
    ellipse(512, 868, 430, 102, (92, 168, 172))
    ellipse(512, 862, 350, 78, DARKTEAL, 0.35)
    for x, y, r in [(120, 150, 26), (190, 110, 17), (880, 140, 22), (820, 95, 14)]:
        disc(x, y, r, WHITE, 0.75)
        disc(x + r, y + 6, r * 0.7, WHITE, 0.75)


def paw(x, y, tilt):
    disc(x, y, 42, ORANGE)
    ellipse(x, y + 6, 27, 22, PINK)
    for dx, dy in [(-30, -26), (0, -36), (30, -26)]:
        disc(x + dx, y + dy, 11, PINK)


def cat():
    # tail curling up on the right
    arc(858, 640, 105, 150, -0.4, 2.5, 52, ORANGE)
    arc(858, 640, 105, 150, 0.5, 1.0, 54, DEEPORANGE)
    arc(858, 640, 105, 150, 1.7, 2.1, 54, DEEPORANGE)
    # body sprawled on its back
    ellipse(545, 705, 345, 195, DEEPORANGE)
    ellipse(545, 690, 345, 195, ORANGE)
    # side stripes
    for sx, sy in [(285, 640), (270, 705), (800, 630), (818, 700)]:
        arc(sx, sy, 46, 30, 0.4, 2.6, 15, DEEPORANGE)
    # hind legs kicked up
    thick_line(760, 640, 838, 500, 74, ORANGE)
    thick_line(690, 660, 720, 505, 70, ORANGE)
    paw(850, 478, 0.4)
    paw(722, 482, -0.2)
    # the famous belly, dented where the clock lands
    ellipse(560, 682, 238, 152, BELLY)
    ellipse(560, 560, 150, 46, (240, 205, 160))
    arc(560, 640, 205, 105, math.pi * 1.08, math.pi * 1.92, 10, (232, 188, 138))
    # one front paw flailing beside the clock leg
    thick_line(430, 668, 448, 520, 62, ORANGE)
    paw(452, 496, 0.2)
    # head tipped back, blissfully asleep
    poly([(168, 520), (196, 408), (278, 486)], DEEPORANGE)
    poly([(330, 478), (402, 396), (408, 518)], DEEPORANGE)
    poly([(192, 500), (208, 442), (256, 488)], PINK)
    poly([(348, 484), (392, 434), (392, 506)], PINK)
    disc(288, 600, 138, ORANGE)
    ellipse(288, 648, 88, 62, BELLY)
    for sx in (238, 288, 338):
        thick_line(sx, 472, sx, 512, 14, DEEPORANGE)
    # closed happy eyes
    arc(222, 592, 34, 24, math.pi * 0.08, math.pi * 0.92, 11, INK)
    arc(354, 592, 34, 24, math.pi * 0.08, math.pi * 0.92, 11, INK)
    # nose and open snoring mouth
    poly([(272, 626), (304, 626), (288, 644)], PINK)
    ellipse(288, 676, 26, 20, (140, 62, 74))
    ellipse(288, 686, 17, 10, PINK)
    arc(288, 646, 44, 30, math.pi * 0.15, math.pi * 0.85, 8, INK)
    # whiskers
    for dy, tilt in [(-14, -26), (4, 0), (22, 26)]:
        thick_line(196, 640 + dy, 96, 640 + dy + tilt, 6, WHITE, 0.9)
        thick_line(380, 640 + dy, 480, 640 + dy + tilt, 6, WHITE, 0.9)
    # sleep bubbles drifting from the nose
    for x, y, r in [(150, 470, 20), (108, 408, 30), (150, 330, 42)]:
        disc(x, y, r, WHITE, 0.55)
        arc(x, y, r, r, 0, math.pi * 2, 5, WHITE, 0.8)


def clock():
    cx, cy = 565, 372
    # bounce motion arcs
    arc(cx, cy + 40, 235, 215, math.pi * 1.12, math.pi * 1.52, 13, RED, 0.55)
    arc(cx, cy + 40, 235, 215, math.pi * 1.48, math.pi * 1.88, 13, RED, 0.55)
    arc(cx, cy + 40, 285, 262, math.pi * 1.2, math.pi * 1.45, 10, GOLD, 0.7)
    arc(cx, cy + 40, 285, 262, math.pi * 1.55, math.pi * 1.8, 10, GOLD, 0.7)
    # little legs planted in the belly dent
    thick_line(cx - 82, cy + 118, cx - 112, cy + 196, 26, DARKRED)
    thick_line(cx + 82, cy + 118, cx + 112, cy + 196, 26, DARKRED)
    ellipse(cx - 118, cy + 200, 34, 15, DARKRED)
    ellipse(cx + 118, cy + 200, 34, 15, DARKRED)
    # bells and hammer, mid-ring
    thick_line(cx - 96, cy - 96, cx - 140, cy - 140, 18, DARKRED)
    thick_line(cx + 96, cy - 96, cx + 140, cy - 140, 18, DARKRED)
    ellipse(cx - 158, cy - 152, 62, 40, GOLD)
    ellipse(cx + 158, cy - 152, 62, 40, GOLD)
    ellipse(cx - 158, cy - 140, 62, 26, (224, 158, 38))
    ellipse(cx + 158, cy - 140, 62, 26, (224, 158, 38))
    thick_line(cx, cy - 128, cx + 34, cy - 176, 14, DARKRED)
    disc(cx + 42, cy - 182, 21, RED)
    # body and face
    disc(cx, cy, 148, DARKRED)
    disc(cx, cy - 8, 148, RED)
    disc(cx, cy - 6, 116, CREAM)
    disc(cx, cy - 6, 104, WHITE)
    # tick dots instead of numerals
    for k in range(12):
        ang = k * math.pi / 6
        r = 88 if k % 3 == 0 else 92
        disc(cx + r * math.cos(ang), cy - 6 + r * math.sin(ang),
             8 if k % 3 == 0 else 5, INK)
    # hands: five to seven, and nobody is waking up
    thick_line(cx, cy - 6, cx - 40, cy - 58, 15, INK)
    thick_line(cx, cy - 6, cx + 66, cy - 34, 11, INK)
    disc(cx, cy - 6, 13, RED)
    # open ringing mouth below centre
    ellipse(cx, cy + 58, 30, 24, (140, 62, 74))
    ellipse(cx, cy + 68, 19, 11, PINK)
    # ring waves bursting sideways
    for side in (-1, 1):
        for i, rr in enumerate((196, 238, 280)):
            a0 = -0.55 if side > 0 else math.pi - 0.55
            arc(cx, cy - 60, rr, rr * 0.82, a0, a0 + 1.1, 11 - i * 2,
                GOLD if i % 2 else RED, 0.75)
    star(cx - 168, cy + 238, 28, GOLD)
    star(cx + 178, cy + 232, 24, GOLD)
    star(cx + 224, cy - 206, 24, GOLD)


def save_png(path):
    raw = bytearray()
    stride = W * 3
    for y in range(H):
        raw.append(0)
        raw.extend(px[y * stride:(y + 1) * stride])

    def chunk(tag, data):
        body = tag + data
        return struct.pack(">I", len(data)) + body + struct.pack(
            ">I", zlib.crc32(body) & 0xFFFFFFFF)

    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    with open(path, "wb") as fh:
        fh.write(png)
    os.chmod(path, 0o644)


def main():
    backdrop()
    ellipse(545, 848, 360, 52, INK, 0.18)
    cat()
    clock()
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    save_png(os.path.join(out_dir, "entry.png"))


if __name__ == "__main__":
    main()
