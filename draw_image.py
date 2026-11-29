#!/usr/bin/env python3
"""Draw a newspaper front page summing up the world news of
Sunday 29 November 2026, and save it as entry.png (1024x1024).

Everything is drawn with Pillow primitives: no photos, no network,
no external assets. Deterministic: same input, same bytes.

Stories (all checked against live wire reports on 29 Nov 2026):
- LEAD: Spain votes in a snap general election (polls 09:00-20:00 CET,
  38.7m eligible; PP 31.5%, PSOE 29%, Vox ~18% in the final El Pais
  polling average; PP+Vox projected ~190 of 350 seats).
- TAIWAN: local election final count confirmed early 29 Nov (CEC):
  KMT 11, DPP 10, independent 1 of 22 mayor/county races; nuclear
  referendum passes 7,434,677 yes to 4,557,768 no.
- UKRAINE: Russian drone strikes kill at least 10 civilians on
  Saturday (7 in Nizhyn); Russia claims 1,246 Ukrainian drones
  downed overnight (AP).
- UNITED STATES: magnitude 5.0 quake off Manhattan Beach, LA,
  Saturday 09:30 PT - biggest in LA since 2014; 40+ aftershocks,
  no major damage (USGS via CNN).
- SPORT: Davis Cup final today, Spain v holders Italy in Bologna,
  2pm UK time (Reuters).
- SPORT: All Blacks beat England 26-8 for Nations Championship
  third place at Twickenham; Wales beat Japan 40-10 on Sunday
  (Reuters / Fiji Village).
- ENGLAND: Brentford beat Manchester United 4-0 at Old Trafford
  on Saturday, Pochettino's home debut (Reuters).
"""

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
OUT = "entry.png"

SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

PAPER = (247, 243, 233)
INK = (22, 22, 22)
NAVY = (20, 33, 61)
GOLD = (198, 154, 52)
RED = (178, 34, 34)
GREY = (90, 90, 90)


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, max_w):
    """Greedy word wrap to a pixel width; returns a list of lines."""
    lines, cur = [], ""
    for word in text.split(" "):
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


def para(draw, x, y, text, fnt, max_w, fill=INK, leading=4):
    """Draw wrapped text, return y just below the last line."""
    for line in wrap(draw, text, fnt, max_w):
        draw.text((x, y), line, font=fnt, fill=fill)
        y += fnt.size + leading
    return y


def rule(draw, x, y, w, color=INK, thick=2):
    draw.rectangle([x, y, x + w, y + thick - 1], fill=color)


def icon_vote(d, x, y, s):
    """Ballot paper with a tick, on a red square."""
    d.rectangle([x, y, x + s, y + s], fill=(178, 34, 34))
    d.rectangle([x + s * 0.24, y + s * 0.16, x + s * 0.76, y + s * 0.84],
                fill=(250, 250, 245))
    d.line([x + s * 0.33, y + s * 0.55, x + s * 0.46, y + s * 0.68,
            x + s * 0.70, y + s * 0.32], fill=(38, 84, 66), width=9)


def icon_rocket(d, x, y, s):
    """Missile rising."""
    d.rectangle([x, y, x + s, y + s], fill=(90, 40, 40))
    d.polygon([(x + s * 0.50, y + s * 0.10), (x + s * 0.64, y + s * 0.32),
               (x + s * 0.36, y + s * 0.32)], fill=(250, 250, 245))
    d.rectangle([x + s * 0.36, y + s * 0.32, x + s * 0.64, y + s * 0.66],
                fill=(250, 250, 245))
    d.polygon([(x + s * 0.36, y + s * 0.66), (x + s * 0.24, y + s * 0.82),
               (x + s * 0.36, y + s * 0.74)], fill=(250, 204, 21))
    d.polygon([(x + s * 0.64, y + s * 0.66), (x + s * 0.76, y + s * 0.82),
               (x + s * 0.64, y + s * 0.74)], fill=(250, 204, 21))
    d.ellipse([x + s * 0.44, y + s * 0.20, x + s * 0.56, y + s * 0.32],
              fill=(52, 68, 96))
    for i, fy in enumerate((0.72, 0.80, 0.88)):
        d.line([x + s * (0.42 + 0.06 * i), y + s * fy,
                x + s * (0.58 - 0.06 * i), y + s * fy],
               fill=(250, 150, 60), width=3)


