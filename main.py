"""Friendly Robot Baking Bread.

Draws a 1024x1024 illustration with only the Python standard library
and writes it to /output/entry.png as a PNG.
"""
import math
import os
import struct
import zlib

W = H = 1024
px = bytearray(W * H * 3)


def blend(dst, src, alpha):
    return tuple(int(d + (s - d) * alpha) for d, s in zip(dst, src))


def put(x, y, color, alpha=1.0):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        if alpha < 1.0:
            old = (px[i], px[i + 1], px[i + 2])
            color = blend(old, color, alpha)
        px[i:i + 3] = bytes(color)


def rect(x0, y0, x1, y1, color, alpha=1.0):
    for y in range(int(y0), int(y1)):
        for x in range(int(x0), int(x1)):
            put(x, y, color, alpha)


def ellipse(cx, cy, rx, ry, color, alpha=1.0):
    for y in range(int(cy - ry), int(cy + ry) + 1):
        for x in range(int(cx - rx), int(cx + rx) + 1):
            if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                put(x, y, color, alpha)


def circle(cx, cy, r, color, alpha=1.0):
    ellipse(cx, cy, r, r, color, alpha)


def rrect(x0, y0, x1, y1, r, color, alpha=1.0):
    rect(x0 + r, y0, x1 - r, y1, color, alpha)
    rect(x0, y0 + r, x1, y1 - r, color, alpha)
    for cx, cy in ((x0 + r, y0 + r), (x1 - r, y0 + r),
                   (x0 + r, y1 - r), (x1 - r, y1 - r)):
        circle(cx, cy, r, color, alpha)


def thick_line(x0, y0, x1, y1, width, color, alpha=1.0):
    steps = max(2, int(math.hypot(x1 - x0, y1 - y0)))
    for s in range(steps + 1):
        t = s / steps
        circle(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, width / 2, color, alpha)


def arc(cx, cy, r, a0, a1, width, color, alpha=1.0):
    steps = max(8, int(abs(a1 - a0) * r))
    for s in range(steps + 1):
        a = a0 + (a1 - a0) * s / steps
        circle(cx + r * math.cos(a), cy + r * math.sin(a), width / 2, color, alpha)


def gradient(top, bottom):
    for y in range(H):
        color = blend(top, bottom, y / H)
        rect(0, y, W, y + 1, color)


CREAM = (255, 243, 224)
WALL_TOP = (255, 226, 188)
WALL_BOT = (250, 198, 150)
WOOD = (166, 106, 64)
WOOD_DARK = (128, 76, 44)
TEAL = (64, 160, 158)
TEAL_DARK = (38, 112, 116)
CORAL = (240, 110, 88)
GOLD = (245, 178, 80)
BREAD = (222, 152, 74)
BREAD_DARK = (186, 112, 46)
STEEL = (196, 214, 220)
STEEL_DARK = (120, 150, 162)
INK = (52, 58, 74)
WHITE = (255, 255, 255)


def draw_background():
    gradient(WALL_TOP, WALL_BOT)
    # soft polka dots on the wall
    for row in range(6):
        for col in range(8):
            x = 70 + col * 128 + (64 if row % 2 else 0)
            y = 60 + row * 105
            circle(x, y, 9, WHITE, 0.20)
    # window with morning sky, left
    rrect(72, 96, 352, 436, 26, WHITE)
    rrect(92, 116, 332, 416, 18, (168, 220, 240))
    circle(150, 180, 34, (255, 214, 110))
    ellipse(250, 190, 62, 24, WHITE, 0.9)
    ellipse(180, 300, 74, 26, WHITE, 0.75)
    rect(204, 116, 220, 416, WHITE)
    rect(92, 256, 332, 272, WHITE)
    # hanging lamp, right
    thick_line(812, 0, 812, 120, 8, INK)
    ellipse(812, 168, 108, 62, CORAL)
    rect(704, 168, 920, 182, CORAL)
    circle(812, 196, 30, (255, 226, 140))
    ellipse(812, 300, 190, 130, (255, 220, 140), 0.16)
    # shelf with jars, right
    rect(660, 420, 968, 442, WOOD)
    for i, (jx, jc) in enumerate(((700, TEAL), (790, CORAL), (880, GOLD))):
        rrect(jx, 348, jx + 58, 420, 12, jc)
        rect(jx + 6, 332, jx + 52, 350, WOOD_DARK)
        ellipse(jx + 29, 392, 16, 20, WHITE, 0.35)
    # counter
    rect(0, 800, W, H, WOOD)
    rect(0, 800, W, 830, WOOD_DARK)
    for x in range(40, W, 150):
        thick_line(x, 856, x + 90, 856, 6, WOOD_DARK, 0.45)
        thick_line(x, 940, x + 90, 940, 6, WOOD_DARK, 0.35)


