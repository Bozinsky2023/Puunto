#!/usr/bin/env python3
"""Builds the fonts and icons.

  puunto_matrix.ttf : original dot-matrix font (this project). One em = 8 dot
                     pitches; glyph dots fill rows 0..6. '#' and '|' are the
                     "all dots" glyphs used for the unlit matrix.
  puunto_ampm.ttf  : shows an hour written as 00..23 as "AM" or "PM" (ligatures). It gives
                     AM/PM in another time zone, which Wear OS 4 does not provide.
  d0..d9, d_colon, d_off (PNG) : large time digits on an 11x15 grid, every stroke
                     3 dots wide. Images, not text: Wear OS shrank text this large.
  puunto_text.ttf   : Barlow Semi Condensed SemiBold (SIL OFL 1.1), converted.

  python3 tools/build_assets.py <barlow latin 600 .woff2>
"""
import math, os, subprocess, sys
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from PIL import Image, ImageChops, ImageDraw

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
RES = os.path.join(ROOT, "app", "src", "main", "res")
P, R = 100, 44   # pitch and dot radius in font units

D = {
"0": "01110 11011 11011 11011 11011 11011 01110",
"1": "00110 01110 00110 00110 00110 00110 01111",
"2": "11110 00011 00011 01110 11000 11000 11111",
"3": "11110 00011 00011 01110 00011 00011 11110",
"4": "11011 11011 11011 11111 00011 00011 00011",
"5": "11111 11000 11000 11110 00011 00011 11110",
"6": "01110 11000 11000 11110 11011 11011 01110",
"7": "11111 00011 00011 00110 00110 01100 01100",
"8": "01110 11011 11011 01110 11011 11011 01110",
"9": "01110 11011 11011 01111 00011 00011 01110",
"#": " ".join(["11111"] * 7),
":": "0 0 1 0 1 0 0",
"|": "0 0 1 0 1 0 0",
}
NAMES = {"0": "zero", "1": "one", "2": "two", "3": "three", "4": "four", "5": "five", "6": "six",
         "7": "seven", "8": "eight", "9": "nine", "#": "numbersign", ":": "colon", "|": "bar"}

def fine_digits():
    """11x15 digits: 3-dot strokes from seven segments, outer corners cut by one dot."""
    W, H = 11, 15
    seg = {"a": (0, 3, 0, W), "g": (6, 9, 0, W), "d": (12, 15, 0, W), "f": (0, 9, 0, 3), "e": (6, 15, 0, 3),
           "b": (0, 9, 8, W), "c": (6, 15, 8, W)}
    on = {"0": "abcdef", "2": "abged", "3": "abgcd", "4": "fgbc", "5": "afgcd", "6": "afgecd", "8": "abcdefg", "9": "abcdfg"}
    TL, TR, BL, BR = (0, 0), (0, 10), (14, 0), (14, 10)
    cut = {"0": [TL, TR, BL, BR], "2": [TR, (8, 10), (6, 0)], "3": [TR, BR, (7, 10)], "4": [(8, 0)],
           "5": [(8, 0), (6, 10), BR], "6": [TL, (6, 10), BL, BR], "8": [TL, TR, BL, BR, (7, 0), (7, 10)],
           "9": [TL, TR, (8, 0), BR]}
    out = {}
    for ch, segs in on.items():
        cells = {(r, c) for s in segs for r in range(*seg[s][:2]) for c in range(*seg[s][2:])}
        out[ch] = cells - set(cut[ch])
    out["1"] = ({(r, c) for r in range(15) for c in (5, 6, 7)} | {(r, c) for r in (12, 13, 14) for c in range(2, 11)}
                | {(r, c) for r in (2, 3, 4) for c in (2, 3, 4)} | {(1, 3), (1, 4), (0, 4)}) - {(2, 2)}
    out["7"] = {(r, c) for r in range(3) for c in range(11)}
    for r, st in zip(range(3, 15), (8, 8, 8, 7, 7, 6, 6, 5, 5, 4, 4, 4)):
        out["7"] |= {(r, c) for c in range(st, st + 3)}
    out["#"] = {(r, c) for r in range(H) for c in range(W)}
    return out

def dot(pen, cx, cy, r):
    n, k = 8, r / math.cos(math.pi / 8)
    pts = []
    for i in range(n):
        a = -2 * math.pi * i / n
        b = a - math.pi / n
        pts.append(((round(cx + k * math.cos(b)), round(cy + k * math.sin(b))),
                    (round(cx + r * math.cos(a - 2 * math.pi / n)), round(cy + r * math.sin(a - 2 * math.pi / n)))))
    pen.moveTo((round(cx + r), round(cy)))
    for c, e in pts:
        pen.qCurveTo(c, e)
    pen.closePath()

