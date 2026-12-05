#!/usr/bin/env python3
"""Render entry.png for make.fun news-image-20261205.

Build-time only (NOT run by the grader). Renders at 2048x2048 with Pillow,
downscales to 1024x1024 for entry.png. System DejaVu fonts only.

Fail-loud: every text line is measured against its box; any overflow raises
naming the item. No silent clipping, no silent shrinking.
"""
import hashlib
import os
import sys

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))

# ---------------------------------------------------------------- constants
S = 2                      # render scale (2048 canvas -> 1024 entry)
W = 1024 * S               # 2048
PAPER = (250, 245, 233)    # warm ivory
INK = (28, 26, 23)         # near-black warm
BURGUNDY = (123, 34, 48)   # single deep accent (dates, illustration details)
RULE = (185, 174, 151)     # thin rule grey

FONT_SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
FONT_SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FONT_SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

for _p in (FONT_SERIF_B, FONT_SANS, FONT_SANS_B):
    if not os.path.exists(_p):
        raise SystemExit(f"missing required font: {_p}")

MARGIN = 32 * S            # 64
LIVE_W = 960 * S           # 1920
COL_W = 468 * S            # 936
COL2_X = MARGIN + COL_W + 24 * S   # 1048
RIGHT = MARGIN + LIVE_W    # 1984


def font(path, size):
    return ImageFont.truetype(path, size)


def text_w(fnt, s):
    return fnt.getlength(s)


def fit(draw, x, y, s, fnt, box_w, name, fill=INK, anchor="lt"):
    """Draw text, raising if it overflows its box. Returns ink bbox."""
    w = text_w(fnt, s)
    if w > box_w:
        raise ValueError(
            f"OVERFLOW {name}: {w:.0f}px > {box_w}px box: {s!r}")
    draw.text((x, y), s, font=fnt, fill=fill, anchor=anchor)
    return draw.textbbox((x, y), s, font=fnt, anchor=anchor)


def draw_rich(draw, x, y, segments, box_w, name):
    """Draw [(text, font, fill), ...] on one line; raise on overflow."""
    total = sum(text_w(f, t) for t, f, _ in segments)
    if total > box_w:
        raise ValueError(
            f"OVERFLOW {name}: {total:.0f}px > {box_w}px box")
    cx = x
    for t, f, fill in segments:
        draw.text((cx, y), t, font=f, fill=fill, anchor="lt")
        cx += text_w(f, t)
    return total


# ---------------------------------------------------------------- pictograms
# Every pictogram draws inside (ox, oy, w, h) in INK with BURGUNDY details.
# Primary strokes 8-12px at 2048 (4-6px at 1024) so they survive 300px.

def pic_island(d, ox, oy, w, h):
    """Schematic New Guinea island, eastern half tinted, smoke rising."""
    pts = [(ox + 18, oy + 210), (ox + 55, oy + 140), (ox + 130, oy + 118),
           (ox + 230, oy + 100), (ox + 330, oy + 118), (ox + 392, oy + 92),
           (ox + 402, oy + 130), (ox + 360, oy + 158), (ox + 330, oy + 150),
           (ox + 300, oy + 205), (ox + 225, oy + 235), (ox + 140, oy + 238),
           (ox + 60, oy + 228)]
    d.polygon(pts, outline=INK, width=8)
    # eastern-half tint: solid burgundy over the eastern third
    east = [(ox + 225, oy + 100), (ox + 330, oy + 118), (ox + 392, oy + 92),
            (ox + 402, oy + 130), (ox + 360, oy + 158), (ox + 330, oy + 150),
            (ox + 300, oy + 205), (ox + 225, oy + 235)]
    d.polygon(east, fill=(123, 34, 48))
    d.polygon(pts, outline=INK, width=8)
    # smoke: three wavy lines rising from the centre
    for sx, top in ((150, 30), (200, 8), (250, 34)):
        xs = [ox + sx + int(10 * ((i % 2) * 2 - 1)) for i in range(5)]
        ys = [oy + 118 - i * 22 for i in range(5)]
        ys[-1] = oy + top
        d.line(list(zip(xs, ys)), fill=BURGUNDY, width=8)


