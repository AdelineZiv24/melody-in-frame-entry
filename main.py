#!/usr/bin/env python3
"""Melody in Frame — Melody No. 598 (adelineziv.ai).

Renders one 1024x1024 PNG of Peler's SYMPHONY Prelude "Your Melody" card:
the eight registered notes drawn on a real treble staff at their true pitches
and values, with the Melody No. (Prelude Pass No. 598) large in gold.

Melody (verified on-chain 2026-11-28, Open Score recipe from the wallet
address 0xf207770EfC7137Dda08619ECE3E9F9744a7b2e22):
    notes = C4 C5 E5 G4 D4 A4 A5 C4
    beats = 1, 1/2, 1, 1, 1/2, 1, 1/2, 1

Writes $MAKEFUN_OUTPUT_DIR/entry.png (default /output/entry.png).

Pure standard library only: no Pillow, no system fonts, no network. The
grader runs stock python:3.13-slim, which ships neither Pillow nor any font
file, so the image is drawn into an RGB buffer by hand (2x supersampled,
box-downsampled), the PNG is encoded with zlib/struct, and all lettering
uses a small single-stroke vector font defined below, authored for this
entry. Deterministic: no timestamps, no randomness, no I/O but the output.
"""

import math
import os
import struct
import zlib

# ---------------------------------------------------------------- data
NOTES = ["C4", "C5", "E5", "G4", "D4", "A4", "A5", "C4"]
BEATS = [1, 0.5, 1, 1, 0.5, 1, 0.5, 1]
MELODY_NO = 598

# ---------------------------------------------------------------- palette
INK_BG = (20, 20, 20)          # #141414 dark ink, echoing the SYMPHONY site
CARD_FILL = (29, 26, 21)       # warm dark card
GOLD = (212, 175, 55)          # #d4af37 border
GOLD_LIGHT = (247, 224, 138)   # #f7e08a bright gold
GOLD_MID = (238, 194, 94)      # #eec25e mid gold
GOLD_DIM = (110, 86, 32)       # hairline gold
CREAM = (247, 234, 208)        # title cream
CREAM_DIM = (232, 220, 192)    # footer cream
MUTED = (168, 154, 114)        # small-print gold-grey
PANEL_FILL = (245, 238, 218)   # cream score panel
PANEL_INK = (36, 31, 24)       # staff ink on cream
PANEL_GOLD = (138, 109, 43)    # small labels on cream

W = H = 1024
SS = 2                          # supersample factor

# ---------------------------------------------------------------- PNG writer
def _chunk(typ, data):
    out = struct.pack(">I", len(data)) + typ + data
    out += struct.pack(">I", zlib.crc32(typ + data) & 0xFFFFFFFF)
    return out