def draw_robot_body():
    cx = 512
    # soft shadow on the counter
    ellipse(cx, 872, 250, 34, (90, 50, 30), 0.30)
    # legs and feet
    rrect(cx - 108, 760, cx - 44, 852, 26, STEEL_DARK)
    rrect(cx + 44, 760, cx + 108, 852, 26, STEEL_DARK)
    ellipse(cx - 82, 862, 58, 20, CORAL)
    ellipse(cx + 82, 862, 58, 20, CORAL)
    # torso
    rrect(cx - 168, 520, cx + 168, 790, 70, TEAL)
    rrect(cx - 168, 520, cx + 168, 600, 70, TEAL_DARK, 0.35)
    ellipse(cx - 96, 610, 44, 92, WHITE, 0.20)
    # apron
    rrect(cx - 118, 596, cx + 118, 786, 40, CREAM)
    rect(cx - 118, 596, cx + 118, 632, CORAL)
    # apron pocket with a wheat sprig
    rrect(cx - 52, 690, cx + 52, 762, 16, (255, 230, 196))
    thick_line(cx, 752, cx, 706, 7, BREAD_DARK)
    for i in range(3):
        y = 742 - i * 14
        ellipse(cx - 16, y, 16, 8, GOLD)
        ellipse(cx + 16, y, 16, 8, GOLD)
    # chest heart light
    circle(cx - 17, 560, 19, CORAL)
    circle(cx + 17, 560, 19, CORAL)
    for y in range(560, 606):
        half = 34 * (1 - (y - 560) / 46)
        rect(cx - half, y, cx + half, y + 1, CORAL)
    circle(cx - 12, 552, 7, WHITE, 0.8)


def draw_robot_head():
    cx = 512
    # neck
    rect(cx - 42, 478, cx + 42, 536, STEEL_DARK)
    # ears
    circle(cx - 176, 360, 40, CORAL)
    circle(cx + 176, 360, 40, CORAL)
    circle(cx - 176, 360, 18, GOLD)
    circle(cx + 176, 360, 18, GOLD)
    # head
    rrect(cx - 172, 196, cx + 172, 500, 92, STEEL)
    ellipse(cx - 92, 280, 52, 78, WHITE, 0.45)
    # face screen
    rrect(cx - 138, 252, cx + 138, 452, 66, INK)
    # happy closed eyes (arcs)
    arc(cx - 66, 356, 34, math.pi * 1.08, math.pi * 1.92, 13, (140, 240, 220))
    arc(cx + 66, 356, 34, math.pi * 1.08, math.pi * 1.92, 13, (140, 240, 220))
    # smile
    arc(cx, 378, 42, math.pi * 0.15, math.pi * 0.85, 12, (255, 214, 140))
    # blush
    ellipse(cx - 104, 398, 26, 14, CORAL, 0.75)
    ellipse(cx + 104, 398, 26, 14, CORAL, 0.75)
    # chef hat
    rrect(cx - 128, 150, cx + 128, 216, 26, WHITE)
    circle(cx - 92, 142, 62, WHITE)
    circle(cx, 112, 78, WHITE)
    circle(cx + 92, 142, 62, WHITE)
    ellipse(cx - 40, 104, 34, 24, (238, 244, 248))
    rect(cx - 128, 196, cx + 128, 216, (226, 236, 242))