def pic_bank(d, ox, oy, w, h):
    """Bank facade: pediment + 3 columns + base, burgundy rising arrow."""
    d.polygon([(ox + 8, oy + 30), (ox + w // 2, oy + 4),
               (ox + w - 8, oy + 30)], outline=INK, width=8)
    for cx in (ox + 26, ox + w // 2, ox + w - 26):
        d.rectangle([cx - 7, oy + 34, cx + 7, oy + 74], fill=INK)
    d.line([(ox + 6, oy + 80), (ox + w - 6, oy + 80)], fill=INK, width=8)
    d.line([(ox + 2, oy + 88), (ox + w - 2, oy + 88)], fill=INK, width=6)
    # rising arrow
    d.line([(ox + 14, oy + 66), (ox + w - 22, oy + 14)], fill=BURGUNDY, width=8)
    d.line([(ox + w - 40, oy + 12), (ox + w - 20, oy + 12),
            (ox + w - 20, oy + 32)], fill=BURGUNDY, width=8)


def pic_blast(d, ox, oy, w, h):
    """Low industrial building with a blast burst above it."""
    d.rectangle([ox + 8, oy + 52, ox + w - 8, oy + 88], outline=INK, width=8)
    # sawtooth roof
    d.line([(ox + 8, oy + 52), (ox + 32, oy + 34), (ox + 56, oy + 52),
            (ox + 80, oy + 34), (ox + 104, oy + 52), (ox + w - 8, oy + 52)],
           fill=INK, width=8)
    # chimney
    d.rectangle([ox + w - 30, oy + 18, ox + w - 16, oy + 52], fill=INK)
    # blast burst: radiating lines from one centre, burgundy
    cx, cy = ox + w // 2, oy + 16
    import math
    for k in range(8):
        a = math.pi * k / 4 + 0.35
        x2 = cx + int(22 * math.cos(a))
        y2 = cy + int(14 * math.sin(a))
        d.line([(cx, cy), (x2, y2)], fill=BURGUNDY, width=7)


def pic_placard(d, ox, oy, w, h):
    """Placard on a stick with crowd dots below."""
    d.line([(ox + w // 2, oy + 34), (ox + w // 2, oy + 92)],
           fill=INK, width=9)
    d.rectangle([ox + 18, oy + 8, ox + w - 18, oy + 40],
                fill=BURGUNDY, outline=INK, width=6)
    for cx in (ox + 20, ox + 48, ox + 76, ox + 104):
        d.ellipse([cx - 7, oy + 100, cx + 7, oy + 114], fill=INK)


def pic_skyline(d, ox, oy, w, h):
    """City skyline with one burgundy impact burst."""
    heights = [58, 84, 46, 70]
    bw = 26
    for i, hh in enumerate(heights):
        x0 = ox + 6 + i * 30
        d.rectangle([x0, oy + 112 - hh, x0 + bw, oy + 112], fill=INK)
    # impact burst over the tallest (2nd) building
    import math
    cx, cy = ox + 6 + 30 + 13, oy + 112 - 84 - 8
    for k in range(8):
        a = math.pi * k / 4
        x2 = cx + int(20 * math.cos(a))
        y2 = cy + int(20 * math.sin(a))
        d.line([(cx, cy), (x2, y2)], fill=BURGUNDY, width=7)


def pic_pin(d, ox, oy, w, h):
    """Map pin with a forward arrow."""
    d.ellipse([ox + 18, oy + 10, ox + 58, oy + 50], fill=BURGUNDY,
              outline=INK, width=6)
    d.ellipse([ox + 30, oy + 22, ox + 46, oy + 38], fill=PAPER)
    d.polygon([(ox + 24, oy + 44), (ox + 52, oy + 44), (ox + 38, oy + 78)],
              fill=BURGUNDY, outline=INK)
    # forward arrow
    d.line([(ox + 66, oy + 92), (ox + 116, oy + 92)], fill=INK, width=10)
    d.line([(ox + 100, oy + 78), (ox + 118, oy + 92),
            (ox + 100, oy + 106)], fill=INK, width=10)


def pic_train(d, ox, oy, w, h):
    """Train front with rail lines below."""
    d.rounded_rectangle([ox + 22, oy + 12, ox + w - 22, oy + 84],
                        radius=16, outline=INK, width=9)
    d.rectangle([ox + 34, oy + 26, ox + 56, oy + 48], fill=BURGUNDY)
    d.rectangle([ox + 72, oy + 26, ox + 94, oy + 48], fill=BURGUNDY)
    d.ellipse([ox + 34, oy + 62, ox + 46, oy + 74], fill=INK)
    d.ellipse([ox + 82, oy + 62, ox + 94, oy + 74], fill=INK)
    # rails
    d.line([(ox + 6, oy + 100), (ox + w - 6, oy + 100)], fill=INK, width=8)
    d.line([(ox + 6, oy + 114), (ox + w - 6, oy + 114)], fill=INK, width=8)
    for tx in (ox + 26, ox + 64, ox + 102):
        d.line([(tx, oy + 98), (tx, oy + 116)], fill=INK, width=6)


def pic_theatre(d, ox, oy, w, h):
    """Columned theatre facade with an arched top and steps."""
    d.arc([ox + 22, oy + 2, ox + w - 22, oy + 46], start=180, end=360,
          fill=INK, width=8)
    d.line([(ox + 22, oy + 24), (ox + w - 22, oy + 24)], fill=INK, width=8)
    for cx in (ox + 34, ox + w // 2, ox + w - 34):
        d.rectangle([cx - 7, oy + 28, cx + 7, oy + 84], fill=INK)
    d.line([(ox + 10, oy + 90), (ox + w - 10, oy + 90)], fill=INK, width=8)
    d.line([(ox + 4, oy + 102), (ox + w - 4, oy + 102)], fill=INK, width=8)
    # burgundy door
    d.rectangle([ox + w // 2 - 9, oy + 58, ox + w // 2 + 9, oy + 84],
                fill=BURGUNDY)


def pic_chip(d, ox, oy, w, h):
    """Chip resting on a foundation line."""
    d.rectangle([ox + 30, oy + 18, ox + 98, oy + 86], outline=INK, width=9)
    d.rectangle([ox + 48, oy + 36, ox + 80, oy + 68], fill=BURGUNDY)
    for py in (oy + 30, oy + 48, oy + 66):
        d.line([(ox + 16, py), (ox + 30, py)], fill=INK, width=7)
        d.line([(ox + 98, py), (ox + 112, py)], fill=INK, width=7)
    # foundation line with hatching
    d.line([(ox + 6, oy + 98), (ox + w - 6, oy + 98)], fill=INK, width=9)
    for hx in (ox + 22, ox + 52, ox + 82, ox + 108):
        d.line([(hx, oy + 98), (hx - 8, oy + 112)], fill=INK, width=6)


def pic_tent(d, ox, oy, w, h):
    """Tent with a high burgundy waterline."""
    d.polygon([(ox + 14, oy + 96), (ox + w // 2, oy + 30),
               (ox + w - 14, oy + 96)], outline=INK, width=9)
    d.line([(ox + w // 2, oy + 30), (ox + w // 2, oy + 96)],
           fill=INK, width=7)
    # high waterline, wavy, burgundy
    pts = [(ox + 4, oy + 66), (ox + 30, oy + 60), (ox + 56, oy + 66),
           (ox + 82, oy + 60), (ox + 108, oy + 66), (ox + 124, oy + 62)]
    d.line(pts, fill=BURGUNDY, width=9)
    # small wave marks below the line
    for wx in (ox + 26, ox + 70, ox + 106):
        d.line([(wx, oy + 82), (wx + 10, oy + 82)], fill=BURGUNDY, width=6)


def pic_rings(d, ox, oy, w, h):
    """Two interlinked rings beside a courthouse column."""
    d.ellipse([ox + 8, oy + 34, ox + 52, oy + 78], outline=INK, width=10)
    d.ellipse([ox + 40, oy + 34, ox + 84, oy + 78], outline=BURGUNDY,
              width=10)
    # courthouse column
    d.polygon([(ox + 98, oy + 22), (ox + 112, oy + 10),
               (ox + 126, oy + 22)], outline=INK, width=6)
    d.rectangle([ox + 104, oy + 24, ox + 120, oy + 88], fill=INK)
    d.line([(ox + 98, oy + 94), (ox + 126, oy + 94)], fill=INK, width=7)


# ---------------------------------------------------------------- layout
def main():
    img = Image.new("RGB", (W, W), PAPER)
    d = ImageDraw.Draw(img)

    f_mast = font(FONT_SERIF_B, 60 * S)
    f_date = font(FONT_SANS, 31 * S)          # 62px at 2048 (see BUILD.md)
    f_lead = font(FONT_SERIF_B, 64 * S)
    f_support = font(FONT_SANS_B, 42 * S)
    f_brief = font(FONT_SANS_B, 35 * S)
    f_label = font(FONT_SANS, 25 * S)         # support labels (see BUILD.md)
    f_small = font(FONT_SANS, 26 * S)         # dates / toll line
    f_small_b = font(FONT_SANS_B, 26 * S)     # burgundy date labels / figures

    # ---- masthead: y24 h76 (1024) -> y48 h152; shared baseline
    my = 24 * S
    base_y = my + 130
    fit(d, MARGIN, base_y, "WORLD TODAY", f_mast, 1100, "masthead title",
        anchor="ls")
    dw = text_w(f_date, "Saturday 5 December 2026")
    fit(d, RIGHT - dw, base_y, "Saturday 5 December 2026", f_date,
        1000, "masthead date", fill=BURGUNDY, anchor="ls")
    d.rectangle([MARGIN, 104 * S, RIGHT, 107 * S], fill=INK)

    # ---- lead: Papua, x32 y116 w960 h234 (1024)
    ly = 116 * S
    lead_text_w = 680 * S
    fit(d, MARGIN, ly + 12, "4 DEC", f_small_b, lead_text_w,
        "lead date", fill=BURGUNDY)
    fit(d, MARGIN, ly + 45 * S, "Papua riots kill", f_lead,
        lead_text_w, "lead headline L1")
    fit(d, MARGIN, ly + 45 * S + 63 * S, "at least 62", f_lead,
        lead_text_w, "lead headline L2")
    toll_y = ly + 45 * S + 63 * S + 74 * S
    draw_rich(d, MARGIN, toll_y, [
        ("Police toll: ", f_small, INK),
        ("62", f_small_b, INK),
        (" dead, ", f_small, INK),
        ("69", f_small_b, INK),
        (" hurt, ", f_small, INK),
        ("11,000+", f_small_b, INK),
        (" evacuated", f_small, INK),
    ], lead_text_w, "lead toll line")
    # lead illustration: New Guinea island, right-hand space
    pic_island(d, MARGIN + lead_text_w + 20 * S, ly + 29 * S,
               210 * S, 160 * S)

    # ---- supporting heroes: y366 h180 (1024), two columns
    sy = 366 * S
    supports = [
        (MARGIN, "Biggest rise since 2022 · 4 Dec",
         ["India's central", "bank lifts repo", "rate to 6%"], pic_bank),
        (COL2_X, "No radiation risk · 4 Dec",
         ["Blast kills five", "at Russia's nuclear-", "arms centre"],
         pic_blast),
    ]
    for cx, label, lines, pic in supports:
        # label at upper left; illustration upper right (64x48 at 1024)
        fit(d, cx, sy, label, f_label, COL_W - 64 * S - 12 * S,
            f"support label {label!r}", fill=BURGUNDY)
        pic(d, cx + COL_W - 64 * S, sy, 64 * S, 48 * S)
        hy = sy + 52 * S
        for i, ln in enumerate(lines):
            fit(d, cx, hy + i * 42 * S, ln, f_support, COL_W,
                f"support headline {ln!r}")
        # vertical check: last headline line must end inside the box
        last_bottom = hy + 2 * 42 * S + 42 * S
        if last_bottom > sy + 180 * S:
            raise ValueError(f"OVERFLOW support box bottom: {last_bottom}")

    # ---- briefs: rows y562/674/786/898 h100 (1024), two columns
    briefs = [
        ("4 DEC", ["Hezbollah day of", "rage grips Lebanon"], pic_placard),
        ("4 DEC", ["Russian strikes kill", "eight more in Kyiv"], pic_skyline),
        ("4 DEC", ["A year on, rebels", "advance on Uvira"], pic_pin),
        ("4 DEC", ["Kim home after", "China state visit"], pic_train),
        ("4 DEC", ["Kennedy Center to", "close for two years"], pic_theatre),
        ("4 DEC", ["Trump, TSMC break", "ground in Arizona"], pic_chip),
        ("4 DEC", ["22,500 Gaza tents", "flood; boy, 5, dies"], pic_tent),
        ("3 DEC", ["Japan: overseas", "same-sex marriage"], pic_rings),
    ]
    row_ys = [562 * S, 674 * S, 786 * S, 898 * S]
    for r, ry in enumerate(row_ys):
        for c in range(2):
            idx = r * 2 + c
            date, lines, pic = briefs[idx]
            cx = MARGIN if c == 0 else COL2_X
            tx = cx + 64 * S + 12 * S
            tw = COL_W - 64 * S - 12 * S
            pic(d, cx, ry + 18 * S, 64 * S, 64 * S)
            # date + headline moved 4px up (1024) within the row
            fit(d, tx, ry, date, f_small_b, tw,
                f"brief {idx + 1} date", fill=BURGUNDY)
            fit(d, tx, ry + 27 * S, lines[0], f_brief, tw,
                f"brief {idx + 1} headline L1")
            fit(d, tx, ry + 27 * S + 38 * S, lines[1], f_brief, tw,
                f"brief {idx + 1} headline L2")
        # thin rule between rows (not after the last row)
        if r < 3:
            d.rectangle([MARGIN, ry + 106 * S, RIGHT, ry + 107 * S],
                        fill=RULE)

    out = img.resize((1024, 1024), Image.LANCZOS)
    path = os.path.join(HERE, "entry.png")
    out.save(path, "PNG")
    data = open(path, "rb").read()
    print(f"wrote {path}")
    print(f"bytes: {len(data)}")
    print(f"sha256: {hashlib.sha256(data).hexdigest()}")
    print(f"size: {out.size}, mode: {out.mode}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