def icon_quake(d, x, y, s):
    """Cracked ground under a shaking building."""
    d.rectangle([x, y, x + s, y + s], fill=(52, 68, 96))
    # building
    d.rectangle([x + s * 0.30, y + s * 0.18, x + s * 0.70, y + s * 0.62],
                fill=(250, 250, 245))
    for wy in (0.28, 0.40, 0.52):
        d.rectangle([x + s * 0.36, y + s * wy, x + s * 0.46, y + s * (wy + 0.06)],
                    fill=(52, 68, 96))
        d.rectangle([x + s * 0.54, y + s * wy, x + s * 0.64, y + s * (wy + 0.06)],
                    fill=(52, 68, 96))
    # crack zig-zag through the ground
    crack = [(x + s * 0.10, y + s * 0.66), (x + s * 0.30, y + s * 0.74),
             (x + s * 0.45, y + s * 0.68), (x + s * 0.62, y + s * 0.78),
             (x + s * 0.78, y + s * 0.70), (x + s * 0.92, y + s * 0.76)]
    d.line(crack, fill=(250, 204, 21), width=5, joint="curve")
    d.line([x + s * 0.30, y + s * 0.74, x + s * 0.34, y + s * 0.88],
           fill=(250, 204, 21), width=4)
    d.line([x + s * 0.62, y + s * 0.78, x + s * 0.58, y + s * 0.90],
           fill=(250, 204, 21), width=4)


def icon_tennis(d, x, y, s):
    """Tennis ball."""
    d.rectangle([x, y, x + s, y + s], fill=(38, 84, 66))
    d.ellipse([x + s * 0.12, y + s * 0.12, x + s * 0.88, y + s * 0.88],
              fill=(204, 224, 80))
    d.arc([x + s * 0.30, y + s * 0.05, x + s * 0.95, y + s * 0.95],
          300, 60, fill=(250, 250, 245), width=5)
    d.arc([x + s * 0.05, y + s * 0.05, x + s * 0.70, y + s * 0.95],
          120, 240, fill=(250, 250, 245), width=5)


def icon_rugby(d, x, y, s):
    """Rugby ball."""
    d.rectangle([x, y, x + s, y + s], fill=(20, 33, 61))
    d.ellipse([x + s * 0.08, y + s * 0.28, x + s * 0.92, y + s * 0.72],
              fill=(250, 250, 245))
    d.line([x + s * 0.32, y + s * 0.50, x + s * 0.68, y + s * 0.50],
           fill=(20, 33, 61), width=5)
    for lx in (0.38, 0.46, 0.54, 0.62):
        d.line([x + s * lx, y + s * 0.42, x + s * lx, y + s * 0.58],
               fill=(20, 33, 61), width=3)


def icon_soccer(d, x, y, s):
    """Football."""
    d.rectangle([x, y, x + s, y + s], fill=(96, 62, 32))
    d.ellipse([x + s * 0.12, y + s * 0.12, x + s * 0.88, y + s * 0.88],
              fill=(250, 250, 245))
    d.polygon([(x + s * 0.50, y + s * 0.38), (x + s * 0.62, y + s * 0.47),
               (x + s * 0.57, y + s * 0.62), (x + s * 0.43, y + s * 0.62),
               (x + s * 0.38, y + s * 0.47)], fill=(22, 22, 22))
    # short seams from each pentagon vertex toward the rim
    for (vx, vy, sx, sy) in ((0.50, 0.38, 0.50, 0.24),
                             (0.62, 0.47, 0.74, 0.42),
                             (0.57, 0.62, 0.66, 0.74),
                             (0.43, 0.62, 0.34, 0.74),
                             (0.38, 0.47, 0.26, 0.42)):
        d.line([x + s * vx, y + s * vy, x + s * sx, y + s * sy],
               fill=(22, 22, 22), width=2)


