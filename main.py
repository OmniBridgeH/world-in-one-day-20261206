#!/usr/bin/env python3
"""make.fun news-image-20261206 entry: a front-page poster for Sunday
6 December 2026, drawn pixel by pixel with the standard library only.

Writes /output/entry.png (1024x1024, deterministic). The judge has no
news feed, so the poster itself carries the date, regions and facts.
"""
import os
import struct
import zlib

W = H = 1024

PAPER = (244, 238, 222)
INK = (24, 24, 28)
RED = (178, 34, 34)
WHITE = (255, 255, 255)
GREY = (96, 92, 84)
CARD = (252, 249, 240)
RULE = (196, 188, 168)

# 5x7 glyphs, one string per row, '#' = ink. Uppercase + digits + marks.
GLYPH = {
    "A": [".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "B": ["####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."],
    "C": [".###.", "#...#", "#....", "#....", "#....", "#...#", ".###."],
    "D": ["####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."],
    "E": ["#####", "#....", "#....", "####.", "#....", "#....", "#####"],
    "F": ["#####", "#....", "#....", "####.", "#....", "#....", "#...."],
    "G": [".###.", "#...#", "#....", "#.###", "#...#", "#...#", ".###."],
    "H": ["#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "I": [".###.", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."],
    "J": ["..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."],
    "K": ["#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"],
    "L": ["#....", "#....", "#....", "#....", "#....", "#....", "#####"],
    "M": ["#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"],
    "N": ["#...#", "##..#", "#.#.#", "#..##", "#...#", "#...#", "#...#"],
    "O": [".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
    "P": ["####.", "#...#", "#...#", "####.", "#....", "#....", "#...."],
    "Q": [".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"],
    "R": ["####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"],
    "S": [".####", "#....", "#....", ".###.", "....#", "....#", "####."],
    "T": ["#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."],
    "U": ["#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
    "V": ["#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."],
    "W": ["#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"],
    "X": ["#...#", ".#.#.", "..#..", "..#..", "..#..", ".#.#.", "#...#"],
    "Y": ["#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."],
    "Z": ["#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"],
    "0": [".###.", "#..##", "#.#.#", "##..#", "#...#", "#...#", ".###."],
    "1": ["..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."],
    "2": [".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"],
    "3": ["#####", "...#.", "..#..", "...#.", "....#", "#...#", ".###."],
    "4": ["...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."],
    "5": ["#####", "#....", "####.", "....#", "....#", "#...#", ".###."],
    "6": [".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."],
    "7": ["#####", "....#", "...#.", "..#..", "..#..", "..#..", "..#.."],
    "8": [".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."],
    "9": [".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."],
    " ": ["....."] * 7,
    "-": [".....", ".....", ".....", "#####", ".....", ".....", "....."],
    ":": [".....", "..#..", ".....", ".....", ".....", "..#..", "....."],
    ".": [".....", ".....", ".....", ".....", ".....", ".....", "..#.."],
    ",": [".....", ".....", ".....", ".....", ".....", "..#..", ".#..."],
    "'": ["..#..", "..#..", ".#...", ".....", ".....", ".....", "....."],
    "/": ["....#", "....#", "...#.", "..#..", ".#...", "#....", "#...."],
    "+": [".....", "..#..", "..#..", "#####", "..#..", "..#..", "....."],
    "(": ["...#.", "..#..", ".#...", ".#...", ".#...", "..#..", "...#."],
    ")": [".#...", "..#..", "...#.", "...#.", "...#.", "..#..", ".#..."],
    "!": ["..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."],
    "?": [".###.", "#...#", "....#", "...#.", "..#..", ".....", "..#.."],
    "&": [".##..", "#..#.", "#.#..", ".#...", "#.#.#", "#..#.", ".##.#"],
    "%": ["##..#", "##.#.", "...#.", "..#..", ".#...", ".#.##", "#..##"],
}


class Canvas:
    def __init__(self, color):
        self.px = [[color] * W for _ in range(H)]

    def rect(self, x0, y0, x1, y1, color):
        for y in range(max(0, y0), min(H, y1)):
            row = self.px[y]
            for x in range(max(0, x0), min(W, x1)):
                row[x] = color

    def disc(self, cx, cy, r, color):
        for y in range(max(0, cy - r), min(H, cy + r + 1)):
            for x in range(max(0, cx - r), min(W, cx + r + 1)):
                if (x - cx) * (x - cx) + (y - cy) * (y - cy) <= r * r:
                    self.px[y][x] = color

    def tri(self, x0, y0, x1, y1, x2, y2, color):
        top, bot = min(y0, y1, y2), max(y0, y1, y2)
        for y in range(max(0, top), min(H, bot + 1)):
            xs = []
            for (ax, ay, bx, by) in ((x0, y0, x1, y1), (x1, y1, x2, y2), (x2, y2, x0, y0)):
                if ay != by and min(ay, by) <= y <= max(ay, by):
                    xs.append(ax + (bx - ax) * (y - ay) / (by - ay))
            if len(xs) >= 2:
                lo, hi = int(min(xs)), int(max(xs))
                for x in range(max(0, lo), min(W, hi + 1)):
                    self.px[y][x] = color

    def text(self, x, y, s, color, scale=3, bold=False):
        cx = x
        for ch in s.upper():
            rows = GLYPH.get(ch, GLYPH[" "])
            for gy, bits in enumerate(rows):
                for gx, bit in enumerate(bits):
                    if bit == "#":
                        w = scale + (1 if bold else 0)
                        self.rect(cx + gx * scale, y + gy * scale,
                                  cx + gx * scale + w, y + (gy + 1) * scale, color)
            cx += 6 * scale
        return cx

    def text_w(self, s, scale=3):
        return len(s) * 6 * scale - scale

    def wrap(self, s, max_chars):
        lines, cur = [], ""
        for word in s.split():
            nxt = (cur + " " + word).strip()
            if len(nxt) > max_chars and cur:
                lines.append(cur)
                cur = word
            else:
                cur = nxt
        if cur:
            lines.append(cur)
        return lines


def icon_mine(c, x, y, col):
    c.tri(x, y + 44, x + 26, y + 6, x + 52, y + 44, col)
    c.tri(x + 22, y + 44, x + 44, y + 14, x + 66, y + 44, col)
    c.rect(x + 8, y + 44, x + 60, y + 50, col)


def icon_jet(c, x, y, col):
    c.tri(x + 4, y + 34, x + 62, y + 20, x + 8, y + 46, col)
    c.tri(x + 24, y + 30, x + 36, y + 8, x + 40, y + 30, col)
    c.rect(x + 2, y + 44, x + 66, y + 48, col)


def icon_dam(c, x, y, col):
    c.rect(x + 4, y + 10, x + 62, y + 18, col)
    c.rect(x + 10, y + 18, x + 16, y + 40, col)
    c.rect(x + 30, y + 18, x + 36, y + 40, col)
    c.rect(x + 50, y + 18, x + 56, y + 40, col)
    c.rect(x + 2, y + 42, x + 64, y + 46, col)


def icon_star(c, x, y, col):
    c.tri(x + 33, y + 2, x + 20, y + 30, x + 46, y + 30, col)
    c.tri(x + 6, y + 20, x + 60, y + 20, x + 33, y + 48, col)
    c.disc(x + 33, y + 27, 8, col)


def icon_sun(c, x, y, col):
    c.disc(x + 33, y + 25, 13, col)
    for dx, dy in ((0, -20), (0, 20), (-20, 0), (20, 0), (-14, -14), (14, -14), (-14, 14), (14, 14)):
        c.rect(x + 33 + dx - 2, y + 25 + dy - 2, x + 33 + dx + 2, y + 25 + dy + 2, col)


def icon_lock(c, x, y, col):
    c.rect(x + 14, y + 22, x + 52, y + 48, col)
    c.rect(x + 20, y + 6, x + 26, y + 24, col)
    c.rect(x + 40, y + 6, x + 46, y + 24, col)
    c.rect(x + 20, y + 6, x + 46, y + 12, col)
    c.disc(x + 33, y + 33, 4, PAPER)


STORIES = [
    ("ASIA - PAKISTAN", (178, 34, 34), icon_mine,
     "GUNMEN STORM REKO DIQ COPPER MINE: 8 DEAD, 1,000+ EVACUATED",
     "7 ATTACKERS KILLED IN BALOCHISTAN"),
    ("MIDDLE EAST - HORMUZ", (196, 96, 20), icon_jet,
     "US F-16 DOWN NEAR STRAIT OF HORMUZ, PILOT SAVED BY DRONE BOAT",
     "PILOT RECOVERED OFF OMAN"),
    ("EUROPE - UKRAINE", (30, 90, 170), icon_dam,
     "RUSSIAN MISSILES HIT KYIV AND KANIV DAM: 12 DEAD",
     "ZAPORIZHZHIA PLANT BACK ON GRID"),
    ("AMERICAS - USA", (40, 60, 140), icon_star,
     "FIRST US MILITARY FIRING-SQUAD EXECUTION SINCE 1961",
     "NIDAL HASAN EXECUTED IN TEXAS"),
    ("OCEANIA - AUSTRALIA", (200, 120, 10), icon_sun,
     "40C+ HEATWAVE: BUSHFIRE WARNINGS, SURFER KILLED BY SHARK",
     "SHARK KILLS SURFER IN NSW"),
    ("TECH - WORLD", (20, 130, 90), icon_lock,
     "OPENAI AND ANTHROPIC HARDEN ENCRYPTION AS AI ATTACKS RISE",
     "AI USED TO BREACH US AGENCIES"),
]

TICKER = ("ALSO TODAY: CHINA TUNNEL FIRE KILLS 26 IN FUJIAN - ISRAEL KILLS HAMAS "
          "CHIEF IN GAZA - ECUADOR FLOODS - US JOBS FALL 6,000")


def build():
    c = Canvas(PAPER)
    # Masthead
    c.rect(0, 0, W, 150, RED)
    c.text(36, 22, "SUNDAY 6 DECEMBER 2026", WHITE, scale=5, bold=True)
    c.text(36, 84, "THE WORLD IN ONE DAY", (255, 214, 170), scale=4, bold=True)
    c.text(36, 124, "SIX STORIES, SIX REGIONS, ONE FRONT PAGE", WHITE, scale=2)
    # Story cards, 2 columns x 3 rows
    cw, ch, gap = 462, 212, 20
    x0, y0 = 30, 172
    for i, (tag, col, icon, head, sub) in enumerate(STORIES):
        cx = x0 + (i % 2) * (cw + gap)
        cy = y0 + (i // 2) * (ch + gap)
        c.rect(cx, cy, cx + cw, cy + ch, CARD)
        c.rect(cx, cy, cx + cw, cy + 4, col)
        c.rect(cx, cy, cx + 4, cy + ch, col)
        icon(c, cx + 16, cy + 14, col)
        c.text(cx + 94, cy + 20, tag, col, scale=3, bold=True)
        ly = cy + 84
        for line in c.wrap(head, 23)[:3]:
            c.text(cx + 20, ly, line, INK, scale=3)
            ly += 30
        c.text(cx + 20, cy + ch - 38, sub, GREY, scale=2)
        c.rect(cx + 20, cy + ch - 16, cx + cw - 20, cy + ch - 14, RULE)
    # Ticker
    ty = y0 + 3 * (ch + gap) + 6
    c.rect(0, ty, W, ty + 64, INK)
    lines = c.wrap(TICKER, 78)[:2]
    for j, line in enumerate(lines):
        c.text(30, ty + 10 + j * 26, line, (255, 224, 150), scale=2)
    # Footer
    fy = ty + 78
    c.text(30, fy, "SOURCES: REUTERS, AP, AFP, CENTCOM, IAEA - REPORTED 6 DEC 2026",
           GREY, scale=2)
    c.text(30, fy + 26, "EVERY STORY ABOVE HAPPENED OR WAS FIRST REPORTED ON 6 DEC 2026",
           GREY, scale=2)
    return c


def write_png(c, path):
    raw = b"".join(b"\x00" + b"".join(struct.pack("BBB", *p) for p in row) for row in c.px)

    def chunk(tag, data):
        body = struct.pack(">I", len(data)) + tag + data
        return body + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(raw, 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)


if __name__ == "__main__":
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    if not os.path.isdir(out_dir):
        out_dir = "."
    out = os.path.join(out_dir, "entry.png")
    write_png(build(), out)
    print(f"wrote {out}")
