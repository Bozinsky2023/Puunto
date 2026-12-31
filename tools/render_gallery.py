#!/usr/bin/env python3
"""Draws the colour gallery in docs/ (one image per theme, an overview, the always-on view)."""
import os
from PIL import Image, ImageDraw, ImageFont
from gen_watchface import THEMES, TICKS
from render_preview import R, RES

DOCS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "docs")
EN = {"mono": "White", "coral": "White / coral", "amber": "Amber", "aqua": "Aquamarine", "turquoise": "Turquoise",
      "red": "Night red", "ice": "Ice", "paper": "Light", "suunto": "Suunto style", "olive": "Palest olive"}
DATA = dict(STEP_COUNT=7420, STEP_PERCENT=74, HEART_RATE=68, BATTERY_PERCENT=82, DAY_OF_WEEK=5, DAY=31, MONTH=12)

def face(i, ambient=False):
    return R(i, ambient, dict(DATA), (22, 48, 36)).render(450)

def main():
    os.makedirs(os.path.join(DOCS, "colori"), exist_ok=True)
    f1, f2 = (ImageFont.truetype(os.path.join(RES, "font", "puunto_text.ttf"), s) for s in (34, 26))
    f3, f4 = (ImageFont.truetype(os.path.join(RES, "font", "puunto_text.ttf"), s) for s in (26, 21))
    cols, cw, ch = 5, 490, 570
    sheet = Image.new("RGB", (cols * cw, 2 * ch + 20), "#23262A"); d = ImageDraw.Draw(sheet)
    for i, (key, it, *_) in enumerate(THEMES):
        im = face(i); im.save(os.path.join(DOCS, "colori", f"{i+1:02d}-{key}.png"), optimize=True)
        x, y = i % cols * cw, i // cols * ch + 20
        sheet.paste(im, (x + 20, y), im)
        d.text((x + cw / 2, y + 480), it, font=f1, fill="#F4F4F0", anchor="mm")
        d.text((x + cw / 2, y + 514), EN[key], font=f2, fill="#A9AFB5", anchor="mm")
    sheet.save(os.path.join(DOCS, "colori.png"), optimize=True)
    W = Image.new("RGB", (3 * cw, 2 * ch + 20), "#23262A"); d = ImageDraw.Draw(W)      # tick colour examples
    for i, (th, a, b, c) in enumerate(((0, 0, 0, 1), (0, 1, 0, 2), (3, 1, 9, 4), (6, 7, 9, 1), (7, 8, 7, 2), (8, 1, 0, 9))):
        im = R(th, False, dict(DATA), (22, 48, 36), main=a, minor=b, seconds=c).render(450)
        x, y = i % 3 * cw, i // 3 * ch + 20
        W.paste(im, (x + 20, y), im)
        for j, col in ((1, "#F4F4F0"), (2, "#A9AFB5")):
            d.text((x + cw / 2, y + 446 + 34 * j), f"{TICKS[a][j]} + {TICKS[b][j]} + {TICKS[c][j]}".replace(" (tema Chiaro)", "").replace(", for the Light theme", ""),
                   font=(f3 if j == 1 else f4), fill=col, anchor="mm")
    W.save(os.path.join(DOCS, "tacche.png"), optimize=True)
    face(0, True).save(os.path.join(DOCS, "always-on.png"), optimize=True)

if __name__ == "__main__":
    main()