def ballot_scene(d, x, y, w, h):
    """Lead illustration: a ballot box in Spain's red and gold,
    a ballot paper dropping in, under a morning sky."""
    d.rectangle([x, y, x + w, y + h], fill=(52, 68, 96))
    # sun (a circle)
    scx, scy, sr = x + w * 0.86, y + 24, 24
    d.ellipse([scx - sr, scy - sr, scx + sr, scy + sr], fill=(250, 204, 21))
    # distant city skyline
    for i, (bx, bw, bh) in enumerate(((0.02, 0.10, 0.34), (0.14, 0.08, 0.48),
                                      (0.24, 0.12, 0.30), (0.62, 0.10, 0.42),
                                      (0.74, 0.09, 0.28))):
        d.rectangle([x + w * bx, y + h * (0.86 - bh), x + w * (bx + bw),
                     y + h * 0.86], fill=(38, 50, 74))
    # ballot box: red body, gold band, black lid with a slot
    bx0, by0, bw, bh = x + w * 0.38, y + h * 0.34, w * 0.24, h * 0.52
    d.rectangle([bx0, by0, bx0 + bw, by0 + bh], fill=(178, 34, 34))
    d.rectangle([bx0, by0, bx0 + bw, by0 + bh * 0.22], fill=(250, 204, 21))
    d.rectangle([bx0 - w * 0.02, by0 - h * 0.05, bx0 + bw + w * 0.02,
                 by0], fill=(22, 22, 22))
    # ballot paper sliding into the slot, with a tick
    px0, py0 = bx0 + bw * 0.30, by0 - h * 0.30
    d.polygon([(px0, py0), (px0 + bw * 0.40, py0),
               (px0 + bw * 0.40, by0 + h * 0.02),
               (px0, by0 + h * 0.02)], fill=(250, 250, 245))
    d.line([px0 + bw * 0.08, by0 - h * 0.20, px0 + bw * 0.16, by0 - h * 0.12,
            px0 + bw * 0.34, by0 - h * 0.25], fill=(38, 84, 66), width=6)
    # queue of voters: simple figures standing on the street
    for i, fx in enumerate((0.08, 0.16, 0.24, 0.68, 0.76, 0.84)):
        cx = x + w * fx
        d.ellipse([cx - 9, y + h * 0.60, cx + 9, y + h * 0.60 + 18],
                  fill=(250, 248, 240) if i % 2 == 0 else (200, 200, 195))
        d.rectangle([cx - 10, y + h * 0.60 + 18, cx + 10, y + h * 0.86],
                    fill=(250, 248, 240) if i % 2 == 0 else (200, 200, 195))
    # street
    d.rectangle([x, y + h * 0.86, x + w, y + h], fill=(60, 60, 62))


