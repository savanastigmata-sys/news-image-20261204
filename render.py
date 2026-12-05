"""Render the front page for Friday 4 December 2026 (1024 x 1024 PNG).

A newspaper-style summary of the day's world news, drawn entirely with
Pillow primitives in this file. No photographs, no downloaded images, no
network: every picture element is original line art drawn below.

Stories (all reported Friday 4 December 2026, sources AP / Reuters):
  1. Papua unrest, Indonesia - police say 62 dead, 39 in Wamena.
  2. Blast at Russia's Sarov nuclear centre - 5 dead, no radiation leak.
  3. Gaza stabilisation force could enter in 30-60 days, Board of Peace.
  4. Philippine vice president testifies at her impeachment trial.
  5. UN conference: humans must keep control of weapons as AI spreads.
  Briefs: Gonzalez home in Caracas; shipping carbon talks end with no
  deal; Sydney hits 39C in its first summer heatwave.

Run:  python3 render.py        (writes entry.png next to this file)
"""

import hashlib
import os

from PIL import Image, ImageDraw, ImageFont

W = H = 1024
PAPER = (248, 244, 233)
INK = (24, 24, 24)
RED = (168, 30, 30)
BLUE = (23, 69, 110)
GREY = (96, 92, 80)
FAINT = (226, 220, 203)

SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, max_w):
    """Greedy word wrap; returns a list of lines that fit max_w."""
    lines, cur = [], ""
    for word in text.split():
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def text_block(draw, lines, x, y, fnt, fill, leading, align="left", width=None):
    """Draw lines starting at (x, y); returns the y after the last line."""
    for line in lines:
        lx = x
        if align == "center" and width is not None:
            lx = x + (width - draw.textlength(line, font=fnt)) / 2
        draw.text((lx, y), line, font=fnt, fill=fill)
        y += leading
    return y


def rule(draw, x0, y, x1, fill=INK, width=3):
    draw.line([(x0, y), (x1, y)], fill=fill, width=width)


def draw_papua_map(draw, x0, y0, x1, y1):
    """Stylised map of the island of New Guinea with the toll marked."""
    # Simplified island outline, fitted into the box.
    pts = [
        (0.03, 0.42), (0.08, 0.28), (0.16, 0.18), (0.24, 0.20),
        (0.30, 0.30), (0.34, 0.44), (0.42, 0.42), (0.48, 0.30),
        (0.58, 0.22), (0.68, 0.20), (0.78, 0.26), (0.88, 0.34),
        (0.97, 0.44), (0.93, 0.56), (0.84, 0.62), (0.72, 0.60),
        (0.62, 0.68), (0.50, 0.72), (0.40, 0.82), (0.30, 0.78),
        (0.22, 0.66), (0.12, 0.60), (0.05, 0.54),
    ]
    bw, bh = x1 - x0, y1 - y0
    poly = [(x0 + px * bw, y0 + py * bh) for px, py in pts]
    draw.polygon(poly, fill=(214, 228, 222), outline=BLUE, width=3)
    # Wamena marker (highlands, centre of the island).
    wx, wy = x0 + 0.52 * bw, y0 + 0.44 * bh
    draw.ellipse([wx - 11, wy - 11, wx + 11, wy + 11], fill=RED)
    draw.ellipse([wx - 20, wy - 20, wx + 20, wy + 20], outline=RED, width=3)
    # Jayapura marker (north coast).
    jx, jy = x0 + 0.86 * bw, y0 + 0.30 * bh
    draw.ellipse([jx - 7, jy - 7, jx + 7, jy + 7], fill=BLUE)
    return (wx, wy), (jx, jy)


def draw_atom(draw, cx, cy, r, color):
    """Nucleus with two elliptical orbits."""
    draw.ellipse([cx - r, cy - r * 0.62, cx + r, cy + r * 0.62],
                 outline=color, width=3)
    draw.ellipse([cx - r * 0.62, cy - r, cx + r * 0.62, cy + r],
                 outline=color, width=3)
    draw.ellipse([cx - 6, cy - 6, cx + 6, cy + 6], fill=color)


