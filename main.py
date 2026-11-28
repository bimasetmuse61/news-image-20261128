#!/usr/bin/env python3
"""news-image-20261128: front page of the world's news, Saturday 28 November 2026.

Renders a 1024x1024 newspaper front page as a PNG with nothing but the
Python standard library: a hand-built 5x7 bitmap font, a small raster
drawing layer, and a PNG encoder written from scratch. No network access,
no files read, no clock, no randomness: running it twice writes the exact
same bytes both times.

Stories (all first reported on 28 November 2026):
  lead   Blast at an explosives depot beside a school in Kunar, Afghanistan
         kills seven students and injures nearly 100.
  Taiwan Taiwan votes in local elections and on restarting nuclear power as
         China sends 33 warplanes around the island.
  Ukraine Russia claims a record 1,246 Ukrainian drones downed overnight;
         Kyiv offers a Black Sea ceasefire.
  Myanmar Military airstrike on a village school kills at least 30 people,
         including children.
  Kenya  Doomsday cult leader Paul Mackenzie found guilty of the
         manslaughter of 123 followers.
  Australia Labor loses Victoria after 12 years; Jess Wilson to become the
         state's first elected female premier.
  Gulf   Saudi defences destroy a Houthi cruise missile aimed at Riyadh;
         US forces disable a ship the US says tried to breach the Iran
         blockade.
"""
import math
import os
import struct
import zlib

W, H = 1024, 1024
PAPER = (248, 242, 228)   # newsprint cream
INK = (20, 20, 20)       # near-black ink
RED = (176, 32, 32)       # headline red
BLUE = (28, 68, 140)      # steel blue
SKY = (178, 208, 228)     # pale sky
ORANGE = (214, 110, 30)   # flame orange
GREEN = (46, 110, 62)
GOLD = (255, 204, 0)
BODY_GREY = (70, 70, 68)



