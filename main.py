#!/usr/bin/env python3
"""Melody in Frame — Melody No. 598 (adelineziv.ai).

Renders one 1024x1024 PNG of Peler's SYMPHONY Prelude "Your Melody" card:
the eight registered notes at their true treble-staff pitches and values,
the Melody No. (Prelude Pass No. 598), and the provenance footer.

Melody (verified on-chain 2026-11-28, Open Score recipe from the wallet
address 0xf207770EfC7137Dda08619ECE3E9F9744a7b2e22):
    notes = C4 C5 E5 G4 D4 A4 A5 C4
    beats = 1, 1/2, 1, 1, 1/2, 1, 1/2, 1

Writes $MAKEFUN_OUTPUT_DIR/entry.png (default /output/entry.png).
Deterministic: PIL only, system fonts only, no timestamps, no network.
"""

import math
import os

from PIL import Image, ImageDraw, ImageFont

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

# ---------------------------------------------------------------- fonts
def font(path, size):
    return ImageFont.truetype(path, size)

SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
MUSIC = "/usr/share/fonts/truetype/noto/NotoMusic-Regular.ttf"


def text_w(f, s):
    return f.getlength(s)


def draw_centered(d, cx, y_center, s, f, fill):
    d.text((cx, y_center), s, font=f, fill=fill, anchor="mm")


def draw_tracked(d, cx, y_center, s, f, fill, tracking):
    """Draw s centred on cx, with `tracking` extra px between glyphs."""
    widths = [f.getlength(ch) for ch in s]
    total = sum(widths) + tracking * max(0, len(s) - 1)
    x = cx - total / 2.0
    for ch, w in zip(s, widths):
        d.text((x + w / 2.0, y_center), ch, font=f, fill=fill, anchor="mm")
        x += w + tracking


def diamond(d, cx, cy, r, fill):
    d.polygon([(cx, cy - r), (cx + r, cy), (cx, cy + r), (cx - r, cy)], fill=fill)


def rule_with_diamond(d, x0, x1, y, color, width=2):
    d.line([(x0, y), (x1, y)], fill=color, width=width)
    diamond(d, (x0 + x1) / 2, y, 6, color)


# ---------------------------------------------------------------- staff geometry
# Treble staff: bottom line E4, line spacing S; one diatonic step = S/2.
S = 21.0
STAFF_TOP = 470.0            # F5, the top line
BOTTOM_LINE = STAFF_TOP + 4 * S   # 554, E4
STAFF_LEFT = 168.0
STAFF_RIGHT = 912.0
# y of a pitch: steps above E4, each step S/2 up.
PITCH_STEPS = {"C4": -2, "D4": -1, "E4": 0, "F4": 1, "G4": 2, "A4": 3,
               "B4": 4, "C5": 5, "D5": 6, "E5": 7, "F5": 8, "G5": 9, "A5": 10}
MIDDLE_LINE_STEPS = 4        # B4


def pitch_y(note):
    return BOTTOM_LINE - PITCH_STEPS[note] * (S / 2.0)


NOTE_XS = [205, 302, 399, 496, 593, 690, 787, 885]
STEM_LEN = 74.0
HEAD_RX, HEAD_RY = 14.0, 10.0


