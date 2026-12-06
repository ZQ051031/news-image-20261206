#!/usr/bin/env python3
"""THE WORLD TODAY -- Sunday 6 December 2026.

A newspaper front page that sums up the world's news of Sunday
6 December 2026, drawn from scratch and written to /output/entry.png.

Pure Python 3.13 standard library: a hand-built 5x7 bitmap font, a
small raster canvas, and a hand-rolled PNG encoder. No network, no
randomness, no wall-clock reads, so every run writes identical bytes.

    python3 main.py                 # writes /output/entry.png
    MAKEFUN_OUTPUT_DIR=out python3 main.py
    python3 main.py some/entry.png  # explicit output path
"""

import os
import struct
import sys
import zlib

PAGE_W, PAGE_H = 1024, 1024

# palette: newsprint
PAPER = (246, 241, 226)
INK = (24, 24, 24)
RED = (158, 27, 27)
BLUE = (31, 58, 95)
GREY = (100, 94, 82)
RULE = (214, 206, 188)
GOLD = (176, 132, 40)

MARGIN = 36
CONTENT_W = PAGE_W - 2 * MARGIN


# ------------------------------------------------------------------ font
# 5x7 bitmap font. A glyph is seven rows of five bits, '#' = ink.
GLYPHS = {
    'A': ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    'B': ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    'C': ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    'D': ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    'E': ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    'F': ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    'G': ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    'H': ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    'I': ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    'J': ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    'K': ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    'L': ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    'M': ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    'N': ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    'O': ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    'P': ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    'Q': ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    'R': ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    'S': ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    'T': ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    'U': ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    'V': ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    'W': ("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
    'X': ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    'Y': ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    'Z': ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    'a': ("00000", "00000", "01110", "00001", "01111", "10001", "01111"),
    'b': ("10000", "10000", "11110", "10001", "10001", "10001", "11110"),
    'c': ("00000", "00000", "01110", "10001", "10000", "10001", "01110"),
    'd': ("00001", "00001", "01111", "10001", "10001", "10001", "01111"),
    'e': ("00000", "00000", "01110", "10001", "11111", "10000", "01110"),
    'f': ("00110", "01001", "01000", "11110", "01000", "01000", "01000"),
    'g': ("00000", "01111", "10001", "10001", "01111", "00001", "01110"),
    'h': ("10000", "10000", "11110", "10001", "10001", "10001", "10001"),
    'i': ("00100", "00000", "01100", "00100", "00100", "00100", "01110"),
    'j': ("00010", "00000", "00110", "00010", "00010", "10010", "01100"),
    'k': ("10000", "10000", "10010", "10100", "11000", "10100", "10010"),
    'l': ("01100", "00100", "00100", "00100", "00100", "00100", "01110"),
    'm': ("00000", "00000", "11010", "10101", "10101", "10101", "10101"),
    'n': ("00000", "00000", "11110", "10001", "10001", "10001", "10001"),
    'o': ("00000", "00000", "01110", "10001", "10001", "10001", "01110"),
    'p': ("00000", "00000", "11110", "10001", "10001", "11110", "10000"),
    'q': ("00000", "00000", "01111", "10001", "10001", "01111", "00001"),
    'r': ("00000", "00000", "10110", "11001", "10000", "10000", "10000"),
    's': ("00000", "00000", "01111", "10000", "01110", "00001", "11110"),
    't': ("01000", "01000", "11110", "01000", "01000", "01000", "00110"),
    'u': ("00000", "00000", "10001", "10001", "10001", "10011", "01101"),
    'v': ("00000", "00000", "10001", "10001", "10001", "01010", "00100"),
    'w': ("00000", "00000", "10001", "10101", "10101", "10101", "01010"),
    'x': ("00000", "00000", "10001", "01010", "00100", "01010", "10001"),
    'y': ("00000", "10001", "10001", "10001", "01111", "00001", "01110"),
    'z': ("00000", "00000", "11111", "00010", "00100", "01000", "11111"),
    '0': ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    '1': ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    '2': ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    '3': ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    '4': ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    '5': ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    '6': ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    '7': ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    '8': ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    '9': ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    ' ': ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    '.': ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ',': ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '!': ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    '?': ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    '-': ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    ':': ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ';': ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    '(': ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ')': ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    '/': ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    '&': ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    '%': ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    '$': ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    '#': ("01010", "01010", "11111", "01010", "01010", "11111", "01010"),
    '+': ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    '=': ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    '"': ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
    '*': ("00000", "10101", "01110", "11111", "01110", "10101", "00000"),
    '@': ("01110", "10001", "10111", "10101", "10110", "10000", "01110"),
    '<': ("00010", "00100", "01000", "10000", "01000", "00100", "00010"),
    '>': ("01000", "00100", "00010", "00001", "00010", "00100", "01000"),
    '[': ("01110", "01000", "01000", "01000", "01000", "01000", "01110"),
    ']': ("01110", "00010", "00010", "00010", "00010", "00010", "01110"),
    '_': ("00000", "00000", "00000", "00000", "00000", "00000", "11111"),
}


def glyph_for(ch):
    return GLYPHS.get(ch, GLYPHS['?'])


# ------------------------------------------------------------------ canvas
class Page:
    """A flat RGB raster with tiny drawing helpers."""

    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.buf = bytearray(w * h * 3)
        r, g, b = bg
        for i in range(0, len(self.buf), 3):
            self.buf[i], self.buf[i + 1], self.buf[i + 2] = r, g, b

    def pixel(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.buf[i], self.buf[i + 1], self.buf[i + 2] = color

    def box(self, x, y, w, h, color):
        x0, x1 = max(0, x), min(self.w, x + w)
        for yy in range(max(0, y), min(self.h, y + h)):
            i = (yy * self.w + x0) * 3
            for _ in range(x0, x1):
                self.buf[i], self.buf[i + 1], self.buf[i + 2] = color
                i += 3

    def hline(self, x, y, w, color, t=1):
        self.box(x, y, w, t, color)

    def vline(self, x, y, h, color, t=1):
        self.box(x, y, t, h, color)

    def segment(self, x0, y0, x1, y1, color, t=1):
        dx, dy = abs(x1 - x0), -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            for a in range(t):
                for b in range(t):
                    self.pixel(x0 + a, y0 + b, color)
            if x0 == x1 and y0 == y1:
                return
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def triangle(self, pts, color):
        (x0, y0), (x1, y1), (x2, y2) = pts
        for yy in range(min(y0, y1, y2), max(y0, y1, y2) + 1):
            xs = []
            for (ax, ay), (bx, by) in (((x0, y0), (x1, y1)),
                                       ((x1, y1), (x2, y2)),
                                       ((x2, y2), (x0, y0))):
                if ay != by and min(ay, by) <= yy < max(ay, by):
                    xs.append(ax + (yy - ay) * (bx - ax) / (by - ay))
            if len(xs) >= 2:
                lo, hi = int(min(xs)), int(max(xs))
                self.box(lo, yy, hi - lo + 1, 1, color)


# ------------------------------------------------------------------ text
def measure(s, scale):
    return len(s) * 6 * scale - scale


def put_text(pg, x, y, s, scale, color, bold=False):
    cx = x
    for ch in s:
        rows = glyph_for(ch)
        for r in range(7):
            bits = rows[r]
            for c in range(5):
                if bits[c] == '1':
                    pg.box(cx + c * scale, y + r * scale, scale, scale, color)
                    if bold:
                        pg.box(cx + c * scale + 1, y + r * scale,
                               scale, scale, color)
        cx += 6 * scale
    return cx


def put_centred(pg, cx, y, s, scale, color, bold=False):
    put_text(pg, cx - measure(s, scale) // 2, y, s, scale, color, bold)


def flow(s, scale, max_w):
    """Greedy word wrap; returns a list of lines."""
    lines, cur = [], ''
    for word in s.split(' '):
        trial = (cur + ' ' + word).strip()
        if measure(trial, scale) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def put_para(pg, x, y, s, scale, max_w, color, gap=5):
    yy = y
    for line in flow(s, scale, max_w):
        put_text(pg, x, yy, line, scale, color)
        yy += 7 * scale + gap
    return yy


# ------------------------------------------------------------------ PNG
def png_chunk(kind, data):
    out = struct.pack('>I', len(data)) + kind + data
    return out + struct.pack('>I', zlib.crc32(kind + data) & 0xffffffff)


def save_png(pg, path):
    raw = bytearray()
    stride = pg.w * 3
    for y in range(pg.h):
        raw.append(0)  # filter: none
        raw += pg.buf[y * stride:(y + 1) * stride]
    data = b'\x89PNG\r\n\x1a\n'
    data += png_chunk(b'IHDR',
                      struct.pack('>IIBBBBB', pg.w, pg.h, 8, 2, 0, 0, 0))
    data += png_chunk(b'IDAT', zlib.compress(bytes(raw), 9))
    data += png_chunk(b'IEND', b'')
    with open(path, 'wb') as f:
        f.write(data)
    return len(data)


# ------------------------------------------------------------------ stories
# Every item below was reported on Sunday 6 December 2026; the README
# records the source and the exact timing of each report.
LEAD = ('THE GULF  -  LEAD STORY',
        'FIVE TANKERS ABLAZE IN THE STRAIT OF HORMUZ',
        "Iran's Revolutionary Guards said five oil tankers were hit by "
        "explosions and fire while moving crude through the strait. "
        "Britain's maritime agency separately confirmed tankers struck "
        "off the UAE coast. The claims could not be independently verified.")

GRID = [
    ('PAKISTAN',
     'EIGHT HOSTAGES KILLED IN ATTACK ON GOLD MINE',
     "Gunmen stormed Barrick's Reko Diq mine in Balochistan and seized "
     "about 30 workers. Eight hostages were killed, including one "
     "Australian and two South Africans. All seven attackers died."),
    ('CHINA',
     '26 KILLED IN EXPRESSWAY TUNNEL FIRE',
     "A truck caught fire in the Jikeng tunnel in Fujian province, "
     "trapping vehicles behind it in thick smoke. Twenty-six people "
     "died, most of them bus passengers."),
    ('UKRAINE',
     'MI6 CHIEF: 600,000 RUSSIAN TROOPS KILLED',
     "MI6 chief Blaise Metreweli said more than 600,000 Russian troops "
     "have been killed in Ukraine, with total Russian casualties above "
     "1.6 million. She called the front line 'entrenched and brutal'."),
    ('UNITED STATES',
     'TRUMP NAMES WALTZ PRESS SECRETARY',
     "President Trump named UN Ambassador Mike Waltz as his next White "
     "House press secretary, starting on 1 January. Waltz takes a post "
     "vacant since October."),
    ('SPORT',
     'WAKE FOREST STUNS MIAMI TO WIN ACC CROWN',
     "Wake Forest beat Miami 34-31 in Charlotte to win the ACC "
     "championship, the Demon Deacons' second title. Miami's failed "
     "fake field goal late in a 31-31 game sealed the upset."),
]

BRIEFS = [
    'Saudi defences shot down a Houthi missile and drone aimed at Riyadh.',
    'Gaza flooding raises health risks for families sheltering in tents.',
    'Japan weighs household support worth up to $18.8bn a year.',
]


# ------------------------------------------------------------------ layout
def draw_ship(pg, x, y, w, h):
    """Tanker at sea, funnel burning: pictogram for the lead story."""
    hull_top = y + int(h * 0.48)
    hull_bot = y + int(h * 0.74)
    pg.box(x + 10, hull_top, w - 46, hull_bot - hull_top, INK)
    pg.triangle([(x + w - 36, hull_top), (x + w - 8, hull_top),
                 (x + w - 36, hull_bot)], INK)
    pg.box(x + 26, y + int(h * 0.32), w - 92, int(h * 0.16), INK)
    pg.box(x + 34, y + int(h * 0.20), 14, int(h * 0.12), INK)
    # funnel and flame
    fx = x + w - 74
    pg.box(fx, y + int(h * 0.24), 16, int(h * 0.24), RED)
    pg.triangle([(fx, y + int(h * 0.24)), (fx + 16, y + int(h * 0.24)),
                 (fx + 8, y + 4)], RED)
    pg.triangle([(fx + 4, y + int(h * 0.24)), (fx + 12, y + int(h * 0.24)),
                 (fx + 8, y + int(h * 0.12))], GOLD)
    # sea
    for i, off in enumerate((0, 30, 60, 90, 120)):
        pg.segment(x + off, hull_bot + 12 + (i % 2) * 7,
                   x + off + 24, hull_bot + 12 + (i % 2) * 7, BLUE, 3)
    pg.hline(x, hull_bot + 30, w, BLUE, 2)


def draw_grid_story(pg, x, y, w, kicker, head, body):
    put_text(pg, x, y, kicker, 2, RED, bold=True)
    yy = put_para(pg, x, y + 22, head, 2, w, INK, gap=4)
    put_para(pg, x, yy + 3, body, 2, w, INK, gap=4)


def render():
    pg = Page(PAGE_W, PAGE_H, PAPER)

    # ---- nameplate ----
    put_text(pg, MARGIN, 24, 'THE WORLD IN ONE PAGE', 1, GREY)
    tag = 'PRICE: ONE DAY'
    put_text(pg, PAGE_W - MARGIN - measure(tag, 1), 24, tag, 1, GREY)
    pg.hline(MARGIN, 42, CONTENT_W, INK, 2)

    put_centred(pg, PAGE_W // 2, 56, 'THE WORLD TODAY', 8, INK, bold=True)
    pg.hline(MARGIN, 126, CONTENT_W, INK, 3)
    put_centred(pg, PAGE_W // 2, 138, 'SUNDAY 6 DECEMBER 2026', 3, RED,
                bold=True)
    put_centred(pg, PAGE_W // 2, 166,
                'Six stories from around the world - the day in full',
                2, GREY)
    pg.hline(MARGIN, 194, CONTENT_W, INK, 2)

    # ---- lead story ----
    kicker, head, body = LEAD
    put_text(pg, MARGIN, 210, kicker, 2, RED, bold=True)
    yy = put_para(pg, MARGIN, 234, head, 3, 640, INK, gap=5)
    put_para(pg, MARGIN, yy + 6, body, 2, 640, INK, gap=5)
    draw_ship(pg, MARGIN + 672, 216, 280, 168)
    pg.hline(MARGIN, 398, CONTENT_W, INK, 2)

    # ---- grid: two columns, two rows (four stories) ----
    col_w = (CONTENT_W - 24) // 2
    gx, gy, row_h = MARGIN, 414, 165
    slots = [(gx, gy), (gx + col_w + 24, gy),
             (gx, gy + row_h), (gx + col_w + 24, gy + row_h)]
    for (k, h, b), (sx, sy) in zip(GRID[:4], slots):
        draw_grid_story(pg, sx, sy, col_w, k, h, b)
    pg.vline(gx + col_w + 11, gy, 2 * row_h, RULE, 1)
    pg.hline(MARGIN, gy + 2 * row_h + 6, CONTENT_W, INK, 2)

    # ---- sport: full width ----
    sy = gy + 2 * row_h + 20
    k, h, b = GRID[4]
    put_text(pg, MARGIN, sy, k, 2, RED, bold=True)
    yy = put_para(pg, MARGIN, sy + 22, h, 2, CONTENT_W, INK, gap=4)
    put_para(pg, MARGIN, yy + 3, b, 2, CONTENT_W, INK, gap=4)
    pg.hline(MARGIN, sy + 108, CONTENT_W, INK, 2)

    # ---- also today ----
    ay = sy + 122
    put_text(pg, MARGIN, ay, 'ALSO TODAY', 2, RED, bold=True)
    ay += 26
    for item in BRIEFS:
        put_text(pg, MARGIN, ay, '*', 2, RED, bold=True)
        put_para(pg, MARGIN + 20, ay, item, 2, CONTENT_W - 20, INK, gap=4)
        ay += 22

    # ---- footer ----
    pg.hline(MARGIN, 986, CONTENT_W, GREY, 1)
    put_centred(pg, PAGE_W // 2, 996,
                'Sources: AP, Reuters, AFP, CNN, WSJ, Al Jazeera, UKMTO, '
                'Xinhua - 6 December 2026', 1, GREY)
    return pg


def main():
    if len(sys.argv) > 1:
        out = sys.argv[1]
    else:
        out = os.path.join(os.environ.get('MAKEFUN_OUTPUT_DIR', '/output'),
                           'entry.png')
    parent = os.path.dirname(out)
    if parent:
        os.makedirs(parent, exist_ok=True)
    size = save_png(render(), out)
    print('wrote %s (%d bytes)' % (out, size))


if __name__ == '__main__':
    main()