# ---------------------------------------------------------------- font: 5x7
# Each glyph is seven rows of five cells; '#' is ink, ' ' is blank.
FONT = {
    'A': (' ### ','#   #','#   #','#####','#   #','#   #','#   #'),
    'B': ('#### ','#   #','#   #','#### ','#   #','#   #','#### '),
    'C': (' ####','#    ','#    ','#    ','#    ','#    ',' ####'),
    'D': ('#### ','#   #','#   #','#   #','#   #','#   #','#### '),
    'E': ('#####','#    ','#    ','#### ','#    ','#    ','#####'),
    'F': ('#####','#    ','#    ','#### ','#    ','#    ','#    '),
    'G': (' ####','#    ','#    ','# ###','#   #','#   #',' ### '),
    'H': ('#   #','#   #','#   #','#####','#   #','#   #','#   #'),
    'I': ('#####','  #  ','  #  ','  #  ','  #  ','  #  ','#####'),
    'J': ('  ###','   # ','   # ','   # ','   # ','#  # ',' ##  '),
    'K': ('#   #','#  # ','# #  ','##   ','# #  ','#  # ','#   #'),
    'L': ('#    ','#    ','#    ','#    ','#    ','#    ','#####'),
    'M': ('#   #','## ##','# # #','# # #','#   #','#   #','#   #'),
    'N': ('#   #','##  #','# # #','#  ##','#   #','#   #','#   #'),
    'O': (' ### ','#   #','#   #','#   #','#   #','#   #',' ### '),
    'P': ('#### ','#   #','#   #','#### ','#    ','#    ','#    '),
    'Q': (' ### ','#   #','#   #','#   #','# # #','#  # ',' ## #'),
    'R': ('#### ','#   #','#   #','#### ','# #  ','#  # ','#   #'),
    'S': (' ####','#    ','#    ',' ### ','    #','    #','#### '),
    'T': ('#####','  #  ','  #  ','  #  ','  #  ','  #  ','  #  '),
    'U': ('#   #','#   #','#   #','#   #','#   #','#   #',' ### '),
    'V': ('#   #','#   #','#   #','#   #','#   #',' # # ','  #  '),
    'W': ('#   #','#   #','#   #','# # #','# # #','## ##','#   #'),
    'X': ('#   #','#   #',' # # ','  #  ',' # # ','#   #','#   #'),
    'Y': ('#   #','#   #',' # # ','  #  ','  #  ','  #  ','  #  '),
    'Z': ('#####','    #','   # ','  #  ',' #   ','#    ','#####'),
    '0': (' ### ','#  ##','# # #','##  #','#   #','#   #',' ### '),
    '1': ('  #  ',' ##  ','  #  ','  #  ','  #  ','  #  ',' ### '),
    '2': (' ### ','#   #','    #','   # ','  #  ',' #   ','#####'),
    '3': ('#### ','    #','    #',' ### ','    #','    #','#### '),
    '4': ('   # ','  ## ',' # # ','#  # ','#####','   # ','   # '),
    '5': ('#####','#    ','#### ','    #','    #','#   #',' ### '),
    '6': (' ### ','#    ','#    ','#### ','#   #','#   #',' ### '),
    '7': ('#####','    #','   # ','  #  ','  #  ','  #  ','  #  '),
    '8': (' ### ','#   #','#   #',' ### ','#   #','#   #',' ### '),
    '9': (' ### ','#   #','#   #',' ####','    #','    #',' ### '),
    '.': ('     ','     ','     ','     ','     ',' ##  ',' ##  '),
    ',': ('     ','     ','     ','     ',' ##  ',' ##  ',' #   '),
    ':': ('     ',' ##  ',' ##  ','     ',' ##  ',' ##  ','     '),
    ';': ('     ',' ##  ',' ##  ','     ',' ##  ',' ##  ',' #   '),
    '!': ('  #  ','  #  ','  #  ','  #  ','  #  ','     ','  #  '),
    '?': (' ### ','#   #','    #','   # ','  #  ','     ','  #  '),
    '-': ('     ','     ','     ',' ### ','     ','     ','     '),
    '/': ('    #','    #','   # ','  #  ',' #   ','#    ','#    '),
    '(': ('   ##','  #  ',' #   ',' #   ',' #   ','  #  ','   ##'),
    ')': ('##   ','  #  ','   # ','   # ','   # ','  #  ','##   '),
    "'": ('  #  ','  #  ','  #  ','     ','     ','     ','     '),
    '"': (' # # ',' # # ',' # # ','     ','     ','     ','     '),
    '%': ('##  #','## # ','  #  ',' #   ','#  ##','#  ##','     '),
    '$': ('  #  ',' ####','# #  ',' ### ','  # #','#### ','  #  '),
    '&': (' ##  ','#  # ','# #  ',' #   ','# # #','#  # ',' ## #'),
    '+': ('     ','  #  ','  #  ',' ### ','  #  ','  #  ','     '),
    '=': ('     ','     ',' ### ','     ',' ### ','     ','     '),
    '@': (' ### ','#   #','# ###','# # #','# ###','#    ',' ### '),
    '#': (' # # ',' # # ','#####',' # # ','#####',' # # ',' # # '),
    '*': ('     ',' # # ','  #  ',' ### ','  #  ',' # # ','     '),
    '_': ('     ','     ','     ','     ','     ','     ','#####'),
    ' ': ('     ','     ','     ','     ','     ','     ','     '),
}


def glyph_rows(ch):
    """The seven 5-char rows of a glyph, as a list of strings."""
    return list(FONT.get(ch, FONT[' ']))


def measure(text, scale):
    """Pixel width of text drawn at the given scale."""
    return len(text) * 6 * scale - scale


def wrap_words(text, max_chars):
    """Greedy word wrap into lines of at most max_chars characters."""
    lines, cur = [], ""
    for word in text.split(" "):
        trial = word if not cur else cur + " " + word
        if len(trial) <= max_chars:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


