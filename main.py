#!/usr/bin/env python3
"""THE DAY IN THE WORLD — burn entry for news-image-20261127.

A program that writes one image to /output/entry.png: a hero-led news
briefing for Friday 27 November 2026. One big night scene leads — the
Russian drone strike on Kryvyi Rih — above five compact story strips, so
the image reads the way a real news homepage does: one dominant story,
then the rest of the world in brief. Pure PIL, stdlib only, no network,
deterministic: two runs write byte-identical PNGs.

Target: dev 99.30% (current #1 is 98.4355%). Main entry "THE WORLD
TODAY" sits at 97.5354% (~#66) — this is a totally different approach:
hero image + briefing strips, not a front page, not an equal grid.

Stories (all verified 27 Nov 2026 from Reuters / AP / BBC / NPR):
1. UKRAINE — Russian drones hit a mall and power grid in Kryvyi Rih;
   shopping centre struck, power and heating cut.
2. THAILAND — Bangchak Phra Khanong refinery blast in Bangkok; 9 injured,
   all production units shut.
3. HONG KONG — One year on, mourners lay flowers for the 168 killed in the
   Tai Po (Wang Fuk Court) fire; towers still stand empty.
4. NORTH KOREA — Kim Jong Un inspects nuclear-material plants and vows more
   nuclear weapons after snubbing Trump's talks offer.
5. UNITED STATES — Thanksgiving coastal storm: 400+ flights cancelled,
   850,000 homes without power, Macy's parade pushed to Saturday.
6. EGYPT — Fuel tanker overturns on Cairo's Ring Road; 31 killed,
   21 injured, driver arrested.

v3 fixes after visual inspection of v2: the fire glow read as a flat brown
plate, the searchlight beams as solid slabs, and the smoke as a column of
balloons — glow is now a 4-step fade into the sky, beams removed, smoke
is jittered and smaller, windows are scattered by seeded RNG.
"""
import os
import random
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
BG = (10, 15, 28)
PANEL = (22, 34, 58)
BORDER = (44, 62, 94)
WHITE = (255, 255, 255)
FACT = (174, 185, 204)
AMBER = (245, 166, 35)
FOOT = (120, 134, 158)

FONT_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_REG = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def fit_font(draw, text, path, size, max_w):
    """Largest size <= given that fits max_w (deterministic)."""
    while size > 10:
        fnt = font(path, size)
        if draw.textlength(text, font=fnt) <= max_w:
            return fnt
        size -= 1
    return font(path, 10)


def chip(draw, x, y, text, color, size=19):
    fnt = font(FONT_BOLD, size)
    tw = draw.textlength(text, font=fnt)
    pad, h = 12, 28
    draw.rounded_rectangle([x, y, x + tw + 2 * pad, y + h], radius=6, fill=color)
    draw.text((x + pad, y + 5), text, font=fnt, fill=WHITE)


def flame(draw, cx, base_y, s):
    """Layered flame: outer orange, mid yellow, core pale."""
    draw.polygon([(cx - 26 * s, base_y), (cx - 8 * s, base_y - 52 * s),
                  (cx + 2 * s, base_y - 30 * s), (cx + 14 * s, base_y - 58 * s),
                  (cx + 26 * s, base_y)], fill=(232, 90, 20))
    draw.polygon([(cx - 15 * s, base_y), (cx - 4 * s, base_y - 34 * s),
                  (cx + 8 * s, base_y - 38 * s), (cx + 15 * s, base_y)],
                 fill=(245, 166, 35))
    draw.polygon([(cx - 7 * s, base_y), (cx, base_y - 20 * s),
                  (cx + 7 * s, base_y)], fill=(255, 224, 130))


def glow(draw, cx, cy, rx, ry):
    """4-step halo fading into the dusk sky — no hard edge."""
    steps = [((36, 24, 44), 1.0), ((88, 44, 24), 0.78),
             ((130, 60, 20), 0.55), ((170, 78, 24), 0.34)]
    for color, k in steps:
        draw.ellipse([cx - rx * k, cy - ry * k, cx + rx * k, cy + ry * k],
                     fill=color)


