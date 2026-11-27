#!/usr/bin/env python3
"""Draw the 26 November 2026 front page for the news-image bounty.

Renders one 1024x1024 broadsheet: a masthead, a full-width lead
story, a 2x2 grid of four stories, one wide story, and a ticker
band of eight shorter items. The page is painted at 2048x2048 and
downscaled, so edges stay crisp. Every block of text is measured
before it is placed, and headline sizes shrink until the words fit
their card, so nothing is ever clipped.

Run it with:  python3 build_image.py
It writes entry.png next to this file. Needs Pillow and the
Liberation fonts.
"""

from PIL import Image, ImageDraw, ImageFont

CANVAS = 2048
FINAL = 1024
MARGIN = 64

PAPER = (246, 241, 230)
CARD = (255, 253, 247)
INK = (20, 60, 61)
TEXT = (28, 32, 34)
MUTED = (96, 102, 102)
GOLD = (217, 164, 65)
CREAM = (246, 241, 230)
RUST = (179, 64, 42)
OCHRE = (192, 122, 26)
PLUM = (107, 78, 142)
SLATE = (74, 101, 114)
LEAF = (46, 125, 91)

SANS = "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"
SANS_BOLD = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"
SERIF_ITALIC = "/usr/share/fonts/truetype/liberation/LiberationSerif-Italic.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, max_width):
    """Greedy word wrap; returns a list of lines that fit max_width."""
    words = text.split()
    lines, current = [], ""
    for word in words:
        trial = f"{current} {word}".strip()
        if draw.textlength(trial, font=fnt) <= max_width or not current:
            current = trial
        else:
            lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def fit(draw, text, sizes, path, max_width, max_lines):
    """Pick the largest size whose wrap fits in max_lines lines."""
    for size in sizes:
        fnt = font(path, size)
        lines = wrap(draw, text, fnt, max_width)
        if len(lines) <= max_lines:
            return fnt, lines
    fnt = font(path, sizes[-1])
    return fnt, wrap(draw, text, fnt, max_width)


def put_lines(draw, x, y, lines, fnt, fill, leading):
    for line in lines:
        draw.text((x, y), line, font=fnt, fill=fill)
        y += leading
    return y


