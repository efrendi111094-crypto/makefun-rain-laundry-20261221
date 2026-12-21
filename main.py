#!/usr/bin/env python3
"""One frame: the exact second rain starts on laundry that just went out.

Draws a 1024x1024 PNG with nothing but the Python standard library.
The scene is rendered at double size and box-downsampled for smooth edges.
Left half: innocent blue sky and a smug sun. Right half: one fat storm
cloud parked precisely over the washing line, first heavy drops already
splashing on the shirts, and the owner below still holding the last
clothespin, staring up in betrayal. A little garden sign keeps score.
"""
import math
import os
import struct
import zlib

W = H = 1024
S = 2                      # supersample factor
CW, CH = W * S, H * S
buf = bytearray(CW * CH * 3)


def put(x, y, rgb):
    if 0 <= x < CW and 0 <= y < CH:
        i = (y * CW + x) * 3
        buf[i:i + 3] = bytes(rgb)


def span(y, x0, x1, rgb):
    if y < 0 or y >= CH:
        return
    x0 = max(0, x0)
    x1 = min(CW - 1, x1)
    if x1 < x0:
        return
    i = (y * CW + x0) * 3
    buf[i:i + (x1 - x0 + 1) * 3] = bytes(rgb) * (x1 - x0 + 1)


def rect(x, y, w, h, rgb):
    for yy in range(int(y * S), int((y + h) * S)):
        span(yy, int(x * S), int((x + w) * S) - 1, rgb)


def ellipse(cx, cy, rx, ry, rgb):
    for yy in range(int((cy - ry) * S), int((cy + ry) * S) + 1):
        t = (yy / S - cy) / ry
        if abs(t) > 1:
            continue
        dx = rx * math.sqrt(1 - t * t)
        span(yy, int((cx - dx) * S), int((cx + dx) * S), rgb)


def circle(cx, cy, r, rgb):
    ellipse(cx, cy, r, r, rgb)


def poly(points, rgb):
    ys = [p[1] for p in points]
    for yy in range(int(min(ys) * S), int(max(ys) * S) + 1):
        y = yy / S
        xs = []
        n = len(points)
        for i in range(n):
            x1, y1 = points[i]
            x2, y2 = points[(i + 1) % n]
            if (y1 <= y < y2) or (y2 <= y < y1):
                xs.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            span(yy, int(xs[i] * S), int(xs[i + 1] * S), rgb)


def line(x1, y1, x2, y2, width, rgb):
    steps = max(2, int(math.hypot(x2 - x1, y2 - y1) * S))
    for i in range(steps + 1):
        t = i / steps
        circle(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t, width / 2, rgb)


def blend(rgb, other, t):
    return tuple(int(a + (b - a) * t) for a, b in zip(rgb, other))


# ---------------------------------------------------------------- sky
# Innocent blue on the left, bruised storm grey creeping in from the right.
for yy in range(CH):
    y = yy / S
    base = blend((86, 168, 235), (196, 232, 250), min(1.0, y / 760))
    storm = blend((44, 54, 82), (110, 122, 146), min(1.0, y / 760))
    for seg in range(0, W, 8):
        t = max(0.0, min(1.0, (seg + 4 - 430) / 420))
        t = t * t * (3 - 2 * t)
        span(yy, seg * S, (seg + 8) * S - 1, blend(base, storm, t))

# Smug sun, far left, pretending it saw nothing.
for r, a in ((150, 0.18), (118, 0.25)):
    circle(128, 128, r, blend((255, 214, 90), (150, 205, 245), 1 - a))
circle(128, 128, 74, (255, 205, 64))
circle(128, 128, 64, (255, 219, 96))
for ang in range(0, 360, 30):                      # short stubby rays
    a = math.radians(ang)
    line(128 + 84 * math.cos(a), 128 + 84 * math.sin(a),
         128 + 104 * math.cos(a), 128 + 104 * math.sin(a), 9, (255, 205, 64))
circle(108, 118, 7, (120, 80, 20))                 # sun eyes, looking away
circle(146, 118, 7, (120, 80, 20))
for i in range(21):                                # flat unimpressed mouth
    a = math.radians(200 + i * 7)
    circle(128 + 30 * math.cos(a), 128 - 30 * math.sin(a) + 26, 4, (120, 80, 20))

# One innocent white cloud drifting off, minding its business.
for cx, cy, rx, ry in ((300, 150, 92, 40), (252, 168, 62, 32), (352, 168, 66, 34)):
    ellipse(cx, cy, rx, ry, (250, 252, 255))
ellipse(300, 182, 96, 22, (226, 238, 250))