def matrix(out):
    glyphs, metrics, cmap = {}, {}, {32: "space"}
    for n in (".notdef", "space"):
        glyphs[n] = TTGlyphPen(None).glyph(); metrics[n] = (300, 0)
    for ch, bits in D.items():
        rows, pen = bits.split(), TTGlyphPen(None)
        cols = len(rows[0])
        left = P if cols == 1 else 0           # colon sits in a wider cell
        for r, row in enumerate(rows):
            for c, b in enumerate(row):
                if b == "1":
                    dot(pen, left + c * P + P / 2, (6 - r) * P + P / 2, R)
        glyphs[NAMES[ch]] = pen.glyph()
        metrics[NAMES[ch]] = ((3 if cols == 1 else 6) * P, left)
        cmap[ord(ch)] = NAMES[ch]
    fb = FontBuilder(8 * P, isTTF=True)
    fb.setupGlyphOrder(list(glyphs)); fb.setupCharacterMap(cmap); fb.setupGlyf(glyphs)
    g = fb.font["glyf"]
    fb.setupHorizontalMetrics({n: (w, getattr(g[n], "xMin", 0) if g[n].numberOfContours else 0) for n, (w, _) in metrics.items()})
    fb.setupHorizontalHeader(ascent=750, descent=-50)
    fb.setupNameTable({"familyName": "Puunto Matrix", "styleName": "Regular"})
    fb.setupOS2(sTypoAscender=750, sTypoDescender=-50, sTypoLineGap=0, usWinAscent=750, usWinDescent=50)
    fb.setupPost(); fb.save(out)

