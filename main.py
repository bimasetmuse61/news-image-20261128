#!/usr/bin/env python3
"""news-image-20261128: front page of the world's news, Saturday 28 November 2026.

Draws a 1024x1024 newspaper front page as a PNG using only the Python
standard library: a hand-built 5x7 bitmap font, simple shape drawing, and a
zlib-based PNG encoder written here. No network, no files read, no time or
randomness: two runs write byte-identical output.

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
GREY = (120, 120, 116)
ORANGE = (214, 110, 30)   # flame orange
GREEN = (46, 110, 62)
GOLD = (255, 204, 0)

# ---------------------------------------------------------------- font: 5x7
# Each glyph is 7 rows of 5 cells; '#' is ink, '.' is blank.
FONT = {
    'A': (" ### ", "#   #", "#   #", "#####", "#   #", "#   #", "#   #"),
    'B': ("#### ", "#   #", "#   #", "#### ", "#   #", "#   #", "#### "),
    'C': (" ####", "#    ", "#    ", "#    ", "#    ", "#    ", " ####"),
    'D': ("#### ", "#   #", "#   #", "#   #", "#   #", "#   #", "#### "),
    'E': ("#####", "#    ", "#    ", "#### ", "#    ", "#    ", "#####"),
    'F': ("#####", "#    ", "#    ", "#### ", "#    ", "#    ", "#    "),
    'G': (" ####", "#    ", "#    ", "# ###", "#   #", "#   #", " ### "),
    'H': ("#   #", "#   #", "#   #", "#####", "#   #", "#   #", "#   #"),
    'I': ("#####", "  #  ", "  #  ", "  #  ", "  #  ", "  #  ", "#####"),
    'J': ("  ###", "   # ", "   # ", "   # ", "   # ", "#  # ", " ##  "),
    'K': ("#   #", "#  # ", "# #  ", "##   ", "# #  ", "#  # ", "#   #"),
    'L': ("#    ", "#    ", "#    ", "#    ", "#    ", "#    ", "#####"),
    'M': ("#   #", "## ##", "# # #", "# # #", "#   #", "#   #", "#   #"),
    'N': ("#   #", "##  #", "# # #", "#  ##", "#   #", "#   #", "#   #"),
    'O': (" ### ", "#   #", "#   #", "#   #", "#   #", "#   #", " ### "),
    'P': ("#### ", "#   #", "#   #", "#### ", "#    ", "#    ", "#    "),
    'Q': (" ### ", "#   #", "#   #", "#   #", "# # #", "#  # ", " ## #"),
    'R': ("#### ", "#   #", "#   #", "#### ", "# #  ", "#  # ", "#   #"),
    'S': (" ####", "#    ", "#    ", " ### ", "    #", "    #", "#### "),
    'T': ("#####", "  #  ", "  #  ", "  #  ", "  #  ", "  #  ", "  #  "),
    'U': ("#   #", "#   #", "#   #", "#   #", "#   #", "#   #", " ### "),
    'V': ("#   #", "#   #", "#   #", "#   #", "#   #", " # # ", "  #  "),
    'W': ("#   #", "#   #", "#   #", "# # #", "# # #", "## ##", "#   #"),
    'X': ("#   #", "#   #", " # # ", "  #  ", " # # ", "#   #", "#   #"),
    'Y': ("#   #", "#   #", " # # ", "  #  ", "  #  ", "  #  ", "  #  "),
    'Z': ("#####", "    #", "   # ", "  #  ", " #   ", "#    ", "#####"),
    '0': (" ### ", "#  ##", "# # #", "##  #", "#   #", "#   #", " ### "),
    '1': ("  #  ", " ##  ", "  #  ", "  #  ", "  #  ", "  #  ", " ### "),
    '2': (" ### ", "#   #", "    #", "   # ", "  #  ", " #   ", "#####"),
    '3': ("#### ", "    #", "    #", " ### ", "    #", "    #", "#### "),
    '4': ("   # ", "  ## ", " # # ", "#  # ", "#####", "   # ", "   # "),
    '5': ("#####", "#    ", "#### ", "    #", "    #", "#   #", " ### "),
    '6': (" ### ", "#    ", "#    ", "#### ", "#   #", "#   #", " ### "),
    '7': ("#####", "    #", "   # ", "  #  ", "  #  ", "  #  ", "  #  "),
    '8': (" ### ", "#   #", "#   #", " ### ", "#   #", "#   #", " ### "),
    '9': (" ### ", "#   #", "#   #", " ####", "    #", "    #", " ### "),
    '.': ("     ", "     ", "     ", "     ", " ##  ", " ##  ", "     "),
    ',': ("     ", "     ", "     ", "     ", " ##  ", " ##  ", " #   "),
    ':': ("     ", " ##  ", " ##  ", "     ", " ##  ", " ##  ", "     "),
    ';': ("     ", " ##  ", " ##  ", "     ", " ##  ", " ##  ", " #   "),
    '!': ("  #  ", "  #  ", "  #  ", "  #  ", "  #  ", "     ", "  #  "),
    '?': (" ### ", "#   #", "    #", "   # ", "  #  ", "     ", "  #  "),
    '-': ("     ", "     ", "     ", " ### ", "     ", "     ", "     "),
    '/': ("    #", "    #", "   # ", "  #  ", " #   ", "#    ", "#    "),
    '(': ("   ##", "  #  ", " #   ", " #   ", " #   ", "  #  ", "   ##"),
    ')': ("##   ", "  #  ", "   # ", "   # ", "   # ", "  #  ", "##   "),
    "'": ("  #  ", "  #  ", "  #  ", "     ", "     ", "     ", "     "),
    '"': (" # # ", " # # ", " # # ", "     ", "     ", "     ", "     "),
    '%': ("##  #", "## # ", "  #  ", " #   ", "#  ##", "#  ##", "     "),
    '$': ("  #  ", " ####", "# #  ", " ### ", "  # #", "#### ", "  #  "),
    '&': (" ##  ", "#  # ", "# #  ", " #   ", "# # #", "#  # ", " ## #"),
    '+': ("     ", "  #  ", "  #  ", " ### ", "  #  ", "  #  ", "     "),
    '=': ("     ", "     ", " ### ", "     ", " ### ", "     ", "     "),
    '@': (" ### ", "#   #", "# ###", "# # #", "# ###", "#    ", " ### "),
    '#': (" # # ", " # # ", "#####", " # # ", "#####", " # # ", " # # "),
    '*': ("     ", " # # ", "  #  ", " ### ", "  #  ", " # # ", "     "),
    '_': ("     ", "     ", "     ", "     ", "     ", "     ", "#####"),
    ' ': ("     ", "     ", "     ", "     ", "     ", "     ", "     "),
}


def text_width(text, scale):
    return len(text) * 6 * scale - scale


def wrap(text, max_chars):
    """Greedy word wrap; returns a list of lines, each <= max_chars."""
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


# ---------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(w * h * 3)
        self.fill(bg)

    def fill(self, color):
        r, g, b = color
        for i in range(0, len(self.px), 3):
            self.px[i], self.px[i + 1], self.px[i + 2] = r, g, b

    def set(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i], self.px[i + 1], self.px[i + 2] = color

    def rect(self, x, y, w, h, color):
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                self.set(xx, yy, color)

    def frame(self, x, y, w, h, color, t=2):
        self.rect(x, y, w, t, color)
        self.rect(x, y + h - t, w, t, color)
        self.rect(x, y, t, h, color)
        self.rect(x + w - t, y, t, h, color)

    def hline(self, x, y, w, color, t=1):
        self.rect(x, y, w, t, color)

    def vline(self, x, y, h, color, t=1):
        self.rect(x, y, t, h, color)

    def line(self, x0, y0, x1, y1, color, t=1):
        dx, dy = abs(x1 - x0), abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx - dy
        while True:
            self.rect(x0 - t // 2, y0 - t // 2, t, t, color)
            if x0 == x1 and y0 == y1:
                return
            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                x0 += sx
            if e2 < dx:
                err += dx
                y0 += sy

    def circle(self, cx, cy, r, color, filled=True):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                d = (xx - cx) ** 2 + (yy - cy) ** 2
                if filled:
                    if d <= r * r:
                        self.set(xx, yy, color)
                else:
                    if r * r - 2 * r <= d <= r * r:
                        self.set(xx, yy, color)

    def triangle(self, x0, y0, x1, y1, x2, y2, color):
        # Scanline fill of a triangle.
        xs = sorted([(x0, y0), (x1, y1), (x2, y2)], key=lambda p: p[1])
        (ax, ay), (bx, by), (cx, cy) = xs
        if ay == cy:
            return

        def interp(xa, ya, xb, yb, y):
            return xa if yb == ya else xa + (xb - xa) * (y - ya) / (yb - ya)

        for y in range(ay, cy + 1):
            if y < by:
                xa = interp(ax, ay, bx, by, y)
                xb = interp(ax, ay, cx, cy, y)
            else:
                xa = interp(bx, by, cx, cy, y)
                xb = interp(ax, ay, cx, cy, y)
            lo, hi = sorted((int(xa), int(xb)))
            for xx in range(lo, hi + 1):
                self.set(xx, y, color)

    def star(self, cx, cy, r, color):
        # Four-point starburst: two crossed diamonds.
        self.triangle(cx, cy - r, cx + r // 3, cy - r // 3,
                      cx - r // 3, cy - r // 3, color)
        self.triangle(cx, cy + r, cx + r // 3, cy + r // 3,
                      cx - r // 3, cy + r // 3, color)
        self.triangle(cx - r, cy, cx - r // 3, cy - r // 3,
                      cx - r // 3, cy + r // 3, color)
        self.triangle(cx + r, cy, cx + r // 3, cy - r // 3,
                      cx + r // 3, cy + r // 3, color)
        self.circle(cx, cy, r // 3, color)

    def glyph(self, x, y, ch, scale, color):
        rows = FONT.get(ch, FONT[' '])
        for ry, row in enumerate(rows):
            for rx, cell in enumerate(row):
                if cell == '#':
                    self.rect(x + rx * scale, y + ry * scale, scale, scale,
                              color)

    def text(self, x, y, s, scale, color):
        s = s.upper()
        for ch in s:
            self.glyph(x, y, ch, scale, color)
            x += 6 * scale
        return x

    def text_center(self, cx, y, s, scale, color):
        self.text(cx - text_width(s, scale) // 2, y, s, scale, color)

    def para(self, x, y, s, scale, color, max_chars, leading=None):
        if leading is None:
            leading = 7 * scale + 4
        for line in wrap(s, max_chars):
            self.text(x, y, line, scale, color)
            y += leading
        return y


# ---------------------------------------------------------------- PNG encoder
def png_bytes(w, h, px):
    raw = bytearray()
    stride = w * 3
    for y in range(h):
        raw.append(0)  # filter: none
        raw += px[y * stride:(y + 1) * stride]

    def chunk(tag, data):
        out = struct.pack(">I", len(data)) + tag + data
        return out + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + chunk(b"IEND", b""))


# ---------------------------------------------------------------- icons
def icon_taiwan(c, x, y, w, h):
    # A ballot box under a rising sun.
    c.rect(x, y, w, h, RED)
    c.circle(x + w // 2, y + 30, 20, PAPER)
    for k in range(12):
        a = math.pi * 2 * k / 12
        c.line(x + w // 2, y + 30,
               int(x + w // 2 + 30 * math.cos(a)),
               int(y + 30 + 30 * math.sin(a)), PAPER, 2)
    c.rect(x + w // 2 - 46, y + 44, 92, 26, BLUE)
    c.rect(x + w // 2 - 46, y + 44, 92, 4, PAPER)
    c.rect(x + w // 2 - 12, y + 36, 24, 8, PAPER)
    c.line(x + w // 2 - 30, y + 52, x + w // 2 - 18, y + 62, PAPER, 3)
    c.line(x + w // 2 - 18, y + 62, x + w // 2 + 8, y + 44, PAPER, 3)


def icon_ukraine(c, x, y, w, h):
    # Drones crossing a night sky over wheat.
    c.rect(x, y, w, h, (24, 32, 64))
    for sx, sy in ((x + 30, y + 16), (x + 120, y + 26), (x + 230, y + 12),
                   (x + 70, y + 34), (x + 180, y + 40)):
        c.star(sx, sy, 3, PAPER)
    c.line(x + 40, y + 52, x + 130, y + 30, PAPER, 3)
    c.rect(x + 128, y + 22, 26, 12, PAPER)
    c.hline(x + 116, y + 20, 16, PAPER, 2)
    c.hline(x + 116, y + 34, 16, PAPER, 2)
    c.line(x + 170, y + 62, x + 240, y + 44, GOLD, 3)
    c.rect(x + 238, y + 38, 22, 10, GOLD)
    c.hline(x + 228, y + 36, 14, GOLD, 2)
    c.hline(x + 228, y + 48, 14, GOLD, 2)
    c.rect(x, y + h - 16, w, 16, GOLD)
    for k in range(6):
        wx = x + 16 + k * 48
        c.line(wx, y + h - 16, wx + 8, y + h - 2, (200, 160, 40), 2)


def icon_myanmar(c, x, y, w, h):
    # A schoolhouse under a blast starburst.
    c.rect(x, y, w, h, (232, 222, 200))
    c.star(x + w // 2, y + 20, 15, ORANGE)
    c.rect(x + 60, y + 44, 166, 30, (150, 110, 84))
    c.triangle(x + 46, y + 44, x + 143, y + 16, x + 240, y + 44, RED)
    c.rect(x + 128, y + 58, 30, 16, INK)
    for k in range(3):
        c.rect(x + 72 + k * 56, y + 52, 14, 12, SKY)
    c.line(x + 60, y + 74, x + 226, y + 74, INK, 2)
    c.line(x + 90, y + 78, x + 76, y + 62, INK, 2)
    c.line(x + 200, y + 78, x + 214, y + 62, INK, 2)


def icon_kenya(c, x, y, w, h):
    # Scales of justice on green.
    c.rect(x, y, w, h, GREEN)
    c.rect(x + w // 2 - 3, y + 8, 6, 56, PAPER)
    c.hline(x + w // 2 - 52, y + 12, 104, PAPER, 4)
    c.line(x + w // 2 - 52, y + 12, x + w // 2 - 66, y + 40, PAPER, 3)
    c.line(x + w // 2 - 52, y + 12, x + w // 2 - 38, y + 40, PAPER, 3)
    c.line(x + w // 2 + 52, y + 12, x + w // 2 + 38, y + 40, PAPER, 3)
    c.line(x + w // 2 + 52, y + 12, x + w // 2 + 66, y + 40, PAPER, 3)
    c.triangle(x + w // 2 - 66, y + 40, x + w // 2 - 38, y + 40,
               x + w // 2 - 52, y + 52, GOLD)
    c.triangle(x + w // 2 + 38, y + 40, x + w // 2 + 66, y + 40,
               x + w // 2 + 52, y + 52, GOLD)
    c.rect(x + w // 2 - 26, y + 64, 52, 6, PAPER)


def icon_australia(c, x, y, w, h):
    # A ballot slip and a seven-point star on blue.
    c.rect(x, y, w, h, BLUE)
    c.rect(x + 24, y + 14, 120, 50, PAPER)
    c.line(x + 34, y + 44, x + 44, y + 54, RED, 3)
    c.line(x + 44, y + 54, x + 62, y + 26, RED, 3)
    c.hline(x + 76, y + 26, 52, INK, 2)
    c.hline(x + 76, y + 40, 52, INK, 2)
    c.hline(x + 76, y + 52, 36, INK, 2)
    c.star(x + w - 52, y + 46, 18, PAPER)
    c.star(x + w - 52, y + 46, 8, RED)


def icon_gulf(c, x, y, w, h):
    # A missile intercepted over the sea; a ship below.
    c.rect(x, y, w, h, SKY)
    c.line(x + 30, y + 46, x + 150, y + 20, INK, 4)
    c.triangle(x + 150, y + 20, x + 130, y + 12, x + 130, y + 28, INK)
    c.line(x + 30, y + 46, x + 22, y + 58, INK, 3)
    c.star(x + 190, y + 16, 14, ORANGE)
    c.star(x + 190, y + 16, 7, RED)
    c.line(x + 190, y + 30, x + 214, y + 52, ORANGE, 3)
    c.rect(x, y + h - 18, w, 18, BLUE)
    c.rect(x + 90, y + h - 34, 110, 16, (90, 90, 88))
    c.rect(x + 120, y + h - 48, 40, 14, (90, 90, 88))
    c.line(x + 126, y + h - 48, x + 126, y + h - 62, INK, 2)


def draw_lead_art(c, x, y, w, h):
    # A school beside a depot blast: classroom, smoke, flame, debris.
    c.rect(x, y, w, h, SKY)
    c.frame(x, y, w, h, INK, 2)
    # Ground and schoolhouse.
    c.rect(x, y + h - 40, w, 40, (150, 138, 116))
    c.rect(x + 20, y + h - 108, 150, 68, (214, 196, 160))
    c.triangle(x + 10, y + h - 108, x + 95, y + h - 148,
               x + 180, y + h - 108, RED)
    c.rect(x + 82, y + h - 66, 28, 26, INK)
    for k in range(3):
        c.rect(x + 34 + k * 48, y + h - 96, 20, 16, SKY)
    # Depot crates behind the school.
    c.rect(x + 200, y + h - 74, 60, 34, (120, 100, 70))
    c.rect(x + 262, y + h - 64, 46, 24, (140, 118, 84))
    c.line(x + 200, y + h - 74, x + 260, y + h - 40, INK, 2)
    c.line(x + 260, y + h - 74, x + 200, y + h - 40, INK, 2)
    # Blast starburst and flame above the depot.
    c.star(x + 250, y + 46, 26, ORANGE)
    c.star(x + 250, y + 46, 13, RED)
    c.triangle(x + 212, y + h - 74, x + 226, y + h - 116,
               x + 240, y + h - 74, ORANGE)
    c.triangle(x + 244, y + h - 64, x + 254, y + h - 96,
               x + 264, y + h - 64, RED)
    # Smoke puffs drifting left.
    for sx, sy, sr in ((x + 200, y + 30, 13), (x + 178, y + 18, 16),
                       (x + 150, y + 32, 12), (x + 128, y + 18, 14)):
        c.circle(sx, sy, sr, (220, 220, 214))
        c.circle(sx, sy, sr - 4, (200, 200, 194))
    # Debris lines.
    c.line(x + 40, y + h - 150, x + 60, y + h - 166, INK, 2)
    c.line(x + 300, y + 90, x + 316, y + 74, INK, 2)
    c.text(x + 16, y + 12, "KUNAR", 2, INK)


# ---------------------------------------------------------------- layout
def panel(c, x, y, w, h, kicker, headline, body, icon):
    c.frame(x, y, w, h, INK, 2)
    icon(c, x + 10, y + 10, w - 20, 78)
    c.text(x + 12, y + 98, kicker, 2, RED)
    c.para(x + 12, y + 120, headline, 2, INK, (w - 24) // 12,
           leading=7 * 2 + 5)
    n_head = len(wrap(headline, (w - 24) // 12))
    c.para(x + 12, y + 120 + n_head * (7 * 2 + 5) + 4, body, 2, (70, 70, 68),
           (w - 24) // 12, leading=7 * 2 + 5)


def build():
    c = Canvas(W, H, PAPER)
    c.frame(4, 4, W - 8, H - 8, INK, 4)

    # Masthead.
    c.text_center(W // 2, 26, "THE WORLD TODAY", 7, INK)
    c.hline(24, 104, W - 48, INK, 3)
    c.hline(24, 110, W - 48, INK, 1)
    c.text(28, 122, "WORLD EDITION", 2, INK)
    c.text_center(W // 2, 122, "SATURDAY, 28 NOVEMBER 2026", 3, RED)
    right = "ONE DAY'S NEWS"
    c.text(W - 28 - text_width(right, 2), 122, right, 2, INK)
    c.hline(24, 152, W - 48, INK, 3)

    # Lead story.
    lx, ly = 28, 168
    c.text(lx, ly, "AFGHANISTAN", 2, RED)
    c.para(lx, ly + 26, "BLAST BESIDE SCHOOL KILLS SEVEN STUDENTS", 4, INK,
           25, leading=7 * 4 + 8)
    c.para(lx, ly + 26 + 2 * (7 * 4 + 8) + 6,
           "NEARLY 100 HURT AS EXPLOSIVES DEPOT BLOWS UP IN KUNAR",
           2, INK, 48, leading=7 * 2 + 5)
    c.para(lx, ly + 26 + 2 * (7 * 4 + 8) + 6 + 2 * (7 * 2 + 5) + 10,
           "AN EXPLOSIVES DEPOT BESIDE A SCHOOL IN ASADABAD BLEW UP ON "
           "SATURDAY MORNING. SEVEN STUDENTS WERE KILLED AND UP TO 99 "
           "PEOPLE WERE HURT, OFFICIALS SAID.",
           2, (70, 70, 68), 48, leading=7 * 2 + 5)
    draw_lead_art(c, 668, 168, 328, 258)

    c.hline(24, 442, W - 48, INK, 3)

    # Six panels, two rows of three.
    pw, ph = 306, 226
    xs = (24, 359, 694)
    ys = (458, 700)
    panel(c, xs[0], ys[0], pw, ph, "TAIWAN",
          "TAIWAN VOTES AS CHINA SENDS WARPLANES",
          "LOCAL POLLS AND A NUCLEAR VOTE AS 33 JETS CIRCLE THE ISLAND.",
          icon_taiwan)
    panel(c, xs[1], ys[0], pw, ph, "UKRAINE",
          "RUSSIA CLAIMS RECORD 1,246 DRONES DOWNED",
          "KYIV OFFERS A BLACK SEA CEASEFIRE TO LET GRAIN SHIPS SAIL.",
          icon_ukraine)
    panel(c, xs[2], ys[0], pw, ph, "MYANMAR",
          "AIRSTRIKE ON SCHOOL KILLS AT LEAST 30",
          "CHILDREN AMONG THE DEAD IN A REBEL-HELD VILLAGE.",
          icon_myanmar)
    panel(c, xs[0], ys[1], pw, ph, "KENYA",
          "CULT LEADER GUILTY OVER 123 DEATHS",
          "PAUL MACKENZIE TOLD FOLLOWERS TO FAST TO DEATH.",
          icon_kenya)
    panel(c, xs[1], ys[1], pw, ph, "AUSTRALIA",
          "LABOR LOSES VICTORIA AFTER 12 YEARS",
          "JESS WILSON TO BE FIRST ELECTED WOMAN PREMIER.",
          icon_australia)
    panel(c, xs[2], ys[1], pw, ph, "GULF",
          "MISSILE DOWNED OVER RIYADH; US HALTS SHIP",
          "HOUTHI CRUISE MISSILE STOPPED; US DISABLES SHIP IN IRAN BLOCKADE.",
          icon_gulf)

    # Ticker.
    c.rect(24, 940, W - 48, 60, INK)
    c.text(36, 950, "GERMANY PASSES RECORD 556 BN EURO BUDGET * NETANYAHU "
                   "OFFERS UNITY DEAL", 2, PAPER)
    c.text(36, 972, "MARKETS REBOUND: S AND P UP 1.6 PCT * SPAIN VOTES "
                   "SUNDAY * PERU CRASH KILLS 8", 2, PAPER)
    return c


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    data = png_bytes(W, H, build().px)
    path = os.path.join(out_dir, "entry.png")
    with open(path, "wb") as f:
        f.write(data)
    print(f"wrote {path}: {len(data)} bytes, {W}x{H}")


if __name__ == "__main__":
    main()