# ---------------------------------------------------------------- the villain
# A single storm cloud, parked with suspicious precision over the line.
cloud_dark = (58, 68, 96)
cloud_mid = (78, 90, 120)
cloud_lite = (104, 118, 148)
puffs = [(560, 196, 150, 74), (690, 150, 168, 92), (830, 168, 156, 84),
         (930, 214, 118, 64), (640, 228, 150, 62), (790, 232, 168, 66),
         (500, 240, 96, 48)]
for cx, cy, rx, ry in puffs:
    ellipse(cx, cy + 16, rx, ry, cloud_dark)
for cx, cy, rx, ry in puffs:
    ellipse(cx, cy, rx, ry, cloud_mid)
for cx, cy, rx, ry in puffs[:4]:
    ellipse(cx - rx * 0.22, cy - ry * 0.34, rx * 0.55, ry * 0.5, cloud_lite)
# Grumpy cloud face: it waited all morning for this.
line(676, 176, 724, 196, 11, (34, 40, 62))          # angled brows
line(836, 176, 788, 196, 11, (34, 40, 62))
circle(706, 216, 13, (30, 36, 56))
circle(806, 216, 13, (30, 36, 56))
circle(710, 211, 4, (255, 255, 255))
circle(810, 211, 4, (255, 255, 255))
for i in range(25):                                # smug little grin
    a = math.radians(15 + i * 6.2)
    circle(756 + 44 * math.cos(a), 236 + 30 * math.sin(a), 6, (34, 40, 62))