def draw_peace(draw, cx, cy, r, color):
    """Peace sign: circle, vertical bar, two diagonals."""
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], outline=color, width=4)
    draw.line([(cx, cy - r), (cx, cy + r)], fill=color, width=4)
    draw.line([(cx, cy), (cx - r * 0.72, cy + r * 0.72)], fill=color, width=4)
    draw.line([(cx, cy), (cx + r * 0.72, cy + r * 0.72)], fill=color, width=4)


def draw_court(draw, x0, y0, x1, y1, color):
    """Courthouse: pediment triangle, three columns, base."""
    mid = (x0 + x1) / 2
    draw.polygon([(x0, y0 + 26), (x1, y0 + 26), (mid, y0)], fill=color)
    for i in range(3):
        cx = x0 + (i + 0.5) * (x1 - x0) / 3
        draw.rectangle([cx - 8, y0 + 34, cx + 8, y1 - 14], fill=color)
    draw.rectangle([x0, y1 - 14, x1, y1 - 6], fill=color)
    draw.rectangle([x0 - 6, y1 - 6, x1 + 6, y1], fill=color)


def draw_robot(draw, cx, cy, r, color):
    """Robot head with antenna, eyes and mouth grille."""
    draw.line([(cx, cy - r - 16), (cx, cy - r)], fill=color, width=4)
    draw.ellipse([cx - 6, cy - r - 24, cx + 6, cy - r - 12], fill=color)
    draw.rounded_rectangle([cx - r, cy - r, cx + r, cy + r * 0.8],
                           radius=12, outline=color, width=4)
    draw.rectangle([cx - r * 0.55, cy - r * 0.35, cx - r * 0.15, cy + r * 0.05],
                   fill=color)
    draw.rectangle([cx + r * 0.15, cy - r * 0.35, cx + r * 0.55, cy + r * 0.05],
                   fill=color)
    for i in range(3):
        gx = cx - r * 0.4 + i * r * 0.4
        draw.line([(gx, cy + r * 0.45), (gx, cy + r * 0.6)], fill=color, width=3)


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # --- top red rule -------------------------------------------------
    d.rectangle([0, 0, W, 12], fill=RED)

    # --- masthead ------------------------------------------------------
    f_mast = font(SERIF_B, 96)
    f_date = font(SANS_B, 36)
    f_tag = font(SANS, 22)
    title = "THE WORLD"
    tw = d.textlength(title, font=f_mast)
    d.text(((W - tw) / 2, 26), title, font=f_mast, fill=INK)
    rule(d, 40, 138, W - 40, width=4)
    date = "FRIDAY  •  4 DECEMBER 2026"
    dw = d.textlength(date, font=f_date)
    d.text(((W - dw) / 2, 150), date, font=f_date, fill=RED)
    tag = "THE DAY'S WORLD NEWS — IN ONE PAGE"
    tgw = d.textlength(tag, font=f_tag)
    d.text(((W - tgw) / 2, 196), tag, font=f_tag, fill=GREY)
    rule(d, 40, 232, W - 40, width=3)

    # --- lead story: Papua ---------------------------------------------
    f_kick = font(SANS_B, 26)
    f_head = font(SANS_B, 48)
    f_sub = font(SANS, 27)
    lx, lw = 44, 560
    y = 254
    d.text((lx, y), "INDONESIA  —  PAPUA", font=f_kick, fill=RED)
    y += 40
    head = wrap(d, "62 DEAD AS PAPUA UNREST SPREADS", f_head, lw)
    y = text_block(d, head[:2], lx, y, f_head, INK, 56)
    y += 8
    sub = wrap(d, "Police say 39 were killed in Wamena; 69 hurt "
                  "and 11,111 displaced.", f_sub, lw)
    y = text_block(d, sub, lx, y, f_sub, INK, 36)

    # lead illustration: map, right side
    mx0, my0, mx1, my1 = 640, 250, 984, 470
    d.rectangle([mx0 - 8, my0 - 8, mx1 + 8, my1 + 8], outline=GREY, width=2)
    (wx, wy), (jx, jy) = draw_papua_map(d, mx0, my0, mx1, my1)
    f_lab = font(SANS_B, 22)
    d.text((wx + 26, wy + 6), "WAMENA", font=f_lab, fill=RED)
    d.text((jx - 108, jy - 34), "JAYAPURA", font=f_lab, fill=BLUE)
    f_cap = font(SANS, 20)
    cap = "Papua region, Indonesia"
    d.text((mx0, my1 + 14), cap, font=f_cap, fill=GREY)

    rule(d, 40, 516, W - 40, width=3)

    # --- section label ---------------------------------------------------
    f_sec = font(SANS_B, 24)
    d.text((44, 530), "THE DAY'S OTHER NEWS", font=f_sec, fill=BLUE)
    rule(d, 44, 562, W - 40, fill=BLUE, width=2)

    # --- 2 x 2 grid ------------------------------------------------------
    f_ghead = font(SANS_B, 32)
    f_gsub = font(SANS, 21)
    cells = [
        ("SAROV, RUSSIA", "BLAST KILLS 5 AT NUCLEAR CENTRE",
         "Officials say no radiation leaked", "atom", RED),
        ("GAZA", "PEACE FORCE 'IN 30–60 DAYS'",
         "Board of Peace chief tells AP", "peace", BLUE),
        ("PHILIPPINES", "VICE PRESIDENT AT IMPEACHMENT TRIAL",
         "Testifies over unexplained wealth", "court", INK),
        ("UNITED NATIONS", "HUMANS MUST CONTROL WEAPONS",
         "UN: keep AI off the trigger", "robot", RED),
    ]
    gx0, gy0 = 44, 580
    cw, ch = 468, 138
    for i, (kick, head_txt, sub_txt, pic, col) in enumerate(cells):
        cx = gx0 + (i % 2) * (cw + 4)
        cy = gy0 + (i // 2) * (ch + 8)
        # pictogram on the left
        px, py = cx + 8, cy + 18
        if pic == "atom":
            draw_atom(d, px + 34, py + 30, 30, col)
        elif pic == "peace":
            draw_peace(d, px + 34, py + 30, 30, col)
        elif pic == "court":
            draw_court(d, px + 2, py + 4, px + 66, py + 56, col)
        else:
            draw_robot(d, px + 34, py + 30, 28, col)
        tx = cx + 92
        d.text((tx, cy), kick, font=font(SANS_B, 20), fill=col)
        lines = wrap(d, head_txt, f_ghead, cw - 100)
        yy = text_block(d, lines[:2], tx, cy + 26, f_ghead, INK, 36)
        sub_lines = wrap(d, sub_txt, f_gsub, cw - 100)
        d.text((tx, yy + 2), sub_lines[0], font=f_gsub, fill=GREY)

    rule(d, 40, 872, W - 40, width=3)

    # --- footer briefs ---------------------------------------------------
    f_bkick = font(SANS_B, 24)
    f_brief = font(SANS, 24)
    d.text((44, 886), "ALSO TODAY", font=f_bkick, fill=RED)
    briefs = [
        "González home in Caracas after two years in exile",
        "Shipping carbon-price talks end with no deal",
        "Sydney hits 39°C in its first summer heatwave",
    ]
    y = 918
    for b in briefs:
        d.text((44, y), "•  " + b, font=f_brief, fill=INK)
        y += 29
    f_src = font(SANS, 17)
    src = "Reported Friday 4 December 2026  •  Sources: AP, Reuters"
    sw = d.textlength(src, font=f_src)
    d.text(((W - sw) / 2, 1004), src, font=f_src, fill=GREY)

    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
    img.save(out, format="PNG", optimize=True)
    data = open(out, "rb").read()
    print("wrote", out)
    print("bytes:", len(data))
    print("sha256:", hashlib.sha256(data).hexdigest())
    print("size:", img.size)


if __name__ == "__main__":
    main()