def write_png(path, w, h, rgb):
    raw = bytearray()
    stride = w * 3
    for y in range(h):
        raw.append(0)
        raw += rgb[y * stride:(y + 1) * stride]
    comp = zlib.compress(bytes(raw), 9)
    ihdr = struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)
    data = (b"\x89PNG\r\n\x1a\n" + _chunk(b"IHDR", ihdr)
            + _chunk(b"IDAT", comp) + _chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(data)


# ---------------------------------------------------------------- canvas
class Canvas:
    """RGB buffer drawn at SSx supersampling, then box-downsampled."""

    def __init__(self, w, h):
        self.w, self.h = w, h
        self.bw, self.bh = w * SS, h * SS
        self.buf = bytearray(self.bw * self.bh * 3)

    # -- low level (subpixel coords, ints) --------------------------------
    def _span(self, yy, x0, x1, color):
        if yy < 0 or yy >= self.bh:
            return
        x0 = max(0, int(x0))
        x1 = min(self.bw, int(x1))
        if x1 <= x0:
            return
        i = (yy * self.bw + x0) * 3
        self.buf[i:i + (x1 - x0) * 3] = bytes(color) * (x1 - x0)

    def fill_rect(self, x0, y0, x1, y1, color):
        x0, y0, x1, y1 = (v * SS for v in (x0, y0, x1, y1))
        for yy in range(int(y0), int(y1)):
            self._span(yy, x0, x1, color)

    def fill_circle(self, cx, cy, r, color):
        cx, cy, r = cx * SS, cy * SS, r * SS
        r2 = r * r
        for yy in range(int(cy - r), int(cy + r) + 1):
            dy = yy - cy
            dx = math.sqrt(max(0.0, r2 - dy * dy))
            self._span(yy, cx - dx, cx + dx, color)

    def fill_ellipse(self, cx, cy, rx, ry, color):
        cx, cy, rx, ry = cx * SS, cy * SS, rx * SS, ry * SS
        for yy in range(int(cy - ry), int(cy + ry) + 1):
            dy = (yy - cy) / ry
            dx = rx * math.sqrt(max(0.0, 1.0 - dy * dy))
            self._span(yy, cx - dx, cx + dx, color)

    def fill_rotated_ellipse(self, cx, cy, rx, ry, angle_deg, color):
        a = math.radians(angle_deg)
        ca, sa = math.cos(a), math.sin(a)
        pts = []
        for i in range(28):
            t = 2 * math.pi * i / 28
            x = rx * math.cos(t)
            y = ry * math.sin(t)
            pts.append((cx + x * ca - y * sa, cy + x * sa + y * ca))
        self.fill_poly(pts, color)

    def fill_poly(self, pts, color):
        pts = [(x * SS, y * SS) for x, y in pts]
        if len(pts) < 3:
            return
        ys = [p[1] for p in pts]
        y0, y1 = int(math.floor(min(ys))), int(math.ceil(max(ys)))
        n = len(pts)
        for yy in range(y0, y1):
            yc = yy + 0.5
            xs = []
            for i in range(n):
                x0, y0p = pts[i]
                x1, y1p = pts[(i + 1) % n]
                if (y0p <= yc < y1p) or (y1p <= yc < y0p):
                    t = (yc - y0p) / (y1p - y0p)
                    xs.append(x0 + t * (x1 - x0))
            xs.sort()
            for k in range(0, len(xs) - 1, 2):
                self._span(yy, xs[k], xs[k + 1], color)

    def stroke_polyline(self, pts, width, color):
        """Thick polyline with round caps and joints."""
        w2 = width * SS / 2.0
        n = len(pts)
        if n == 0:
            return
        if n == 1:
            self.fill_circle(pts[0][0], pts[0][1], width / 2.0, color)
            return
        for i in range(n - 1):
            x0, y0 = pts[i]
            x1, y1 = pts[i + 1]
            dx, dy = x1 - x0, y1 - y0
            ln = math.hypot(dx, dy)
            if ln < 1e-6:
                continue
            nx, ny = -dy / ln * w2, dx / ln * w2
            self.fill_poly([(x0 + nx, y0 + ny), (x1 + nx, y1 + ny),
                            (x1 - nx, y1 - ny), (x0 - nx, y0 - ny)],
                           color)
        for x, y in pts:
            self.fill_circle(x, y, width / 2.0, color)

    def line(self, x0, y0, x1, y1, width, color):
        self.stroke_polyline([(x0, y0), (x1, y1)], width, color)

    def round_rect_fill(self, x0, y0, x1, y1, r, color):
        x0, y0, x1, y1, r = (v * SS for v in (x0, y0, x1, y1, r))
        for yy in range(int(y0), int(y1)):
            if yy < y0 + r:
                dy = (y0 + r) - yy
                dx = r - math.sqrt(max(0.0, r * r - dy * dy))
                xa, xb = x0 + dx, x1 - dx
            elif yy >= y1 - r:
                dy = yy - (y1 - r)
                dx = r - math.sqrt(max(0.0, r * r - dy * dy))
                xa, xb = x0 + dx, x1 - dx
            else:
                xa, xb = x0, x1
            self._span(yy, xa, xb, color)

    def round_rect_outline(self, x0, y0, x1, y1, r, width, color):
        self.line(x0 + r, y0, x1 - r, y0, width, color)
        self.line(x0 + r, y1, x1 - r, y1, width, color)
        self.line(x0, y0 + r, x0, y1 - r, width, color)
        self.line(x1, y0 + r, x1, y1 - r, width, color)
        for cx, cy, a0 in ((x1 - r, y0 + r, -90), (x1 - r, y1 - r, 0),
                           (x0 + r, y1 - r, 90), (x0 + r, y0 + r, 180)):
            pts = []
            for i in range(13):
                t = math.radians(a0 + 90.0 * i / 12)
                pts.append((cx + r * math.cos(t), cy + r * math.sin(t)))
            self.stroke_polyline(pts, width, color)

    def diamond(self, cx, cy, r, color):
        self.fill_poly([(cx, cy - r), (cx + r, cy),
                        (cx, cy + r), (cx - r, cy)], color)

    # -- output ------------------------------------------------------------
    def to_rgb(self):
        w, h = self.w, self.h
        out = bytearray(w * h * 3)
        buf, bw = self.buf, self.bw
        for y in range(h):
            r0 = (2 * y) * bw * 3
            r1 = (2 * y + 1) * bw * 3
            o = y * w * 3
            for x in range(w):
                i0 = r0 + x * 6
                i1 = r1 + x * 6
                out[o] = (buf[i0] + buf[i0 + 3] + buf[i1] + buf[i1 + 3]) // 4
                out[o + 1] = (buf[i0 + 1] + buf[i0 + 4]
                              + buf[i1 + 1] + buf[i1 + 4]) // 4
                out[o + 2] = (buf[i0 + 2] + buf[i0 + 5]
                              + buf[i1 + 2] + buf[i1 + 5]) // 4
                o += 3
        return out


# ---------------------------------------------------------------- vector font
# Single-stroke engraved font, authored for this entry. Each glyph:
# "advance | stroke | stroke ...", strokes are "x,y x,y ..." polylines in a
# 100-wide box, baseline y=0, cap height y=100, descenders below 0.
# A stroke with one point draws a filled dot.
_FONT_RAW = {
    "A": "72|0,0 50,100 100,0|22,50 78,50",
    "B": "68|0,0 0,100|0,100 50,100 70,86 50,70 0,70|0,70 54,70 74,54 54,36 0,36|0,36 0,0",
    "C": "68|88,82 62,100 28,100 6,74 6,26 28,0 62,0 88,18",
    "D": "72|0,0 0,100|0,100 52,100 84,72 84,28 52,0 0,0",
    "E": "62|88,100 0,100 0,0 88,0|0,50 58,50",
    "F": "58|0,0 0,100 88,100|0,50 58,50",
    "G": "72|88,78 62,100 28,100 6,74 6,26 28,0 62,0 88,22 88,52 56,52",
    "H": "72|0,0 0,100|100,0 100,100|0,50 100,50",
    "I": "34|50,0 50,100|18,100 82,100|18,0 82,0",
    "J": "58|88,100 88,30 66,0 28,0 8,16",
    "K": "70|0,0 0,100|88,100 0,42|14,56 88,0",
    "L": "58|0,100 0,0 88,0",
    "M": "84|0,0 0,100 50,38 100,100 100,0",
    "N": "76|0,0 0,100 100,0 100,100",
    "O": "76|50,100 22,100 6,74 6,26 22,0 50,0 78,0 94,26 94,74 78,100 50,100",
    "P": "64|0,0 0,100 56,100 78,84 56,66 0,66",
    "Q": "76|50,100 22,100 6,74 6,26 22,0 50,0 78,0 94,26 94,74 78,100 50,100|66,32 96,0",
    "R": "68|0,0 0,100 56,100 78,84 56,66 0,66|52,66 92,0",
    "S": "64|86,84 62,100 30,100 10,84 10,64 30,50 70,50 90,36 90,16 70,0 40,0 14,16",
    "T": "64|0,100 100,100|50,100 50,0",
    "U": "74|0,100 0,26 20,0 54,0 74,26 74,100",
    "V": "72|0,100 50,0 100,100",
    "W": "92|0,100 24,0 50,56 76,0 100,100",
    "X": "70|0,100 100,0|100,100 0,0",
    "Y": "70|0,100 50,52 100,100|50,52 50,0",
    "Z": "64|0,100 100,100 0,0 100,0",
    "a": "62|78,70 78,0|78,70 54,70 26,70 8,52 8,20 26,0 54,0 72,12 78,30",
    "b": "62|0,100 0,0|0,0 40,0 68,16 68,44 40,60 0,60",
    "c": "56|78,54 54,70 26,70 8,52 8,20 26,0 54,0 78,16",
    "d": "62|78,100 78,0|78,62 44,70 18,70 4,50 4,20 18,0 44,0 64,12 78,32",
    "e": "60|78,34 78,20 58,0 26,0 6,20 6,44 26,70 58,70 76,54|6,34 78,34",
    "f": "40|66,100 42,100 28,84 28,0|14,70 54,70",
    "g": "62|78,70 78,-40 58,-40 34,-26 34,0|78,70 54,70 26,70 8,52 8,20 26,0 54,0 72,12 78,30",
    "h": "62|0,100 0,0|0,70 36,70 66,52 66,0",
    "i": "30|40,0 40,70|40,90",
    "j": "34|56,70 56,-24 36,-40 16,-34|56,88",
    "k": "60|0,100 0,0|72,70 0,28|16,42 72,0",
    "l": "30|30,100 30,0|14,0 46,0",
    "m": "90|0,0 0,70 26,70 46,54 46,0|46,70 68,70 88,54 88,0",
    "n": "62|0,0 0,70 34,70 66,52 66,0",
    "o": "62|36,70 14,70 4,50 4,20 14,0 36,0 60,0 70,20 70,50 60,70 36,70",
    "p": "62|0,70 0,-40|0,62 36,70 64,70 76,50 76,20 64,0 36,0 0,14",
    "q": "62|70,70 70,-40|70,62 38,70 12,70 2,50 2,20 12,0 38,0 58,12 70,32",
    "r": "44|0,0 0,70 30,70 52,56 58,42",
    "s": "56|68,54 48,70 20,70 6,56 6,42 20,30 48,30 62,20 62,10 48,0 24,0 10,10",
    "t": "40|40,100 40,0 28,0 54,0|14,70 58,70",
    "u": "62|0,70 0,16 20,0 44,0 62,16 62,70",
    "v": "60|0,70 30,0 60,70",
    "w": "84|0,70 20,0 40,46 60,0 80,70",
    "x": "58|0,70 58,0|58,70 0,0",
    "y": "60|0,70 30,0 60,70|60,70 60,-24 40,-40 20,-34",
    "z": "56|0,70 56,70 0,0 56,0",
    "0": "72|50,100 22,100 6,74 6,26 22,0 50,0 78,0 94,26 94,74 78,100 50,100",
    "1": "40|28,82 58,100 58,0|34,0 82,0",
    "2": "66|12,84 32,100 68,100 88,80 88,60 48,28 12,0 88,0",
    "3": "66|16,84 36,100 68,100 88,84 88,64 68,50 40,50|68,50 88,36 88,16 68,0 36,0 16,16",
    "4": "68|72,100 8,36 88,36|68,100 68,0",
    "5": "64|88,100 12,100 12,56 60,56 84,40 84,16 60,0 26,0 12,14",
    "6": "68|82,82 58,100 28,100 10,76 10,26 28,0 58,0 82,20 82,44 60,56 34,56 14,40",
    "7": "64|0,100 100,100 42,0|58,72 40,52",
    "8": "68|50,100 26,100 10,84 10,68 26,54 50,54 74,54 90,68 90,84 74,100 50,100|26,54 10,40 10,16 26,0 50,0 74,0 90,16 90,40 74,54 50,54",
    "9": "68|16,46 16,20 30,0 60,0 84,20 84,74 68,100 38,100 16,84|84,46 60,56 38,56 18,42",
    ".": "30|15,6",
    ",": "30|15,6 6,-26",
    ":": "30|15,28|15,72",
    "·": "30|15,50",
    "—": "64|0,56 100,56",
    "-": "40|10,56 90,56",
    "/": "40|72,100 28,0",
    "(": "34|66,100 38,100 20,70 20,30 38,0 66,0",
    ")": "34|34,100 62,100 80,70 80,30 62,0 34,0",
    " ": "30|",
}


def _parse_font():
    font = {}
    for ch, raw in _FONT_RAW.items():
        parts = raw.split("|")
        strokes = []
        max_x = 0.0
        for s in parts[1:]:
            pts = []
            for tok in s.split():
                x, y = tok.split(",")
                pts.append((float(x), float(y)))
                max_x = max(max_x, float(x))
            if pts:
                strokes.append(pts)
        # Advance from the glyph's real width (the authored number is the
        # design box, not the advance): max stroke x plus a side bearing.
        adv = 30.0 if ch == " " else (max_x + 8.0 if strokes else 30.0)
        font[ch] = (adv, strokes)
    return font


FONT = _parse_font()


def text_width(s, size, tracking=0):
    total = 0.0
    for ch in s:
        adv, _ = FONT.get(ch, FONT[" "])
        total += adv * size / 100.0
    total += tracking * max(0, len(s) - 1)
    return total


def draw_text(cv, cx, y_top, s, size, color, tracking=0, weight=1.0):
    """Draw s centred on cx, y_top = top of the cap height."""
    sw = max(2.0, size * 0.095 * weight)
    total = text_width(s, size, tracking)
    x = cx - total / 2.0
    baseline = y_top + size
    for ch in s:
        adv, strokes = FONT.get(ch, FONT[" "])
        for pts in strokes:
            if len(pts) == 1:
                gx, gy = pts[0]
                cv.fill_circle(x + gx * size / 100.0,
                               baseline - gy * size / 100.0, sw / 2.0, color)
            else:
                moved = [(x + gx * size / 100.0,
                          baseline - gy * size / 100.0) for gx, gy in pts]
                cv.stroke_polyline(moved, sw, color)
        x += adv * size / 100.0 + tracking


# ---------------------------------------------------------------- staff geometry
# Treble staff: bottom line E4, line spacing S; one diatonic step = S/2.
S = 21.0
STAFF_TOP = 470.0            # F5, the top line
BOTTOM_LINE = STAFF_TOP + 4 * S   # 554, E4
STAFF_LEFT = 168.0
STAFF_RIGHT = 912.0
PITCH_STEPS = {"C4": -2, "D4": -1, "E4": 0, "F4": 1, "G4": 2, "A4": 3,
               "B4": 4, "C5": 5, "D5": 6, "E5": 7, "F5": 8, "G5": 9, "A5": 10}
MIDDLE_LINE_STEPS = 4        # B4


def pitch_y(note):
    return BOTTOM_LINE - PITCH_STEPS[note] * (S / 2.0)


NOTE_XS = [205, 302, 399, 496, 593, 690, 787, 885]
STEM_LEN = 74.0
HEAD_RX, HEAD_RY = 14.0, 10.0


def _cubic(p0, p1, p2, p3, n=24):
    pts = []
    for i in range(n + 1):
        t = i / n
        mt = 1 - t
        x = (mt ** 3 * p0[0] + 3 * mt * mt * t * p1[0]
             + 3 * mt * t * t * p2[0] + t ** 3 * p3[0])
        y = (mt ** 3 * p0[1] + 3 * mt * mt * t * p1[1]
             + 3 * mt * t * t * p2[1] + t ** 3 * p3[1])
        pts.append((x, y))
    return pts


def draw_flag(cv, tip_x, tip_y, direction, color):
    """One curved eighth-note flag from a stem tip."""
    if direction > 0:   # stem up: flag sweeps right and down
        pts = _cubic((tip_x, tip_y), (tip_x + 26, tip_y + 10),
                     (tip_x + 24, tip_y + 30), (tip_x + 3, tip_y + 44))
        inner = _cubic((tip_x + 3, tip_y + 44), (tip_x + 12, tip_y + 26),
                       (tip_x + 10, tip_y + 12), (tip_x + 2, tip_y + 6))
    else:               # stem down: flag sweeps right and up
        pts = _cubic((tip_x, tip_y), (tip_x + 26, tip_y - 10),
                     (tip_x + 24, tip_y - 30), (tip_x + 3, tip_y - 44))
        inner = _cubic((tip_x + 3, tip_y - 44), (tip_x + 12, tip_y - 26),
                       (tip_x + 10, tip_y - 12), (tip_x + 2, tip_y - 6))
    cv.fill_poly(pts + inner, color)


def draw_note(cv, x, note, beat):
    y = pitch_y(note)
    stem_up = PITCH_STEPS[note] < MIDDLE_LINE_STEPS
    if note in ("C4", "A5"):
        cv.fill_rect(x - 24, y - 1, x + 24, y + 1, PANEL_INK)
    if stem_up:
        sx = x + HEAD_RX - 2
        cv.line(sx, y, sx, y - STEM_LEN, 3, PANEL_INK)
        tip = (sx, y - STEM_LEN)
        flag_dir = 1
    else:
        sx = x - HEAD_RX + 2
        cv.line(sx, y, sx, y + STEM_LEN, 3, PANEL_INK)
        tip = (sx, y + STEM_LEN)
        flag_dir = -1
    cv.fill_rotated_ellipse(x, y, HEAD_RX, HEAD_RY, -16, PANEL_INK)
    if beat == 0.5:
        draw_flag(cv, tip[0], tip[1], flag_dir, PANEL_INK)


def draw_mini_note(cv, cx, cy, size, eighth, color):
    """Small note symbol (for duration labels and the ornament)."""
    rx, ry = size * 0.34, size * 0.24
    cv.fill_rotated_ellipse(cx, cy, rx, ry, -16, color)
    sx = cx + rx - 1
    cv.line(sx, cy, sx, cy - size * 1.7, max(2.0, size * 0.09), color)
    if eighth:
        draw_flag(cv, sx, cy - size * 1.7, 1, color)


def draw_clef(cv, color):
    """Stylised treble clef, drawn from bezier strokes (no font needed)."""
    w = 5.0
    # Main spine: top hook sweeping down through the staff to a bottom curl.
    spine = _cubic((132, 446), (112, 468), (106, 500), (118, 533))
    spine += _cubic((118, 533), (130, 566), (140, 586), (126, 600))[1:]
    spine += _cubic((126, 600), (112, 606), (102, 594), (110, 578))[1:]
    cv.stroke_polyline(spine, w, color)
    # Top hook.
    hook = _cubic((132, 446), (142, 436), (150, 444), (142, 456))
    cv.stroke_polyline(hook, w, color)
    # Inner loop wrapping the G line (2nd line, y=533).
    loop = []
    for i in range(25):
        t = 2 * math.pi * i / 24
        loop.append((124 + 15 * math.cos(t), 533 + 21 * math.sin(t)))
    cv.stroke_polyline(loop, w, color)
    # Tail rising from the loop's bottom back up the spine.
    tail = _cubic((118, 552), (112, 570), (118, 590), (130, 596))
    cv.stroke_polyline(tail, w, color)


# ---------------------------------------------------------------- render
def render():
    cv = Canvas(W, H)
    cv.fill_rect(0, 0, W, H, INK_BG)

    # Card: gold border, warm dark fill, hairline inner frame.
    cv.round_rect_fill(30, 30, 994, 994, 26, CARD_FILL)
    cv.round_rect_outline(30, 30, 994, 994, 26, 4, GOLD)
    cv.round_rect_outline(42, 42, 982, 982, 20, 1, GOLD_DIM)

    # Header.
    draw_text(cv, 512, 74, "SYMPHONY · RHAPSODY No. 1 — PRELUDE",
              25, GOLD_MID, tracking=4)
    cv.fill_rect(392, 119, 632, 121, GOLD_DIM)
    cv.diamond(512, 120, 6, GOLD_DIM)

    # Title + Melody No.
    draw_text(cv, 512, 146, "Your Melody", 100, CREAM, weight=0.85)
    draw_text(cv, 512, 281, "Melody No. 598", 70, GOLD_LIGHT, weight=0.9)

    # Cream score panel.
    cv.round_rect_fill(76, 388, 948, 706, 18, PANEL_FILL)
    cv.round_rect_outline(76, 388, 948, 706, 18, 2, GOLD)

    # Treble clef at the staff's left.
    draw_clef(cv, PANEL_INK)

    # Staff lines + end barline.
    for i in range(5):
        y = STAFF_TOP + i * S
        cv.fill_rect(STAFF_LEFT, y - 1, STAFF_RIGHT, y + 1, PANEL_INK)
    cv.fill_rect(STAFF_RIGHT - 1, STAFF_TOP, STAFF_RIGHT + 2,
                 BOTTOM_LINE, PANEL_INK)
    cv.fill_rect(STAFF_RIGHT - 8, STAFF_TOP, STAFF_RIGHT - 6,
                 BOTTOM_LINE, PANEL_INK)

    # Notes, with number above, name + duration below each one.
    for i, (note, beat) in enumerate(zip(NOTES, BEATS)):
        x = NOTE_XS[i]
        draw_note(cv, x, note, beat)
        draw_text(cv, x, 408, str(i + 1), 18, PANEL_GOLD)
        draw_text(cv, x, 610, note, 30, PANEL_INK)
        label = "1 beat" if beat == 1 else "1/2 beat"
        draw_text(cv, x, 658, label, 14, PANEL_GOLD)

    # Notes line, letter-spaced gold.
    draw_text(cv, 512, 722, "Notes: C4  C5  E5  G4  D4  A4  A5  C4",
              30, GOLD_LIGHT, tracking=2)
    cv.fill_rect(452, 799, 572, 801, GOLD_DIM)
    cv.diamond(512, 800, 6, GOLD_DIM)

    # Footer.
    draw_text(cv, 512, 828,
              "adelineziv.ai · 0xf207...2e22 · Prelude Pass No. 598 · BNB Chain",
              21, CREAM_DIM)
    draw_text(cv, 512, 870,
              "Melody derived publicly from the wallet address "
              "— the Open Score recipe",
              17, MUTED)
    draw_mini_note(cv, 432, 930, 15, True, GOLD_MID)
    draw_text(cv, 472, 918, "·", 24, GOLD_MID)
    draw_mini_note(cv, 512, 930, 15, False, GOLD_MID)
    draw_text(cv, 552, 918, "·", 24, GOLD_MID)
    draw_mini_note(cv, 592, 930, 15, True, GOLD_MID)

    return cv.to_rgb()


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, "entry.png")
    rgb = render()
    write_png(out_path, W, H, rgb)
    size = os.path.getsize(out_path)
    print(f"wrote {out_path} {W}x{H} {size} bytes")


if __name__ == "__main__":
    main()
