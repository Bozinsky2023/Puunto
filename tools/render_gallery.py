#!/usr/bin/env python3
"""Draws the colour gallery in docs/ (one image per theme, an overview, the always-on view)."""
import os
from PIL import Image, ImageDraw, ImageFont
from gen_watchface import THEMES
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
    cols, cw, ch = 5, 490, 570
    sheet = Image.new("RGB", (cols * cw, 2 * ch + 20), "#23262A"); d = ImageDraw.Draw(sheet)
    for i, (key, it, *_) in enumerate(THEMES):
        im = face(i); im.save(os.path.join(DOCS, "colori", f"{i+1:02d}-{key}.png"), optimize=True)
        x, y = i % cols * cw, i // cols * ch + 20
        sheet.paste(im, (x + 20, y), im)
        d.text((x + cw / 2, y + 480), it, font=f1, fill="#F4F4F0", anchor="mm")
        d.text((x + cw / 2, y + 514), EN[key], font=f2, fill="#A9AFB5", anchor="mm")
    sheet.save(os.path.join(DOCS, "colori.png"), optimize=True)
    face(0, True).save(os.path.join(DOCS, "always-on.png"), optimize=True)

if __name__ == "__main__":
    main()
