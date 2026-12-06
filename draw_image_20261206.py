#!/usr/bin/env python3
"""Draw the news-image-20261206 front page: Sunday 6 December 2026 in
10 dated stories across 7 regions. Writes entry.png (1024x1024) next
to this script. Pillow only; no network; deterministic output.
"""
import textwrap

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
OUT = "entry.png"

PAPER = (247, 243, 234)
INK = (20, 24, 34)
NAVY = (18, 33, 61)
RED = (178, 34, 34)
GOLD = (198, 148, 42)
GREY = (88, 92, 102)
CARD = (255, 255, 255)
RULE = (210, 204, 190)

FONT_DIR = "/usr/share/fonts/truetype/dejavu/"
SERIF_B = FONT_DIR + "DejaVuSerif-Bold.ttf"
SANS = FONT_DIR + "DejaVuSans.ttf"
SANS_B = FONT_DIR + "DejaVuSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, width):
    """Greedy word wrap to a pixel width; returns list of lines."""
    lines, cur = [], ""
    for word in text.split():
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=fnt) <= width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_text_block(draw, x, y, text, fnt, width, fill=INK, leading=None):
    """Draw wrapped text; return y just below the last line."""
    lh = leading or int(fnt.size * 1.22)
    for line in wrap(draw, text, fnt, width):
        draw.text((x, y), line, font=fnt, fill=fill)
        y += lh
    return y


def chip(draw, x, y, label, fill, fg=(255, 255, 255), fnt=None):
    """Small rounded label; returns width used."""
    fnt = fnt or font(SANS_B, 15)
    pad = 9
    w = int(draw.textlength(label, font=fnt)) + 2 * pad
    h = 24
    draw.rounded_rectangle([x, y, x + w, y + h], radius=12, fill=fill)
    draw.text((x + pad, y + 3), label, font=fnt, fill=fg)
    return w


def icon(draw, cx, cy, r, fill, glyph, gfont):
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=fill)
    tw = draw.textlength(glyph, font=gfont)
    th = gfont.size
    draw.text((cx - tw / 2, cy - th / 2 - 2), glyph, font=gfont, fill=(255, 255, 255))


# (region, headline, deck, icon glyph, icon colour)
STORIES = [
    ("CHINA", "China tested satellite missile interception, Reuters reports",
     "The late-October space-based test is disclosed.", "\u2605", (42, 92, 140)),
    ("GLOBAL MARKETS", "Bitcoin falls below $42,000 \u2014 first time in three years",
     "The crypto slide deepens as risk appetite fades.", "$", (198, 122, 20)),
    ("CHINA", "Truck fire in Fujian expressway tunnel kills 26",
     "A blaze traps vehicles inside the mountain tunnel.", "\u26a0", (178, 34, 34)),
    ("PAKISTAN", "Militants storm Reko Diq copper-gold mine; 8 killed, hostages taken",
     "Gunmen hit the giant Balochistan mine site.", "\u25b2", (94, 74, 52)),
    ("UNITED STATES", "Nvidia delays quarterly 10-Q filing over internal-control lapses",
     "The chipmaker flags accounting controls in its filing.", "\u25a0", (30, 130, 76)),
    ("UNITED STATES", "Trump names UN envoy Mike Waltz press secretary from 1 January 2027",
     "Waltz moves from the UN post to the White House podium.", "\u2605", (18, 33, 61)),
    ("MIDDLE EAST", "Saudi-led coalition responds as Houthis threaten Riyadh",
     "Gulf tensions rise after the threat to the Saudi capital.", "\u21c4", (120, 60, 140)),
    ("UNITED KINGDOM", "MI6 chief: over 600,000 Russian troops killed in Ukraine",
     "London puts a new figure on Moscow's war losses.", "\u2696", (60, 60, 90)),
    ("UNITED STATES", "US stocks to trade 23 hours a day, five days a week, from tonight",
     "Near-round-the-clock trading begins on Wall Street.", "\u25f7", (24, 96, 120)),
]