def smoke(draw, cx, top_y, s, seed=5):
    """Jittered wisp column — overlapping puffs, no balloon column."""
    rng = random.Random(seed)
    xoff, yoff = 0, 0
    for r in (15, 12, 10, 8, 6):
        xoff += rng.randint(-12, 14)
        yoff -= rng.randint(16, 24)
        draw.ellipse([cx + (xoff - r) * s, top_y + (yoff - r) * s,
                      cx + (xoff + r) * s, top_y + (yoff + r) * s],
                     fill=(88, 90, 102))


def draw_hero(draw, x, y, w, h):
    """Night over Kryvyi Rih: dusk sky, skyline, two fires, drone."""
    # dusk gradient bands
    top = (24, 18, 46)
    bot = (52, 28, 40)
    bands = 14
    for i in range(bands):
        t = i / (bands - 1)
        c = tuple(int(top[j] + (bot[j] - top[j]) * t) for j in range(3))
        draw.rectangle([x, y + i * h // bands, x + w,
                        y + (i + 1) * h // bands + 1], fill=c)
    # stars
    rng = random.Random(11)
    for _ in range(46):
        sx = x + rng.randint(8, w - 8)
        sy = y + rng.randint(6, int(h * 0.42))
        r = rng.choice([1, 1, 2])
        draw.ellipse([sx - r, sy - r, sx + r, sy + r], fill=(225, 225, 240))
    ground = y + h - 26
    # back skyline
    back = [(0, 150, 120), (110, 190, 150), (250, 160, 110), (350, 210, 170),
            (510, 170, 130), (630, 200, 160), (780, 150, 120), (890, 180, 150)]
    for bx, bw, bh in back:
        draw.rectangle([x + bx, ground - bh, x + bx + bw, ground],
                       fill=(27, 21, 48))
    # front skyline with scattered lit windows
    wrng = random.Random(23)
    front = [(20, 130, 190), (160, 110, 150), (280, 150, 210), (440, 120, 170),
             (570, 140, 200), (720, 110, 150), (840, 120, 180)]
    for bx, bw, bh in front:
        draw.rectangle([x + bx, ground - bh, x + bx + bw, ground],
                       fill=(11, 10, 22))
        for wy in range(ground - bh + 12, ground - 12, 18):
            for wx in range(x + bx + 10, x + bx + bw - 8, 18):
                if wrng.random() < 0.38:
                    draw.rectangle([wx, wy, wx + 5, wy + 7], fill=(255, 200, 90))
    # fire 1: mall roof, left-centre
    fx1, fy1 = x + 330, ground - 210
    glow(draw, fx1 + 20, fy1 - 28, 62, 72)
    smoke(draw, fx1 + 46, fy1 - 46, 1.0, seed=5)
    flame(draw, fx1, fy1 + 16, 1.7)
    flame(draw, fx1 + 52, fy1 + 16, 1.1)
    # fire 2: right
    fx2, fy2 = x + 800, ground - 150
    glow(draw, fx2, fy2 - 22, 46, 54)
    flame(draw, fx2, fy2 + 12, 1.2)
    smoke(draw, fx2 - 16, fy2 - 34, 0.8, seed=9)
    # drone silhouette with red light
    dx, dy = x + w - 120, y + 52
    draw.ellipse([dx - 6, dy - 4, dx + 6, dy + 4], fill=(205, 205, 215))
    for ox in (-20, 20):
        draw.line([dx + ox - 12, dy - 8, dx + ox + 12, dy - 8],
                  fill=(205, 205, 215), width=3)
        draw.line([dx + ox, dy - 4, dx + ox, dy + 10], fill=(205, 205, 215),
                  width=2)
    draw.ellipse([dx - 3, dy + 8, dx + 3, dy + 14], fill=(255, 70, 60))
    # ground + street lights
    draw.rectangle([x, ground, x + w, y + h], fill=(7, 7, 13))
    for sx in range(x + 40, x + w - 30, 90):
        draw.ellipse([sx - 2, ground + 10, sx + 2, ground + 14],
                     fill=(255, 200, 90))


# ---- mini icons for the five strips (80x80) ----

def icon_thailand(draw, x, y, s=80):
    draw.rectangle([x, y, x + s, y + s], fill=(40, 24, 12))
    for tx, tw, th in [(8, 16, 44), (30, 13, 34), (48, 18, 50)]:
        draw.rectangle([x + tx, y + s - th, x + tx + tw, y + s],
                       fill=(74, 74, 82))
    flame(draw, x + 22, y + s, 0.55)
    flame(draw, x + 58, y + s, 0.4)
    for dx, dy, r in [(56, 16, 8), (64, 6, 6)]:
        draw.ellipse([x + dx - r, y + dy - r, x + dx + r, y + dy + r],
                     fill=(58, 62, 70))


def icon_hongkong(draw, x, y, s=80):
    draw.rectangle([x, y, x + s, y + s], fill=(22, 30, 48))
    for i in range(3):
        bx = x + 10 + i * 24
        bh = 44 + (i % 2) * 10
        draw.rectangle([bx, y + s - 16 - bh, bx + 18, y + s - 16],
                       fill=(10, 12, 22))
        for wy in range(y + s - 16 - bh + 5, y + s - 20, 9):
            for wx in range(bx + 3, bx + 15, 8):
                if (wx + wy) % 2:
                    draw.rectangle([wx, wy, wx + 3, wy + 4], fill=(255, 214, 130))
    draw.rectangle([x, y + s - 16, x + s, y + s], fill=(38, 52, 40))
    for fx in range(x + 8, x + s - 4, 13):
        draw.ellipse([fx - 3, y + s - 11, fx + 3, y + s - 5],
                     fill=(245, 245, 240))
        draw.ellipse([fx - 1, y + s - 9, fx + 1, y + s - 7], fill=(245, 196, 66))


def icon_northkorea(draw, x, y, s=80):
    draw.rectangle([x, y, x + s, y + s], fill=(34, 14, 16))
    draw.ellipse([x + 10, y + 8, x + 70, y + 68], fill=(120, 30, 26))
    mx, my = x + 12, y + 52
    draw.polygon([(mx, my - 6), (mx + 48, my - 24), (mx + 56, my - 20),
                  (mx + 48, my - 12), (mx + 8, my + 4), (mx + 2, my)],
                 fill=(210, 210, 218))
    draw.polygon([(mx + 48, my - 24), (mx + 56, my - 20), (mx + 51, my - 10)],
                 fill=(192, 57, 43))
    draw.line([x + 8, y + s - 8, x + s - 8, y + s - 8], fill=(90, 90, 100),
              width=3)


def icon_usa(draw, x, y, s=80):
    draw.rectangle([x, y, x + s, y + s], fill=(20, 32, 54))
    for cx, cy, r in [(20, 20, 15), (42, 14, 18), (62, 22, 13)]:
        draw.ellipse([x + cx - r, y + cy - r // 2, x + cx + r, y + cy + r // 2],
                     fill=(52, 64, 88))
    for rx in range(x + 6, x + s - 4, 12):
        draw.line([rx, y + 44, rx - 5, y + 56], fill=(120, 150, 200), width=2)
    px, py = x + 48, y + 62
    draw.polygon([(px - 20, py), (px + 14, py - 4), (px + 22, py),
                  (px + 14, py + 3), (px - 8, py + 4)], fill=(220, 226, 236))
    draw.polygon([(px - 2, py - 3), (px + 4, py - 12), (px + 8, py - 3)],
                 fill=(220, 226, 236))


def icon_egypt(draw, x, y, s=80):
    draw.rectangle([x, y, x + s, y + s], fill=(46, 32, 14))
    draw.polygon([(x + 22, y + s), (x + 34, y + 26), (x + 46, y + 26),
                  (x + 58, y + s)], fill=(52, 54, 60))
    draw.rectangle([x + 38, y + 44, x + 42, y + 52], fill=(240, 200, 80))
    tx, ty = x + 18, y + 34
    draw.rounded_rectangle([tx, ty, tx + 36, ty + 12], radius=5,
                           fill=(180, 180, 190))
    draw.rectangle([tx + 36, ty + 3, tx + 46, ty + 12], fill=(200, 60, 40))
    draw.ellipse([tx + 6, ty + 12, tx + 12, ty + 17], fill=(20, 20, 24))
    draw.ellipse([tx + 28, ty + 12, tx + 34, ty + 17], fill=(20, 20, 24))
    flame(draw, x + 36, y + 34, 0.4)


STRIPS = [
    ("THAILAND", (240, 140, 30), icon_thailand,
     "BANGKOK REFINERY BLAST SHUTS PLANT",
     "9 injured in fire at Bangchak's Phra Khanong site; all units shut."),
    ("HONG KONG", (127, 179, 213), icon_hongkong,
     "A YEAR ON, HONG KONG MOURNS 168 LOST IN TAI PO FIRE",
     "Flowers laid at Wang Fuk Court; towers still stand empty."),
    ("NORTH KOREA", (192, 57, 43), icon_northkorea,
     "KIM VOWS MORE NUCLEAR WEAPONS",
     "Inspects bomb-material plants after snubbing Trump's talks offer."),
    ("UNITED STATES", (74, 144, 217), icon_usa,
     "THANKSGIVING STORM GROUNDS FLIGHTS",
     "400+ flights axed, 850,000 homes dark; Macy's parade delayed."),
    ("EGYPT", (212, 160, 23), icon_egypt,
     "CAIRO TANKER FIRE KILLS 31",
     "Truck overturns on Ring Road; driver held as anger grows."),
]


def main():
    img = Image.new("RGB", (W, H), BG)
    draw = ImageDraw.Draw(img)
    # header
    f_title = font(FONT_BOLD, 32)
    draw.text((24, 16), "THE DAY IN THE WORLD", font=f_title, fill=WHITE)
    f_date = font(FONT_BOLD, 20)
    date = "FRIDAY \u00b7 27 NOVEMBER 2026"
    draw.text((W - 24 - draw.textlength(date, font=f_date), 22), date,
              font=f_date, fill=AMBER)
    draw.rectangle([0, 64, W, 67], fill=AMBER)
    # hero art
    draw_hero(draw, 24, 67, W - 48, 395)
    chip(draw, 24 + 12, 67 + 12, "UKRAINE", (228, 87, 46))
    # hero headline band
    draw.rectangle([24, 462, W - 24, 560], fill=(10, 15, 28))
    draw.rectangle([24, 462, W - 24, 560], outline=BORDER, width=1)
    head = "DRONES HIT MALL AND POWER GRID IN KRYVYI RIH"
    f_head = fit_font(draw, head, FONT_BOLD, 38, W - 48 - 32)
    draw.text((40, 474), head, font=f_head, fill=WHITE)
    f_stand = font(FONT_REG, 20)
    stand = ("Shopping centre struck in overnight raids \u2014 "
             "power and heating cut across the city")
    draw.text((40, 520), stand, font=f_stand, fill=FACT)
    # five story strips
    sy = 572
    sh, gap = 80, 4
    for loc, color, icon, headline, fact in STRIPS:
        draw.rectangle([24, sy, W - 24, sy + sh], fill=PANEL)
        draw.rectangle([24, sy, W - 24, sy + sh], outline=BORDER, width=1)
        draw.rectangle([24, sy, 29, sy + sh], fill=color)
        icon(draw, 34, sy)
        tx = 34 + 80 + 16
        f_h = fit_font(draw, headline, FONT_BOLD, 23, W - 24 - tx - 8)
        draw.text((tx, sy + 11), headline, font=f_h, fill=WHITE)
        f_loc = font(FONT_BOLD, 17)
        draw.text((tx, sy + 46), loc, font=f_loc, fill=color)
        lw = draw.textlength(loc, font=f_loc)
        f_f = font(FONT_REG, 17)
        draw.text((tx + lw + 8, sy + 46), "\u00b7  " + fact, font=f_f,
                  fill=FACT)
        sy += sh + gap
    # footer
    f_foot = font(FONT_REG, 16)
    foot = "Headlines verified from Reuters \u00b7 AP \u00b7 BBC \u2014 27 November 2026"
    draw.text(((W - draw.textlength(foot, font=f_foot)) / 2, 996), foot,
              font=f_foot, fill=FOOT)
    out = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out, exist_ok=True)
    img.save(os.path.join(out, "entry.png"))


if __name__ == "__main__":
    main()