def bezier(p0, p1, p2, n=16):
    pts = []
    for i in range(n + 1):
        t = i / n
        x = (1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t ** 2 * p2[0]
        y = (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t ** 2 * p2[1]
        pts.append((x, y))
    return pts


def draw_notehead(img, cx, cy, fill):
    """Filled ellipse tilted -16 degrees, like a real notehead."""
    tmp = Image.new("RGBA", (72, 56), (0, 0, 0, 0))
    td = ImageDraw.Draw(tmp)
    td.ellipse([36 - HEAD_RX, 28 - HEAD_RY, 36 + HEAD_RX, 28 + HEAD_RY],
               fill=fill + (255,))
    tmp = tmp.rotate(-16, resample=Image.BICUBIC, center=(36, 28))
    img.paste(tmp, (int(cx - 36), int(cy - 28)), tmp)


def draw_flag(d, tip_x, tip_y, direction, fill):
    """One curved eighth-note flag hanging from a stem tip.

    direction +1: stem goes up, flag sweeps right and down from the tip.
    direction -1: stem goes down, flag sweeps right and up from the tip.
    """
    if direction > 0:
        outer = bezier((tip_x, tip_y), (tip_x + 26, tip_y + 10),
                       (tip_x + 3, tip_y + 44))
        inner = bezier((tip_x + 3, tip_y + 44), (tip_x + 12, tip_y + 26),
                       (tip_x + 2, tip_y + 6))
    else:
        outer = bezier((tip_x, tip_y), (tip_x + 26, tip_y - 10),
                       (tip_x + 3, tip_y - 44))
        inner = bezier((tip_x + 3, tip_y - 44), (tip_x + 12, tip_y - 26),
                       (tip_x + 2, tip_y - 6))
    d.polygon(outer + inner, fill=fill)


def draw_note(img, d, x, note, beat):
    y = pitch_y(note)
    stem_up = PITCH_STEPS[note] < MIDDLE_LINE_STEPS
    # Ledger lines for notes outside the staff.
    if note == "C4":
        d.line([(x - 24, y), (x + 24, y)], fill=PANEL_INK, width=2)
    if note == "A5":
        d.line([(x - 24, y), (x + 24, y)], fill=PANEL_INK, width=2)
    # Stem first (head drawn over its base), then head, then flag.
    if stem_up:
        sx = x + HEAD_RX - 2
        d.line([(sx, y), (sx, y - STEM_LEN)], fill=PANEL_INK, width=3)
        tip = (sx, y - STEM_LEN)
        flag_dir = 1
    else:
        sx = x - HEAD_RX + 2
        d.line([(sx, y), (sx, y + STEM_LEN)], fill=PANEL_INK, width=3)
        tip = (sx, y + STEM_LEN)
        flag_dir = -1
    draw_notehead(img, x, y, PANEL_INK)
    if beat == 0.5:
        draw_flag(d, tip[0], tip[1], flag_dir, PANEL_INK)


# ---------------------------------------------------------------- render
def render():
    img = Image.new("RGB", (W, H), INK_BG)
    d = ImageDraw.Draw(img)

    # Card: gold border, warm dark fill, hairline inner frame.
    d.rounded_rectangle([30, 30, 994, 994], radius=26, fill=CARD_FILL,
                        outline=GOLD, width=4)
    d.rounded_rectangle([42, 42, 982, 982], radius=20, outline=GOLD_DIM, width=1)

    # Header.
    draw_tracked(d, 512, 86, "SYMPHONY \u00b7 RHAPSODY No. 1 \u2014 PRELUDE",
                 font(SANS_B, 27), GOLD_MID, 6)
    rule_with_diamond(d, 392, 632, 120, GOLD_DIM)

    # Title + Melody No.
    draw_centered(d, 512, 196, "Your Melody", font(SERIF_B, 100), CREAM)
    draw_centered(d, 512, 316, "Melody No. 598", font(SERIF_B, 70), GOLD_LIGHT)

    # Cream score panel.
    d.rounded_rectangle([76, 388, 948, 706], radius=18, fill=PANEL_FILL,
                        outline=GOLD, width=2)

    # Treble clef (Noto Music's U+1D11E) at the staff's left.
    d.text((100, 512), "\U0001D11E", font=font(MUSIC, 92), fill=PANEL_INK,
           anchor="lm")

    # Staff lines + end barline.
    for i in range(5):
        y = STAFF_TOP + i * S
        d.line([(STAFF_LEFT, y), (STAFF_RIGHT, y)], fill=PANEL_INK, width=2)
    d.line([(STAFF_RIGHT, STAFF_TOP), (STAFF_RIGHT, BOTTOM_LINE)],
           fill=PANEL_INK, width=3)
    d.line([(STAFF_RIGHT - 7, STAFF_TOP), (STAFF_RIGHT - 7, BOTTOM_LINE)],
           fill=PANEL_INK, width=2)

    # Notes, with number above, name + duration below each one.
    f_num = font(SANS_B, 18)
    f_name = font(SANS_B, 30)
    f_dur = font(SANS, 18)
    for i, (note, beat) in enumerate(zip(NOTES, BEATS)):
        x = NOTE_XS[i]
        draw_note(img, d, x, note, beat)
        draw_centered(d, x, 424, str(i + 1), f_num, PANEL_GOLD)
        draw_centered(d, x, 628, note, f_name, PANEL_INK)
        label = "\u2669 1 beat" if beat == 1 else "\u266a \u00bd beat"
        draw_centered(d, x, 664, label, f_dur, PANEL_GOLD)

    # Notes line, letter-spaced gold.
    draw_tracked(d, 512, 752, "Notes: C4  C5  E5  G4  D4  A4  A5  C4",
                 font(SANS_B, 30), GOLD_LIGHT, 3)
    rule_with_diamond(d, 452, 572, 800, GOLD_DIM)

    # Footer.
    draw_centered(d, 512, 838,
                  "adelineziv.ai \u00b7 0xf207\u20262e22 \u00b7 "
                  "Prelude Pass No. 598 \u00b7 BNB Chain",
                  font(SANS, 26), CREAM_DIM)
    draw_centered(d, 512, 880,
                  "Melody derived publicly from the wallet address "
                  "\u2014 the Open Score recipe",
                  font(SANS, 21), MUTED)
    draw_centered(d, 512, 928, "\u266a  \u00b7  \u2669  \u00b7  \u266a",
                  font(SANS, 24), GOLD_MID)

    return img


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, "entry.png")
    img = render()
    img.save(out_path, format="PNG", optimize=True)
    size = os.path.getsize(out_path)
    print(f"wrote {out_path} {img.size[0]}x{img.size[1]} {size} bytes")


if __name__ == "__main__":
    main()