def story_card(d, x, y, w, h, kicker, headline, summary, icon, color):
    d.rectangle([x, y, x + w, y + h], outline=(190, 185, 172), width=2)
    icon(d, x + 10, y + 10, h - 20)
    tx = x + h + 6
    tw = w - h - 16
    d.text((tx, y + 8), kicker, font=font(SANS_B, 15), fill=color)
    yy = para(d, tx, y + 30, headline, font(SERIF_B, 21), tw, leading=2)
    para(d, tx, yy + 2, summary, font(SANS, 15), tw, fill=(60, 60, 60), leading=2)


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    d.rectangle([14, 14, W - 15, H - 15], outline=INK, width=3)

    # ---- Masthead ----
    d.rectangle([28, 28, W - 28, 138], fill=NAVY)
    d.text((W // 2, 40), "THE WORLD TODAY", font=font(SERIF_B, 58),
           fill=(250, 248, 240), anchor="ma")
    d.text((W // 2, 106), "SUNDAY  ·  29 NOVEMBER 2026", font=font(SANS_B, 24),
           fill=GOLD, anchor="ma")
    rule(d, 28, 146, W - 56, GOLD, 3)

    # ---- Lead story ----
    d.text((28, 160), "LEAD STORY  ·  SPAIN", font=font(SANS_B, 19), fill=RED)
    para(d, 28, 184, "SPAIN GOES TO THE POLLS",
         font(SERIF_B, 44), W - 56, leading=2)
    para(d, 28, 238,
         "Snap election could end eight years of Socialist rule - "
         "38.7m vote today",
         font(SANS, 20), W - 56, fill=(50, 50, 50), leading=3)
    ballot_scene(d, 28, 272, W - 56, 128)
    d.text((28, 404), "A ballot box in Madrid - Spain's snap general election",
           font=font(SANS, 13), fill=GREY)
    para(d, 28, 422,
         "The People's Party leads the final polls on 31.5%, ahead of "
         "the Socialists on 29% and Vox on 18%; the PP and Vox are "
         "projected to win about 190 of the 350 seats in Congress.",
         font(SANS, 16), W - 56, fill=(50, 50, 50), leading=3)

    rule(d, 28, 478, W - 56, INK, 2)
    rule(d, 28, 483, W - 56, INK, 1)

    # ---- Story grid: 2 columns x 3 rows ----
    cards = [
        ("TAIWAN", "KMT WINS 11 OF 22; NUCLEAR VOTE PASSES",
         "Final count confirmed early today: KMT 11, DPP 10, one "
         "independent; referendum 7.43m yes to 4.56m no",
         icon_vote, (178, 34, 34)),
        ("UKRAINE", "10 KILLED IN DRONE STRIKES",
         "Russian drones kill at least 10 civilians; 7 die in Nizhyn; "
         "Moscow claims 1,246 Ukrainian drones downed",
         icon_rocket, (90, 40, 40)),
        ("UNITED STATES", "LA SHAKEN BY 5.0 QUAKE",
         "Biggest Los Angeles quake since 2014 hits off Manhattan "
         "Beach; 40 aftershocks, no major damage",
         icon_quake, (52, 68, 96)),
        ("SPORT", "DAVIS CUP FINAL TODAY",
         "Spain face holders Italy in Bologna at 2pm; Alcaraz leads "
         "Spain after a 2-0 semi-final win over Britain",
         icon_tennis, (38, 84, 66)),
        ("SPORT", "ALL BLACKS TAKE THIRD",
         "New Zealand beat England 26-8 at Twickenham; Mo'unga kicks "
         "16 points; Wales crush Japan 40-10",
         icon_rugby, (20, 33, 61)),
        ("ENGLAND", "BRENTFORD ROUT UNITED 4-0",
         "Pochettino's home debut ends in a horror show; Wilson "
         "scores twice; United 19th in the table",
         icon_soccer, (96, 62, 32)),
    ]
    cw, ch, gap = 474, 132, 12
    x0, y0 = 28, 500
    for i, (kick, head, summ, icon, color) in enumerate(cards):
        cx = x0 + (i % 2) * (cw + gap)
        cy = y0 + (i // 2) * (ch + gap)
        story_card(d, cx, cy, cw, ch, kick, head, summ, icon, color)

    # ---- Footer ----
    rule(d, 28, 950, W - 56, INK, 2)
    d.text((28, 960),
           "ALSO: Macy's 100th parade marched Saturday, a day late "
           "after the Thanksgiving storm",
           font=font(SANS_B, 14), fill=INK)
    d.text((28, 986), "One day's news, in one picture  ·  Wire reports, 29 November 2026",
           font=font(SANS, 13), fill=GREY)

    img.save(OUT, "PNG", optimize=True)
    print("wrote", OUT, img.size)


if __name__ == "__main__":
    main()