LEAD = (
    "UNITED STATES",
    "US Army executes Fort Hood shooter Nidal Hasan by firing squad",
    "The first US military firing squad since the Second World War.",
)


def build():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # ---- Masthead -------------------------------------------------
    d.rectangle([0, 0, W, 158], fill=NAVY)
    d.rectangle([0, 158, W, 162], fill=GOLD)
    kicker = font(SANS_B, 17)
    d.text((32, 16), "THE WORLD IN ONE PAGE", font=kicker, fill=GOLD)
    d.text((W - 32 - d.textlength("SUNDAY 6 DECEMBER 2026", font=kicker), 16),
           "SUNDAY 6 DECEMBER 2026", font=kicker, fill=(255, 255, 255))
    title_f = font(SERIF_B, 33)
    y = 48
    title = ("Sunday, 6 December: 10 stories, 7 regions \u2014 Hasan executed, "
             "China missile test, Bitcoin under $42k")
    y = draw_text_block(d, 32, y, title, title_f, W - 64, fill=(255, 255, 255),
                        leading=42)

    # ---- Lead story ----------------------------------------------
    lx, ly, lw, lh = 24, 178, 976, 168
    d.rounded_rectangle([lx, ly, lx + lw, ly + lh], radius=10, fill=CARD,
                        outline=RULE, width=2)
    d.rectangle([lx, ly, lx + 10, ly + lh], fill=RED)
    chip(d, lx + 30, ly + 16, "LEAD \u00b7 UNITED STATES", RED)
    chip(d, lx + 30 + 252, ly + 16, "6 DEC", NAVY)
    head_f = font(SANS_B, 30)
    y = draw_text_block(d, lx + 30, ly + 52, LEAD[1], head_f, lw - 60,
                        leading=36)
    deck_f = font(SANS, 19)
    draw_text_block(d, lx + 30, y + 4, LEAD[2], deck_f, lw - 60, fill=GREY)

    # ---- Story grid: 3 x 3 ---------------------------------------
    gx, gy = 24, 362
    cw, ch, gap = 318, 196, 11
    glyph_f = font(SANS_B, 26)
    region_f = font(SANS_B, 14)
    date_f = font(SANS_B, 14)
    head2_f = font(SANS_B, 18)
    deck2_f = font(SANS, 15)
    for i, (region, headline, deck, glyph, colour) in enumerate(STORIES):
        cx = gx + (i % 3) * (cw + gap)
        cy = gy + (i // 3) * (ch + gap)
        d.rounded_rectangle([cx, cy, cx + cw, cy + ch], radius=10, fill=CARD,
                            outline=RULE, width=2)
        icon(d, cx + 34, cy + 34, 24, colour, glyph, glyph_f)
        d.text((cx + 68, cy + 20), region, font=region_f, fill=colour)
        w = chip(d, cx + 68, cy + 42, "6 DEC", NAVY, fnt=date_f)
        y = draw_text_block(d, cx + 16, cy + 76, headline, head2_f, cw - 32,
                            leading=22)
        draw_text_block(d, cx + 16, y + 4, deck, deck2_f, cw - 32, fill=GREY,
                        leading=18)

    # ---- Footer ---------------------------------------------------
    fy = 976
    d.line([24, fy, W - 24, fy], fill=RULE, width=2)
    foot_f = font(SANS, 15)
    d.text((24, fy + 10),
           "All events of Sunday 6 December 2026 \u00b7 Reported that day by Reuters and wire services",
           font=foot_f, fill=GREY)
    d.text((W - 24 - d.textlength("10 stories \u00b7 7 regions", font=foot_f), fy + 10),
           "10 stories \u00b7 7 regions", font=foot_f, fill=GREY)

    img.save(OUT, format="PNG", optimize=True)
    print(f"wrote {OUT}: {img.size[0]}x{img.size[1]}")


if __name__ == "__main__":
    build()