def draw_arms_and_bread():
    cx = 512
    # arms reaching forward to hold the tray
    thick_line(cx - 150, 580, cx - 238, 668, 54, TEAL_DARK)
    thick_line(cx + 150, 580, cx + 238, 668, 54, TEAL_DARK)
    circle(cx - 150, 580, 40, TEAL)
    circle(cx + 150, 580, 40, TEAL)
    # oven mitts
    circle(cx - 248, 676, 42, CORAL)
    circle(cx + 248, 676, 42, CORAL)
    circle(cx - 248, 676, 42, CORAL)
    arc(cx - 248, 676, 28, 0, math.pi, 7, WHITE, 0.55)
    arc(cx + 248, 676, 28, 0, math.pi, 7, WHITE, 0.55)
    # tray
    ellipse(cx, 676, 272, 40, STEEL_DARK)
    ellipse(cx, 664, 272, 40, STEEL)
    ellipse(cx, 662, 238, 30, (224, 236, 240))
    # bread loaf on the tray
    ellipse(cx, 630, 196, 84, BREAD_DARK)
    ellipse(cx, 606, 196, 92, BREAD)
    ellipse(cx - 56, 556, 108, 46, (240, 184, 104))
    # scoring slashes on the crust
    for i, dx in enumerate((-110, -38, 38, 110)):
        thick_line(cx + dx - 26, 578, cx + dx + 26, 552, 13, CREAM, 0.9)
    # small rolls beside the loaf
    for dx in (-232, 232):
        ellipse(cx + dx, 646, 44, 28, BREAD)
        thick_line(cx + dx - 18, 638, cx + dx + 18, 630, 8, CREAM, 0.9)
    # rising steam curls
    for dx, phase in ((-120, 0.0), (0, 1.4), (120, 2.8)):
        for s in range(46):
            t = s / 45
            x = cx + dx + 22 * math.sin(phase + t * 5.2)
            y = 500 - t * 92
            circle(x, y, 10 - 5 * t, WHITE, 0.26 * (1 - t * 0.6))
    # floating hearts
    for hx, hy, hs in ((238, 520, 16), (792, 540, 13), (716, 452, 10)):
        circle(hx - hs // 2, hy, hs // 2 + 2, CORAL, 0.85)
        circle(hx + hs // 2, hy, hs // 2 + 2, CORAL, 0.85)
        for y in range(hy, hy + hs + 8):
            half = hs * (1 - (y - hy) / (hs + 8))
            rect(hx - half, y, hx + half, y + 1, CORAL, 0.85)


def draw_props():
    # flour sack, left of the robot
    rrect(96, 668, 216, 806, 30, CREAM)
    rect(96, 668, 216, 700, CORAL)
    ellipse(156, 748, 34, 26, GOLD)
    thick_line(156, 770, 156, 728, 6, BREAD_DARK)
    for i in range(3):
        y = 758 - i * 12
        ellipse(142, y, 13, 7, GOLD)
        ellipse(170, y, 13, 7, GOLD)
    # rolling pin, right
    thick_line(812, 772, 942, 738, 34, (232, 196, 150))
    thick_line(782, 780, 820, 770, 16, WOOD_DARK)
    thick_line(934, 740, 972, 730, 16, WOOD_DARK)
    # bowl of eggs, right
    ellipse(884, 668, 74, 30, TEAL_DARK)
    ellipse(884, 656, 74, 26, TEAL)
    for dx in (-36, 0, 36):
        ellipse(884 + dx, 640, 22, 27, CREAM)
    # bunting across the top corners
    for i in range(5):
        x = 30 + i * 66
        y = 26 + int(20 * math.sin(i / 4 * math.pi))
        color = (CORAL, GOLD, TEAL, CORAL, GOLD)[i]
        for dy in range(44):
            half = 26 * (1 - dy / 44)
            rect(x - half, y + dy, x + half, y + dy + 1, color, 0.9)
        x = 994 - i * 66
        color = (TEAL, GOLD, CORAL, TEAL, GOLD)[i]
        for dy in range(44):
            half = 26 * (1 - dy / 44)
            rect(x - half, y + dy, x + half, y + dy + 1, color, 0.9)


def write_png(path):
    raw = bytearray()
    stride = W * 3
    for y in range(H):
        raw.append(0)
        raw += px[y * stride:(y + 1) * stride]
    def chunk(tag, data):
        body = tag + data
        return struct.pack(">I", len(data)) + body + struct.pack(
            ">I", zlib.crc32(body) & 0xFFFFFFFF)
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


def main():
    draw_background()
    draw_robot_body()
    draw_robot_head()
    draw_arms_and_bread()
    draw_props()
    os.makedirs("/output", exist_ok=True)
    size = write_png("/output/entry.png")
    print("wrote /output/entry.png", size, "bytes")


if __name__ == "__main__":
    main()