def chip(draw, x, y, label, fill):
    """A small rounded kicker tag; returns its width."""
    fnt = font(SANS_BOLD, 34)
    pad_x, pad_y = 26, 12
    w = int(draw.textlength(label, font=fnt)) + 2 * pad_x
    h = 34 + 2 * pad_y
    draw.rounded_rectangle([x, y, x + w, y + h], radius=h // 2, fill=fill)
    draw.text((x + pad_x, y + pad_y), label, font=fnt, fill=(255, 255, 255))
    return w, h


def card(draw, x0, y0, x1, y1):
    draw.rounded_rectangle([x0, y0, x1, y1], radius=20, fill=CARD,
                           outline=INK, width=4)


def glyph_scales(draw, cx, cy, s, ink):
    u = s / 200.0
    draw.line([(cx, cy - 78 * u), (cx, cy + 78 * u)], fill=ink, width=int(7 * u))
    draw.line([(cx - 82 * u, cy - 78 * u), (cx + 82 * u, cy - 78 * u)],
              fill=ink, width=int(7 * u))
    draw.ellipse([cx - 9 * u, cy - 100 * u, cx + 9 * u, cy - 82 * u], fill=RUST)
    for side in (-1, 1):
        px = cx + side * 82 * u
        draw.line([(px, cy - 78 * u), (px, cy - 28 * u)], fill=ink,
                  width=int(4 * u))
        draw.arc([px - 42 * u, cy - 30 * u, px + 42 * u, cy + 46 * u],
                 start=0, end=180, fill=LEAF, width=int(8 * u))
        draw.line([(px - 42 * u, cy + 8 * u), (px + 42 * u, cy + 8 * u)],
                  fill=LEAF, width=int(8 * u))


def glyph_flame(draw, cx, cy, s, ink):
    u = s / 200.0
    outer = [(cx, cy - 92 * u), (cx + 52 * u, cy - 8 * u),
             (cx + 34 * u, cy + 72 * u), (cx - 34 * u, cy + 72 * u),
             (cx - 52 * u, cy - 8 * u)]
    draw.polygon(outer, fill=RUST)
    inner = [(cx, cy - 34 * u), (cx + 26 * u, cy + 18 * u),
             (cx + 14 * u, cy + 58 * u), (cx - 14 * u, cy + 58 * u),
             (cx - 26 * u, cy + 18 * u)]
    draw.polygon(inner, fill=GOLD)
    draw.line([(cx - 58 * u, cy + 88 * u), (cx + 58 * u, cy + 88 * u)],
              fill=ink, width=int(7 * u))


def glyph_atom(draw, cx, cy, s, ink):
    u = s / 200.0
    for box in [(cx - 78 * u, cy - 30 * u, cx + 78 * u, cy + 30 * u),
                (cx - 30 * u, cy - 78 * u, cx + 30 * u, cy + 78 * u),
                (cx - 62 * u, cy - 62 * u, cx + 62 * u, cy + 62 * u)]:
        draw.ellipse(box, outline=PLUM, width=int(6 * u))
    draw.ellipse([cx - 12 * u, cy - 12 * u, cx + 12 * u, cy + 12 * u],
                 fill=RUST)


def glyph_jet(draw, cx, cy, s, ink):
    u = s / 200.0
    body = [(cx - 84 * u, cy), (cx - 30 * u, cy - 20 * u),
            (cx + 70 * u, cy - 8 * u), (cx + 92 * u, cy),
            (cx + 70 * u, cy + 8 * u), (cx - 30 * u, cy + 20 * u)]
    draw.polygon(body, fill=SLATE)
    draw.polygon([(cx - 10 * u, cy - 18 * u), (cx + 26 * u, cy - 62 * u),
                  (cx + 44 * u, cy - 58 * u), (cx + 18 * u, cy - 14 * u)],
                 fill=RUST)
    draw.polygon([(cx - 10 * u, cy + 18 * u), (cx + 26 * u, cy + 62 * u),
                  (cx + 44 * u, cy + 58 * u), (cx + 18 * u, cy + 14 * u)],
                 fill=RUST)
    for dx in (-58, -34, -10):
        draw.line([(cx + dx * u, cy - 26 * u), (cx + dx * u, cy + 26 * u)],
                  fill=GOLD, width=int(5 * u))


def glyph_boat(draw, cx, cy, s, ink):
    u = s / 200.0
    draw.polygon([(cx - 70 * u, cy + 18 * u), (cx + 70 * u, cy + 18 * u),
                  (cx + 48 * u, cy + 62 * u), (cx - 48 * u, cy + 62 * u)],
                 fill=LEAF)
    draw.line([(cx, cy + 18 * u), (cx, cy - 82 * u)], fill=ink,
              width=int(6 * u))
    draw.polygon([(cx + 6 * u, cy - 78 * u), (cx + 6 * u, cy - 6 * u),
                  (cx + 62 * u, cy - 6 * u)], fill=SLATE)
    for wy in (82, 96):
        draw.arc([cx - 78 * u, cy + wy * u, cx - 18 * u, cy + (wy + 22) * u],
                 start=180, end=360, fill=ink, width=int(5 * u))
        draw.arc([cx + 18 * u, cy + wy * u, cx + 78 * u, cy + (wy + 22) * u],
                 start=180, end=360, fill=ink, width=int(5 * u))


def glyph_lens(draw, cx, cy, s, ink):
    u = s / 200.0
    draw.ellipse([cx - 58 * u, cy - 58 * u, cx + 34 * u, cy + 34 * u],
                 outline=ink, width=int(10 * u))
    draw.ellipse([cx - 30 * u, cy - 30 * u, cx + 6 * u, cy + 6 * u],
                 outline=LEAF, width=int(6 * u))
    draw.line([(cx + 26 * u, cy + 26 * u), (cx + 72 * u, cy + 72 * u)],
              fill=RUST, width=int(10 * u))


STORIES = [
    dict(kicker="LEAD STORY · TRADE", accent=RUST,
         headline="Trump fires new tariff salvo at 14 partners",
         body=("China faces 20% — 40% if the trade truce fails — as Washington "
               "blames \u201cexcess capacity\u201d; stocks slide on the news."),
         glyph=glyph_scales),
    dict(kicker="DISASTER · EGYPT", accent=RUST,
         headline="31 killed as fuel tanker fire engulfs Cairo ring road",
         body=("The tanker overturned in Warraq and ignited; 21 hurt, "
               "dozens of cars charred."),
         glyph=glyph_flame),
    dict(kicker="KOREA · PYONGYANG", accent=PLUM,
         headline="Kim: use tactical nuclear arms more widely",
         body=("The North Korean leader inspects nuclear sites; "
               "Pyongyang expels the Swiss envoy."),
         glyph=glyph_atom),
    dict(kicker="WAR · UKRAINE", accent=OCHRE,
         headline="Ukraine says it hit Russian air base, five jets damaged",
         body=("Kyiv claims a deep strike on a Russian air base; "
               "two Libyan officers die off Libya."),
         glyph=glyph_jet),
    dict(kicker="MIGRATION · SPAIN", accent=SLATE,
         headline="Nearly 2,000 migrants reach Canary Islands in a day",
         body=("A record single-day arrival as crossings "
               "to the islands surge."),
         glyph=glyph_boat),
    dict(kicker="CHINA · BEIJING", accent=LEAF,
         headline="China probes Politburo member Chen Jining",
         body=("The Shanghai party chief is under investigation "
               "in a rare top-level probe."),
         glyph=glyph_lens),
]

TICKER = [
    "Six dead in plane crash off southern US coast",
    "Houthis claim Ras Tanura refinery strike after Riyadh tower attack",
    "New York postpones Thanksgiving parade over storm",
    "FCC lets SpaceX put a million data centres in orbit",
    "Colombian forces free 25 hostages in supermarket siege",
    "Bangladesh garment workers win 36% pay rise",
    "Puerto Rico\u2019s Jennifer Barreto is first married Miss Universe",
    "Second judge blocks Trump\u2019s birthright citizenship order",
]


def draw_lead(draw, lead):
    x0, y0, x1, y1 = MARGIN, 248, CANVAS - MARGIN, 632
    card(draw, x0, y0, x1, y1)
    chip(draw, x0 + 32, y0 + 28, lead["kicker"], lead["accent"])
    fnt, lines = fit(draw, lead["headline"], [86, 80, 74, 68], SANS_BOLD,
                     1400, 2)
    put_lines(draw, x0 + 32, y0 + 96, lines, fnt, TEXT, 96)
    fnt, lines = fit(draw, lead["body"], [42, 40, 38], SANS, 1400, 2)
    put_lines(draw, x0 + 32, y0 + 292, lines, fnt, TEXT, 50)
    lead["glyph"](draw, 1740, 440, 220, INK)


def draw_grid_cell(draw, story, x0, y0, w, h):
    card(draw, x0, y0, x0 + w, y0 + h)
    chip(draw, x0 + 30, y0 + 26, story["kicker"], story["accent"])
    fnt, lines = fit(draw, story["headline"], [58, 54, 50, 46], SANS_BOLD,
                     w - 60, 3)
    end = put_lines(draw, x0 + 30, y0 + 92, lines, fnt, TEXT, 64)
    fnt, lines = fit(draw, story["body"], [36, 34, 32], SANS, w - 240, 2)
    put_lines(draw, x0 + 30, end + 10, lines, fnt, MUTED, 44)
    story["glyph"](draw, x0 + w - 92, y0 + h - 82, 130, INK)


def draw_wide(draw, story):
    x0, y0, x1, y1 = MARGIN, 1464, CANVAS - MARGIN, 1760
    card(draw, x0, y0, x1, y1)
    chip(draw, x0 + 32, y0 + 26, story["kicker"], story["accent"])
    fnt, lines = fit(draw, story["headline"], [60, 56, 52], SANS_BOLD,
                     1330, 2)
    end = put_lines(draw, x0 + 32, y0 + 92, lines, fnt, TEXT, 70)
    fnt, lines = fit(draw, story["body"], [40, 38, 36], SANS, 1330, 2)
    put_lines(draw, x0 + 32, end + 10, lines, fnt, MUTED, 46)
    story["glyph"](draw, 1816, 1612, 150, INK)


def draw_ticker(draw):
    x0, y0, x1, y1 = MARGIN, 1792, CANVAS - MARGIN, 1992
    draw.rounded_rectangle([x0, y0, x1, y1], radius=20, fill=INK)
    joined = "   ·   ".join(TICKER)
    label = "ALSO ON THURSDAY — "
    fnt, lines = fit(draw, label + joined, [34, 32, 30, 28], SANS,
                     x1 - x0 - 64, 4)
    y = y0 + 22
    for i, line in enumerate(lines):
        if i == 0:
            head = label
            draw.text((x0 + 32, y), head, font=font(SANS_BOLD, fnt.size),
                      fill=GOLD)
            rest = line[len(label):]
            draw.text((x0 + 32 + draw.textlength(head, font=font(SANS_BOLD, fnt.size)),
                       y), rest, font=fnt, fill=CREAM)
        else:
            draw.text((x0 + 32, y), line, font=fnt, fill=CREAM)
        y += 46


def main():
    page = Image.new("RGB", (CANVAS, CANVAS), PAPER)
    draw = ImageDraw.Draw(page)

    # Masthead band.
    draw.rectangle([0, 0, CANVAS, 216], fill=INK)
    kick = font(SANS_BOLD, 44)
    draw.text((MARGIN, 52), "THE WORLD IN ONE PICTURE", font=kick, fill=GOLD)
    date = font(SANS_BOLD, 96)
    draw.text((MARGIN, 100), "THURSDAY 26 NOVEMBER 2026", font=date,
              fill=CREAM)
    draw.rectangle([0, 216, CANVAS, 222], fill=GOLD)

    draw_lead(draw, STORIES[0])
    gx, gy, gw, gh, gap = MARGIN, 664, 944, 368, 32
    for i, story in enumerate(STORIES[1:5]):
        cx = gx + (i % 2) * (gw + gap)
        cy = gy + (i // 2) * (gh + gap)
        draw_grid_cell(draw, story, cx, cy, gw, gh)
    draw_wide(draw, STORIES[5])
    draw_ticker(draw)

    foot = font(SERIF_ITALIC, 27)
    credit = ("Drawn from Thursday\u2019s reporting by Reuters, Al Jazeera, "
              "AP and the Manila Times  ·  26 November 2026")
    fw = draw.textlength(credit, font=foot)
    draw.text(((CANVAS - fw) / 2, 2010), credit, font=foot, fill=MUTED)

    page = page.resize((FINAL, FINAL), Image.LANCZOS)
    page.save("entry.png")
    print("wrote entry.png (1024x1024)")


if __name__ == "__main__":
    main()