# ---------------------------------------------------------------- raster page
class Page:
    """A 1024x1024 RGB canvas stored as one flat bytearray."""

    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.buf = bytearray(w * h * 3)
        r, g, b = bg
        for i in range(0, len(self.buf), 3):
            self.buf[i], self.buf[i + 1], self.buf[i + 2] = r, g, b

    def dot(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.buf[i], self.buf[i + 1], self.buf[i + 2] = color

    def box(self, x, y, w, h, color):
        for yy in range(y, y + h):
            base = (yy * self.w + x) * 3
            for xx in range(w):
                j = base + xx * 3
                if 0 <= x + xx < self.w and 0 <= yy < self.h:
                    self.buf[j], self.buf[j + 1], self.buf[j + 2] = color

    def border(self, x, y, w, h, color, t=2):
        self.box(x, y, w, t, color)
        self.box(x, y + h - t, w, t, color)
        self.box(x, y, t, h, color)
        self.box(x + w - t, y, t, h, color)

    def hbar(self, x, y, w, color, t=1):
        self.box(x, y, w, t, color)

    def seg(self, x0, y0, x1, y1, color, t=1):
        """Bresenham line with square brush of side t."""
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.box(x0 - t // 2, y0 - t // 2, t, t, color)
            if x0 == x1 and y0 == y1:
                return
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def disc(self, cx, cy, r, color):
        for yy in range(cy - r, cy + r + 1):
            half = int((r * r - (yy - cy) ** 2) ** 0.5)
            for xx in range(cx - half, cx + half + 1):
                self.dot(xx, yy, color)

    def ring(self, cx, cy, r, color):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                d = (xx - cx) ** 2 + (yy - cy) ** 2
                if r * r - 2 * r <= d <= r * r:
                    self.dot(xx, yy, color)

    def tri(self, ax, ay, bx, by, cx, cy, color):
        """Fill a triangle by testing each pixel of its bounding box."""
        minx, maxx = min(ax, bx, cx), max(ax, bx, cx)
        miny, maxy = min(ay, by, cy), max(ay, by, cy)
        den = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy)
        if den == 0:
            return
        for yy in range(miny, maxy + 1):
            for xx in range(minx, maxx + 1):
                w0 = ((by - cy) * (xx - cx) + (cx - bx) * (yy - cy)) / den
                w1 = ((cy - ay) * (xx - cx) + (ax - cx) * (yy - cy)) / den
                w2 = 1 - w0 - w1
                if w0 >= 0 and w1 >= 0 and w2 >= 0:
                    self.dot(xx, yy, color)

    def burst(self, cx, cy, r, color):
        """A four-point starburst made of four triangles and a disc."""
        q = r // 3
        self.tri(cx, cy - r, cx + q, cy - q, cx - q, cy - q, color)
        self.tri(cx, cy + r, cx + q, cy + q, cx - q, cy + q, color)
        self.tri(cx - r, cy, cx - q, cy - q, cx - q, cy + q, color)
        self.tri(cx + r, cy, cx + q, cy - q, cx + q, cy + q, color)
        self.disc(cx, cy, q, color)

    def draw_glyph(self, x, y, ch, scale, color):
        for ry, row in enumerate(glyph_rows(ch)):
            for rx, cell in enumerate(row):
                if cell == '#':
                    self.box(x + rx * scale, y + ry * scale,
                             scale, scale, color)

    def draw_text(self, x, y, s, scale, color):
        for ch in s.upper():
            self.draw_glyph(x, y, ch, scale, color)
            x += 6 * scale
        return x

    def draw_text_centered(self, cx, y, s, scale, color):
        self.draw_text(cx - measure(s, scale) // 2, y, s, scale, color)

    def draw_para(self, x, y, s, scale, color, max_chars, leading=None):
        if leading is None:
            leading = 7 * scale + 4
        for line in wrap_words(s, max_chars):
            self.draw_text(x, y, line, scale, color)
            y += leading
        return y


# ---------------------------------------------------------------- PNG encoder
def encode_png(w, h, buf):
    scanlines = bytearray()
    stride = w * 3
    for y in range(h):
        scanlines.append(0)  # filter type: none
        scanlines += buf[y * stride:(y + 1) * stride]

    def make_chunk(tag, data):
        packed = struct.pack(">I", len(data)) + tag + data
        crc = zlib.crc32(tag + data) & 0xFFFFFFFF
        return packed + struct.pack(">I", crc)

    header = struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)
    payload = zlib.compress(bytes(scanlines), 9)
    return (b"\x89PNG\r\n\x1a\n"
            + make_chunk(b"IHDR", header)
            + make_chunk(b"IDAT", payload)
            + make_chunk(b"IEND", b""))


# ---------------------------------------------------------------- icons
def icon_taiwan(p, x, y, w, h):
    # A ballot box under a rising sun.
    p.box(x, y, w, h, RED)
    p.disc(x + w // 2, y + 30, 20, PAPER)
    for k in range(12):
        a = math.pi * 2 * k / 12
        p.seg(x + w // 2, y + 30,
              int(x + w // 2 + 30 * math.cos(a)),
              int(y + 30 + 30 * math.sin(a)), PAPER, 2)
    p.box(x + w // 2 - 46, y + 44, 92, 26, BLUE)
    p.hbar(x + w // 2 - 46, y + 44, 92, PAPER, 4)
    p.box(x + w // 2 - 12, y + 36, 24, 8, PAPER)
    p.seg(x + w // 2 - 30, y + 52, x + w // 2 - 18, y + 62, PAPER, 3)
    p.seg(x + w // 2 - 18, y + 62, x + w // 2 + 8, y + 44, PAPER, 3)


def icon_ukraine(p, x, y, w, h):
    # Drones crossing a night sky over wheat.
    p.box(x, y, w, h, (24, 32, 64))
    for sx, sy in ((x + 30, y + 16), (x + 120, y + 26), (x + 230, y + 12),
                   (x + 70, y + 34), (x + 180, y + 40)):
        p.burst(sx, sy, 3, PAPER)
    p.seg(x + 40, y + 52, x + 130, y + 30, PAPER, 3)
    p.box(x + 128, y + 22, 26, 12, PAPER)
    p.hbar(x + 116, y + 20, 16, PAPER, 2)
    p.hbar(x + 116, y + 34, 16, PAPER, 2)
    p.seg(x + 170, y + 62, x + 240, y + 44, GOLD, 3)
    p.box(x + 238, y + 38, 22, 10, GOLD)
    p.hbar(x + 228, y + 36, 14, GOLD, 2)
    p.hbar(x + 228, y + 48, 14, GOLD, 2)
    p.box(x, y + h - 16, w, 16, GOLD)
    for k in range(6):
        wx = x + 16 + k * 48
        p.seg(wx, y + h - 16, wx + 8, y + h - 2, (200, 160, 40), 2)


def icon_myanmar(p, x, y, w, h):
    # A schoolhouse under a blast starburst.
    p.box(x, y, w, h, (232, 222, 200))
    p.burst(x + w // 2, y + 20, 15, ORANGE)
    p.box(x + 60, y + 44, 166, 30, (150, 110, 84))
    p.tri(x + 46, y + 44, x + 143, y + 16, x + 240, y + 44, RED)
    p.box(x + 128, y + 58, 30, 16, INK)
    for k in range(3):
        p.box(x + 72 + k * 56, y + 52, 14, 12, SKY)
    p.hbar(x + 60, y + 74, 166, INK, 2)
    p.seg(x + 90, y + 78, x + 76, y + 62, INK, 2)
    p.seg(x + 200, y + 78, x + 214, y + 62, INK, 2)


def icon_kenya(p, x, y, w, h):
    # Scales of justice on green.
    p.box(x, y, w, h, GREEN)
    p.box(x + w // 2 - 3, y + 8, 6, 56, PAPER)
    p.hbar(x + w // 2 - 52, y + 12, 104, PAPER, 4)
    p.seg(x + w // 2 - 52, y + 12, x + w // 2 - 66, y + 40, PAPER, 3)
    p.seg(x + w // 2 - 52, y + 12, x + w // 2 - 38, y + 40, PAPER, 3)
    p.seg(x + w // 2 + 52, y + 12, x + w // 2 + 38, y + 40, PAPER, 3)
    p.seg(x + w // 2 + 52, y + 12, x + w // 2 + 66, y + 40, PAPER, 3)
    p.tri(x + w // 2 - 66, y + 40, x + w // 2 - 38, y + 40,
          x + w // 2 - 52, y + 52, GOLD)
    p.tri(x + w // 2 + 38, y + 40, x + w // 2 + 66, y + 40,
          x + w // 2 + 52, y + 52, GOLD)
    p.box(x + w // 2 - 26, y + 64, 52, 6, PAPER)


def icon_australia(p, x, y, w, h):
    # A ballot slip and a seven-point star on blue.
    p.box(x, y, w, h, BLUE)
    p.box(x + 24, y + 14, 120, 50, PAPER)
    p.seg(x + 34, y + 44, x + 44, y + 54, RED, 3)
    p.seg(x + 44, y + 54, x + 62, y + 26, RED, 3)
    p.hbar(x + 76, y + 26, 52, INK, 2)
    p.hbar(x + 76, y + 40, 52, INK, 2)
    p.hbar(x + 76, y + 52, 36, INK, 2)
    p.burst(x + w - 52, y + 46, 18, PAPER)
    p.burst(x + w - 52, y + 46, 8, RED)


def icon_gulf(p, x, y, w, h):
    # A missile intercepted over the sea; a ship below.
    p.box(x, y, w, h, SKY)
    p.seg(x + 30, y + 46, x + 150, y + 20, INK, 4)
    p.tri(x + 150, y + 20, x + 130, y + 12, x + 130, y + 28, INK)
    p.seg(x + 30, y + 46, x + 22, y + 58, INK, 3)
    p.burst(x + 190, y + 16, 14, ORANGE)
    p.burst(x + 190, y + 16, 7, RED)
    p.seg(x + 190, y + 30, x + 214, y + 52, ORANGE, 3)
    p.box(x, y + h - 18, w, 18, BLUE)
    p.box(x + 90, y + h - 34, 110, 16, (90, 90, 88))
    p.box(x + 120, y + h - 48, 40, 14, (90, 90, 88))
    p.seg(x + 126, y + h - 48, x + 126, y + h - 62, INK, 2)


def draw_lead_art(p, x, y, w, h):
    # A school beside a depot blast: classroom, smoke, flame, debris.
    p.box(x, y, w, h, SKY)
    p.border(x, y, w, h, INK, 2)
    # Ground and schoolhouse.
    p.box(x, y + h - 40, w, 40, (150, 138, 116))
    p.box(x + 20, y + h - 108, 150, 68, (214, 196, 160))
    p.tri(x + 10, y + h - 108, x + 95, y + h - 148,
          x + 180, y + h - 108, RED)
    p.box(x + 82, y + h - 66, 28, 26, INK)
    for k in range(3):
        p.box(x + 34 + k * 48, y + h - 96, 20, 16, SKY)
    # Depot crates behind the school.
    p.box(x + 200, y + h - 74, 60, 34, (120, 100, 70))
    p.box(x + 262, y + h - 64, 46, 24, (140, 118, 84))
    p.seg(x + 200, y + h - 74, x + 260, y + h - 40, INK, 2)
    p.seg(x + 260, y + h - 74, x + 200, y + h - 40, INK, 2)
    # Blast starburst and flame above the depot.
    p.burst(x + 250, y + 46, 26, ORANGE)
    p.burst(x + 250, y + 46, 13, RED)
    p.tri(x + 212, y + h - 74, x + 226, y + h - 116,
          x + 240, y + h - 74, ORANGE)
    p.tri(x + 244, y + h - 64, x + 254, y + h - 96,
          x + 264, y + h - 64, RED)
    # Smoke puffs drifting left.
    for sx, sy, sr in ((x + 200, y + 30, 13), (x + 178, y + 18, 16),
                       (x + 150, y + 32, 12), (x + 128, y + 18, 14)):
        p.disc(sx, sy, sr, (220, 220, 214))
        p.disc(sx, sy, sr - 4, (200, 200, 194))
    # Debris lines.
    p.seg(x + 40, y + h - 150, x + 60, y + h - 166, INK, 2)
    p.seg(x + 300, y + 90, x + 316, y + 74, INK, 2)
    p.draw_text(x + 16, y + 12, "KUNAR", 2, INK)


# ---------------------------------------------------------------- layout
PANELS = [
    ("TAIWAN", "TAIWAN VOTES AS CHINA SENDS WARPLANES",
     "LOCAL POLLS AND A NUCLEAR VOTE AS 33 JETS CIRCLE THE ISLAND.",
     icon_taiwan),
    ("UKRAINE", "RUSSIA CLAIMS RECORD 1,246 DRONES DOWNED",
     "KYIV OFFERS A BLACK SEA CEASEFIRE TO LET GRAIN SHIPS SAIL.",
     icon_ukraine),
    ("MYANMAR", "AIRSTRIKE ON SCHOOL KILLS AT LEAST 30",
     "CHILDREN AMONG THE DEAD IN A REBEL-HELD VILLAGE.",
     icon_myanmar),
    ("KENYA", "CULT LEADER GUILTY OVER 123 DEATHS",
     "PAUL MACKENZIE TOLD FOLLOWERS TO FAST TO DEATH.",
     icon_kenya),
    ("AUSTRALIA", "LABOR LOSES VICTORIA AFTER 12 YEARS",
     "JESS WILSON TO BE FIRST ELECTED WOMAN PREMIER.",
     icon_australia),
    ("GULF", "MISSILE DOWNED OVER RIYADH; US HALTS SHIP",
     "HOUTHI CRUISE MISSILE STOPPED; US DISABLES SHIP IN IRAN BLOCKADE.",
     icon_gulf),
]


def draw_panel(p, x, y, w, h, kicker, headline, body, icon):
    p.border(x, y, w, h, INK, 2)
    icon(p, x + 10, y + 10, w - 20, 78)
    p.draw_text(x + 12, y + 98, kicker, 2, RED)
    chars = (w - 24) // 12
    p.draw_para(x + 12, y + 120, headline, 2, INK, chars,
                leading=7 * 2 + 5)
    n_head = len(wrap_words(headline, chars))
    p.draw_para(x + 12, y + 120 + n_head * (7 * 2 + 5) + 4, body, 2,
                BODY_GREY, chars, leading=7 * 2 + 5)


def build():
    p = Page(W, H, PAPER)
    p.border(4, 4, W - 8, H - 8, INK, 4)

    # Masthead.
    p.draw_text_centered(W // 2, 26, "THE WORLD TODAY", 7, INK)
    p.hbar(24, 104, W - 48, INK, 3)
    p.hbar(24, 110, W - 48, INK, 1)
    p.draw_text(28, 122, "WORLD EDITION", 2, INK)
    p.draw_text_centered(W // 2, 122, "SATURDAY, 28 NOVEMBER 2026", 3, RED)
    right = "ONE DAY'S NEWS"
    p.draw_text(W - 28 - measure(right, 2), 122, right, 2, INK)
    p.hbar(24, 152, W - 48, INK, 3)

    # Lead story.
    lx, ly = 28, 168
    p.draw_text(lx, ly, "AFGHANISTAN", 2, RED)
    p.draw_para(lx, ly + 26, "BLAST BESIDE SCHOOL KILLS SEVEN STUDENTS", 4,
                INK, 25, leading=7 * 4 + 8)
    p.draw_para(lx, ly + 26 + 2 * (7 * 4 + 8) + 6,
                "NEARLY 100 HURT AS EXPLOSIVES DEPOT BLOWS UP IN KUNAR",
                2, INK, 48, leading=7 * 2 + 5)
    p.draw_para(lx, ly + 26 + 2 * (7 * 4 + 8) + 6 + 2 * (7 * 2 + 5) + 10,
                "AN EXPLOSIVES DEPOT BESIDE A SCHOOL IN ASADABAD BLEW UP ON "
                "SATURDAY MORNING. SEVEN STUDENTS WERE KILLED AND UP TO 99 "
                "PEOPLE WERE HURT, OFFICIALS SAID.",
                2, BODY_GREY, 48, leading=7 * 2 + 5)
    draw_lead_art(p, 668, 168, 328, 258)

    p.hbar(24, 442, W - 48, INK, 3)

    # Six panels, two rows of three.
    pw, ph = 306, 226
    xs = (24, 359, 694)
    ys = (458, 700)
    for i, (kicker, headline, body, icon) in enumerate(PANELS):
        draw_panel(p, xs[i % 3], ys[i // 3], pw, ph,
                   kicker, headline, body, icon)

    # Ticker.
    p.box(24, 940, W - 48, 60, INK)
    p.draw_text(36, 950, "GERMANY PASSES RECORD 556 BN EURO BUDGET * "
                "NETANYAHU OFFERS UNITY DEAL", 2, PAPER)
    p.draw_text(36, 972, "MARKETS REBOUND: S AND P UP 1.6 PCT * SPAIN VOTES "
                "SUNDAY * PERU CRASH KILLS 8", 2, PAPER)
    return p


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    data = encode_png(W, H, build().buf)
    path = os.path.join(out_dir, "entry.png")
    with open(path, "wb") as f:
        f.write(data)
    print(f"wrote {path}: {len(data)} bytes, {W}x{H}")


if __name__ == "__main__":
    main()