# ---------------------------------------------------------------- ground
rect(0, 812, W, H - 812, (74, 160, 76))
for yy in range(int(812 * S), CH):                 # mown stripes
    y = yy / S
    shift = int((y - 812) * 0.6)
    for seg in range(-1, W // 128 + 1):
        if seg % 2 == 0:
            span(yy, (seg * 128 - shift) * S, ((seg + 1) * 128 - shift) * S - 1,
                 (86, 176, 84))
# Picket fence along the back.
for fx in range(8, W, 64):
    poly([(fx, 812), (fx, 742), (fx + 22, 722), (fx + 44, 742), (fx + 44, 812)],
         (240, 236, 224))
rect(0, 764, W, 12, (228, 222, 206))
rect(0, 800, W, 12, (228, 222, 206))
# Flowers that have not yet heard the news.
for fx, fy, c in ((70, 920, (244, 114, 182)), (150, 962, (255, 209, 102)),
                  (240, 930, (244, 114, 182)), (920, 950, (255, 209, 102)),
                  (850, 916, (186, 140, 255)), (330, 972, (255, 255, 255))):
    line(fx, fy + 26, fx, fy, 5, (46, 120, 54))
    for dx, dy in ((-11, 0), (11, 0), (0, -11), (0, 11)):
        circle(fx + dx, fy + dy, 10, c)
    circle(fx, fy, 7, (255, 240, 170))

# ---------------------------------------------------------------- washing line
pole = (96, 70, 52)
rect(118, 372, 16, 452, pole)                      # left post
rect(884, 372, 16, 452, pole)                      # right post
line(126, 824, 70, 884, 10, pole)                  # braces
line(892, 824, 948, 884, 10, pole)
# Two sagging lines.
def sag_y(x, base):
    t = (x - 126) / (892 - 126)
    return base + 34 * 4 * t * (1 - t)

for base in (392, 452):
    prev = None
    for x in range(126, 893, 8):
        y = sag_y(x, base)
        if prev:
            line(prev[0], prev[1], x, y, 4, (70, 62, 58))
        prev = (x, y)


def pin(x, y, rgb=(250, 190, 60)):
    rect(x - 5, y - 16, 10, 30, rgb)
    rect(x - 5, y - 16, 10, 6, blend(rgb, (0, 0, 0), 0.25))


def shirt(x, top, rgb, stripe):
    y = sag_y(x + 62, 392)
    poly([(x, y + 6), (x - 34, y + 52), (x - 6, y + 78), (x + 8, y + 58),
          (x + 8, y + 168), (x + 116, y + 168), (x + 116, y + 58),
          (x + 130, y + 78), (x + 158, y + 52), (x + 124, y + 6),
          (x + 92, y + 22), (x + 62, y + 30), (x + 32, y + 22)], rgb)
    rect(x + 8, y + 118, 108, 20, stripe)          # chest stripe
    rect(x + 8, y + 150, 108, 18, blend(rgb, (0, 0, 0), 0.14))
    pin(x + 16, y + 2)
    pin(x + 108, y + 2)
    return y


def towel(x, rgb, stripe):
    y = sag_y(x + 55, 452)
    rect(x, y, 110, 150, rgb)
    rect(x, y + 104, 110, 16, stripe)
    rect(x, y + 130, 110, 10, stripe)
    for i in range(9):                             # fringe
        line(x + 8 + i * 12, y + 150, x + 8 + i * 12, y + 166, 4, rgb)
    pin(x + 14, y - 2, (240, 110, 90))
    pin(x + 96, y - 2, (240, 110, 90))
    return y


def pants(x, rgb):
    y = sag_y(x + 55, 392)
    poly([(x, y), (x + 110, y), (x + 118, y + 176), (x + 70, y + 176),
          (x + 55, y + 84), (x + 40, y + 176), (x - 8, y + 176)], rgb)
    rect(x, y, 110, 20, blend(rgb, (0, 0, 0), 0.2))
    pin(x + 16, y - 2, (110, 190, 240))
    pin(x + 94, y - 2, (110, 190, 240))
    return y


def sock(x, rgb, toe):
    y = sag_y(x + 20, 452)
    poly([(x, y), (x + 40, y), (x + 40, y + 66), (x + 66, y + 88),
          (x + 60, y + 112), (x, y + 104)], rgb)
    circle(x + 56, y + 98, 13, toe)
    rect(x, y, 40, 14, toe)
    pin(x + 20, y - 4, (160, 220, 130))
    return y


shirt(196, 0, (250, 250, 248), (240, 90, 90))      # white tee, red stripe
pants(392, (66, 104, 178))                         # jeans
shirt(560, 0, (255, 196, 64), (250, 250, 248))     # yellow shirt
towel(238, (96, 196, 220), (250, 250, 248))        # blue towel
sock(430, (250, 250, 248), (240, 90, 90))
sock(520, (250, 250, 248), (66, 104, 178))
towel(640, (244, 140, 180), (255, 240, 250))       # pink towel
# One small brave sock on the far right, first to get hit.
sock(806, (255, 240, 170), (240, 140, 60))

# Wet spots already blooming on the clothes under the cloud.
for cx, cy, r in ((640, 520, 26), (700, 560, 18), (600, 572, 15),
                  (470, 492, 20), (838, 552, 13), (300, 572, 12)):
    ellipse(cx, cy, r, r * 0.72, (96, 138, 188))

# ---------------------------------------------------------------- first rain
drop = (86, 160, 235)
drop_lite = (170, 216, 255)
drops = [(500, 330), (580, 306), (660, 348), (742, 300), (824, 340),
         (906, 318), (540, 420), (700, 430), (860, 440), (620, 250),
         (780, 252), (950, 400), (462, 392), (910, 500)]
for cx, cy in drops:                               # fat teardrops
    poly([(cx, cy - 34), (cx - 15, cy + 8), (cx + 15, cy + 8)], drop)
    circle(cx, cy + 10, 16, drop)
    circle(cx - 6, cy + 4, 5, drop_lite)
# Splash crowns where drops land on cloth (no puddle) and grass (puddle).
for cx, cy in ((640, 492), (712, 538), (838, 536), (470, 468)):
    for dx, dy in ((-20, -14), (-7, -24), (7, -24), (20, -14)):
        line(cx, cy, cx + dx, cy + dy, 6, drop)
        circle(cx + dx, cy + dy, 6, drop_lite)
for cx, cy in ((600, 880), (760, 918), (900, 886)):
    for dx, dy in ((-22, -16), (-8, -26), (8, -26), (22, -16)):
        line(cx, cy, cx + dx, cy + dy, 6, drop)
        circle(cx + dx, cy + dy, 6, drop_lite)
    ellipse(cx, cy + 6, 30, 8, blend((74, 160, 76), drop, 0.55))

# ---------------------------------------------------------------- the owner
# Big shocked head, one hand still up at the last clothespin.
skin = (246, 196, 156)
dress = (232, 84, 96)
poly([(452, 1010), (478, 806), (560, 806), (592, 1010)], dress)   # dress
poly([(478, 806), (560, 806), (568, 880), (470, 880)], blend(dress, (255, 255, 255), 0.18))
rect(486, 986, 26, 38, skin)                       # legs
rect(530, 986, 26, 38, skin)
ellipse(496, 1018, 24, 10, (70, 50, 90))           # shoes
ellipse(546, 1018, 24, 10, (70, 50, 90))
line(492, 828, 428, 700, 30, skin)                 # left arm down to basket
line(552, 828, 646, 636, 30, skin)                 # right arm still raised
circle(652, 628, 20, skin)                         # hand at the pin
pin(660, 612, (250, 190, 60))                      # the last clothespin
circle(428, 696, 19, skin)
# Laundry basket in the left hand, already empty. Of course it is.
poly([(352, 700), (504, 700), (482, 806), (374, 806)], (196, 140, 84))
for i in range(5):
    line(366 + i * 32, 706, 380 + i * 28, 800, 6, (160, 108, 60))
rect(348, 690, 160, 18, (172, 118, 66))
ellipse(428, 692, 62, 14, (120, 84, 48))
# Head, tilted up at the cloud.
circle(519, 716, 86, skin)
ellipse(519, 648, 88, 52, (92, 58, 40))            # hair cap
circle(588, 626, 34, (92, 58, 40))                 # bun
circle(588, 626, 34, (92, 58, 40))
ellipse(505, 700, 62, 66, skin)                    # face back over hair
for ex in (478, 540):                              # wide eyes, pupils up
    ellipse(ex, 692, 21, 26, (255, 255, 255))
    circle(ex + 6, 678, 10, (40, 32, 28))
    circle(ex + 9, 674, 3, (255, 255, 255))
line(452, 650, 500, 638, 9, (92, 58, 40))           # brows shot up
line(522, 638, 568, 650, 9, (92, 58, 40))
ellipse(512, 752, 20, 27, (122, 52, 48))           # open O mouth
ellipse(512, 762, 12, 14, (196, 96, 96))
circle(448, 736, 16, (248, 160, 150))              # cheeks
circle(576, 736, 16, (248, 160, 150))
# One fat drop landing square on her forehead.
poly([(519, 584), (503, 620), (535, 620)], drop)
circle(519, 622, 17, drop)
circle(513, 616, 5, drop_lite)
for dx, dy in ((-26, -14), (0, -24), (26, -14)):
    line(519, 612, 519 + dx, 612 + dy, 6, drop)
    circle(519 + dx, 612 + dy, 6, drop_lite)
# Exclamation of pure betrayal, clear of the towels.
rect(360, 452, 20, 62, (232, 60, 60))
circle(370, 538, 12, (232, 60, 60))

# Cat bolting for the fence, tail up, dry and smug.
cat = (70, 64, 78)
ellipse(196, 900, 62, 34, cat)
circle(256, 876, 30, cat)
poly([(236, 856), (244, 824), (262, 850)], cat)
poly([(262, 850), (282, 826), (284, 858)], cat)
circle(266, 872, 6, (255, 220, 120))
line(140, 886, 96, 820, 14, cat)                   # tail straight up
for lx in (160, 196, 228):
    line(lx, 926, lx - 14, 962, 13, cat)

# ---------------------------------------------------------------- score sign
# Tiny garden sign keeping the official record.
rect(742, 884, 14, 96, pole)
rect(640, 812, 220, 84, (250, 246, 232))
rect(640, 812, 220, 84, (250, 246, 232))
for x in range(640, 861, 4):
    put(x * S, 812 * S, (120, 96, 70))
FONT = {
    "D": ["110", "101", "101", "101", "110"], "R": ["110", "101", "110", "101", "101"],
    "Y": ["101", "101", "010", "010", "010"], ":": ["000", "010", "000", "010", "000"],
    "0": ["111", "101", "101", "101", "111"], "S": ["111", "100", "111", "001", "111"],
    "E": ["111", "100", "110", "100", "111"], "C": ["111", "100", "100", "100", "111"],
    " ": ["000"] * 5,
}


def sign_text(text, x, y, scale, rgb):
    cx = x
    for ch in text:
        glyph = FONT[ch]
        for row in range(5):
            for col in range(3):
                if glyph[row][col] == "1":
                    rect(cx + col * scale, y + row * scale, scale, scale, rgb)
        cx += 4 * scale


sign_text("DRY: 0 SEC", 662, 832, 5, (90, 64, 44))

# ---------------------------------------------------------------- write PNG
raw = bytearray()
for yy in range(H):
    raw.append(0)
    for xx in range(W):
        r = g = b = 0
        for dy in (0, 1):
            base = ((yy * 2 + dy) * CW + xx * 2) * 3
            r += buf[base] + buf[base + 3]
            g += buf[base + 1] + buf[base + 4]
            b += buf[base + 2] + buf[base + 5]
        raw += bytes((r // 4, g // 4, b // 4))


def chunk(tag, data):
    return (struct.pack(">I", len(data)) + tag + data
            + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))


png = (b"\x89PNG\r\n\x1a\n"
       + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
       + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
       + chunk(b"IEND", b""))

os.makedirs("/output", exist_ok=True)
with open("/output/entry.png", "wb") as fh:
    fh.write(png)
print(f"wrote /output/entry.png {W}x{H} {len(png)} bytes")