def ampm_font(text_ttf, out):
    src = TTFont(text_ttf); gs = src.getGlyphSet(); cm = src.getBestCmap(); upm = src["head"].unitsPerEm
    glyphs, metrics = {}, {}
    for n in (".notdef", "space"):
        glyphs[n] = TTGlyphPen(None).glyph(); metrics[n] = (upm // 4, 0)
    digits = "zero one two three four five six seven eight nine".split()
    for n in digits:                                # blank: without ligatures nothing wrong is shown
        glyphs[n] = TTGlyphPen(None).glyph(); metrics[n] = (upm // 4, 0)
    for name in ("AM", "PM"):
        pen, x = TTGlyphPen(None), 0
        for ch in name:
            g = gs[cm[ord(ch)]]; g.draw(TransformPen(pen, (1, 0, 0, 1, x, 0))); x += g.width
        glyphs[name], metrics[name] = pen.glyph(), (x, 0)
    fb = FontBuilder(upm, isTTF=True)
    fb.setupGlyphOrder(list(glyphs)); fb.setupCharacterMap({32: "space", **{48 + i: n for i, n in enumerate(digits)}}); fb.setupGlyf(glyphs)
    t = fb.font["glyf"]
    fb.setupHorizontalMetrics({n: (w, t[n].xMin if t[n].numberOfContours else 0) for n, (w, _) in metrics.items()})
    h, o = src["hhea"], src["OS/2"]
    fb.setupHorizontalHeader(ascent=h.ascent, descent=h.descent)
    fb.setupNameTable({"familyName": "Puunto AmPm", "styleName": "SemiBold"})
    fb.setupOS2(sTypoAscender=o.sTypoAscender, sTypoDescender=o.sTypoDescender, sTypoLineGap=0, usWinAscent=o.usWinAscent, usWinDescent=o.usWinDescent)
    fb.setupPost()
    rules = "\n".join(f"  sub {digits[i // 10]} {digits[i % 10]} by {'AM' if i < 12 else 'PM'};" for i in range(24))
    addOpenTypeFeaturesFromString(fb.font, f"lookup L {{\n{rules}\n}} L;\nfeature ccmp {{ lookup L; }} ccmp;\nfeature liga {{ lookup L; }} liga;")
    fb.save(out)

CELL_W, CELL_H = 73, 102      # size of one digit on the 450x450 canvas

def digit_images():
    """White PNGs at 2x; same outline box as the original 5x7 digits (6..494 x 6..694 of 500x700)."""
    k, ss = 2, 8
    def draw(cells, w, h, x0, y0, px, py, r, name):
        im = Image.new("L", (w * k * ss, h * k * ss), 0); d = ImageDraw.Draw(im); q = k * ss
        for row, c in cells:
            x, y = x0 + c * px, y0 + row * py
            d.ellipse(((x - r) * q, (y - r) * q, (x + r) * q, (y + r) * q), fill=255)
        a = im.resize((w * k, h * k), Image.BOX)
        out = Image.new("RGBA", a.size, (255, 255, 255, 0)); out.putalpha(a)
        out.save(os.path.join(RES, "drawable-nodpi", name + ".png"), optimize=True)
    m, r = 0.012 * CELL_W, 0.44 * CELL_W * 0.976 / 10.88
    px, py = (CELL_W - 2 * m - 2 * r) / 10, (CELL_H - 2 * m - 2 * r) / 14
    for ch, cells in fine_digits().items():
        draw(cells, CELL_W, CELL_H, m + r, m + r, px, py, r, "d_off" if ch == "#" else "d" + ch)
    colon = [(row, c) for row in (4, 5, 6, 8.4, 9.4, 10.4) for c in range(3)]
    draw(colon, 24, CELL_H, 12 - px, m + r, px, py, r, "d_colon")

def bezel():
    """Hour ticks as a white layer to tint, and a ring with the minor ticks cut out of it: tinted
    like the background, it lets the coloured arcs underneath show only through the ticks.
    Geometry measured on the supplied artwork (centre to screen edge = 251.5 px there)."""
    k, ss = 2, 4                                   # 900x900 PNG for the 450x450 canvas
    f, c = 225 / 251.5 * k * ss, 225 * k * ss
    def tick(d, ang, r1, r2, w):
        a, h = math.radians(ang), w / 2
        ux, uy = math.sin(a), -math.cos(a)
        p1, p2 = [(c + ux * r * f, c + uy * r * f) for r in (r1 + h, r2 - h)]
        d.line((p1, p2), fill=255, width=round(w * f))
        for x, y in (p1, p2):
            d.ellipse((x - h * f, y - h * f, x + h * f, y + h * f), fill=255)
    def save(im, name):
        a = im.resize((450 * k, 450 * k), Image.BOX)
        out = Image.new("RGBA", a.size, (255, 255, 255, 0)); out.putalpha(a)
        out.save(os.path.join(RES, "drawable-nodpi", name + ".png"), optimize=True)
    new = lambda: Image.new("L", (450 * k * ss,) * 2, 0)
    im = new(); d = ImageDraw.Draw(im)
    for h in range(1, 12):
        tick(d, h * 30, 231.8, 250.6, 4.8)
    rnd = 1.6                                      # rounded triangle at 12 o'clock
    tri = [(0, -250.6 + 1.4 * rnd), (12.6 - 1.2 * rnd, -231.6 - rnd), (-12.6 + 1.2 * rnd, -231.6 - rnd)]
    tri = [(c + x * f, c + y * f) for x, y in tri]
    d.polygon(tri, fill=255); d.line(tri + tri[:2], fill=255, width=round(2 * rnd * f), joint="curve")
    for x, y in tri:
        d.ellipse((x - rnd * f, y - rnd * f, x + rnd * f, y + rnd * f), fill=255)
    save(im, "ticks_main")
    im = new(); d = ImageDraw.Draw(im)
    for i in range(120):                           # the triangle hides the two beside 12 o'clock
        if i not in (0, 119):
            tick(d, i * 3 + 1.5, 229.8, 246.5, 4.0)
    ring = new(); d = ImageDraw.Draw(ring)
    for r, v in ((223.5, 255), (203, 0)):
        d.ellipse((c - r * k * ss, c - r * k * ss, c + r * k * ss, c + r * k * ss), fill=v)
    save(ImageChops.subtract(ring, im), "ticks_mask")

def icons():
    src, dst = os.path.join(ROOT, "assets", "icons"), os.path.join(RES, "drawable-nodpi")
    for name, svg, size in (("ic_phone", "call-fill", 56), ("ic_message", "chat_bubble-fill", 56),
                            ("ic_music", "music_note-fill", 56), ("ic_settings", "settings-fill", 56),
                            ("ic_steps", "footprint-fill", 40), ("ic_battery", "battery_full-fill", 40)):
        s = open(os.path.join(src, svg + ".svg")).read().replace("<svg ", '<svg fill="#ffffff" ', 1)
        subprocess.run(["rsvg-convert", "-w", str(size), "-h", str(size), "-o", os.path.join(dst, name + ".png")],
                       input=s.encode(), check=True)

if __name__ == "__main__":
    matrix(os.path.join(RES, "font", "puunto_matrix.ttf"))
    digit_images()
    bezel()
    f = TTFont(sys.argv[1]); f.flavor = None
    for r in f["name"].names:                 # rename: converted copy
        if r.nameID in (1, 4, 16): f["name"].setName("Puunto Text", r.nameID, r.platformID, r.platEncID, r.langID)
        if r.nameID == 6: f["name"].setName("PuuntoText-SemiBold", 6, r.platformID, r.platEncID, r.langID)
    f.save(os.path.join(RES, "font", "puunto_text.ttf"))
    ampm_font(os.path.join(RES, "font", "puunto_text.ttf"), os.path.join(RES, "font", "puunto_ampm.ttf"))
    icons()
