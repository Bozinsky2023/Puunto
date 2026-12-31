#!/usr/bin/env python3
"""Small Watch Face Format renderer: draws the real watchface.xml with sample data.

  python3 tools/render_preview.py out.png [--theme N] [--ambient] [--h24] [--zone NYC] [--main N] [--minor N] [--seconds N] [--set STEP_COUNT=0 ...] [--now 22:48:36]
"""
import argparse, math, os, re
from datetime import datetime
from zoneinfo import ZoneInfo
import xml.etree.ElementTree as ET
from PIL import Image, ImageDraw, ImageFont

RES = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "app", "src", "main", "res")
S = 3
COMP = {"0": ("sun", "16:47"), "1": ("bell", "3")}

CLIP = True        # whether shapes are cut at the edges of their part

class R:
    def __init__(s, theme, ambient, data, now, h24=False, zone="OFF", main=0, minor=0, seconds=1):
        s.root = ET.parse(os.path.join(RES, "raw", "watchface.xml")).getroot()
        s.cfg = {c.get("id"): next(o for o in c if o.get("id") == str(i)).get("colors").split() for c in s.root.findall("UserConfigurations/ColorConfiguration")
                 # like the watch, ignore the choice when options hold a single colour
                 for i in [c.get("defaultValue") if len(c[0].get("colors").split()) < 2 else {"themeColor": theme, "mainColor": main, "minorColor": minor, "secondsColor": seconds}[c.get("id")]]}
        s.amb, s.d, s.now, s.h24, s.zone = ambient, data, now, h24, zone
        h, m, sec = now
        s.d.update(SECOND=sec, MINUTE=m, HOUR_1_12=h % 12 or 12, HOUR_0_23=h, AMPM_STATE=1 if h >= 12 else 0)

    def col(s, c, a=255):
        m = re.fullmatch(r"\[CONFIGURATION\.(\w+)\.(\d)\]", c)
        c = (s.cfg[m[1]][int(m[2])] if m else c).lstrip("#")
        if len(c) == 6: c = "FF" + c
        v = [int(c[i:i+2], 16) for i in (0, 2, 4, 6)]
        return (v[1], v[2], v[3], round(v[0] * a / 255))

    def ev(s, e):
        e = e.replace("[CONFIGURATION.use24h]", '"TRUE"' if s.h24 else '"FALSE"')
        e = re.sub(r"\[(\w+)\]", lambda m: repr(s.d[m[1]]), e).replace('&&', ' and ')
        def nf(f, v): return (f"{v:.2f}" if "." in f else f"{v:.0f}").replace(".", ",")   # it-IT
        return eval(e, {"__builtins__": {}}, {"numberFormat": nf, "round": lambda v: math.floor(v + .5),
                                               "clamp": lambda v, a, b: max(a, min(b, v)), "floor": math.floor})

    def attrs(s, el):
        a = dict(el.attrib)
        for t in el.findall("Transform"): a[t.get("target")] = s.ev(t.get("value"))
        if s.amb:
            for v in el.findall("Variant"): a[v.get("target")] = v.get("value")
        return a

    def text(s, im, box, font, size, color, txt, align):
        f = ImageFont.truetype(os.path.join(RES, "font", font + ".ttf"), size * S)
        d = ImageDraw.Draw(im); w = d.textlength(txt, font=f)
        x, y, bw, bh = [v * S for v in box]
        if size > 40: raise SystemExit(f"testo troppo grande per Wear OS: {size} (usare immagini)")
        if w > bw + 1: print(f"OVERFLOW '{txt}' {w/S:.0f}>{bw/S:.0f}")
        tx = {"START": x, "END": x + bw - w}.get(align, x + (bw - w) / 2)
        asc, desc = f.getmetrics()
        d.text((tx, y + (bh - asc - desc) / 2), txt, font=f, fill=color)

    def draw(s, im, el, ox, oy, slot=None):
        a = s.attrs(el); al = int(float(a.get("alpha", 255)))
        if al == 0 or el.tag in ("Launch", "Variant", "Transform", "BoundingBox", "DefaultProviderPolicy"): return
        g = lambda k: float(a.get(k, 0))
        x, y, w, h = ox + g("x"), oy + g("y"), g("width"), g("height")
        if el.tag == "Condition":
            ex = {e.get("name"): e.text for e in el.find("Expressions")}
            pick = next((c for c in el.findall("Compare") if s.ev(ex[c.get("expression")])), el.find("Default"))
            for c in pick: s.draw(im, c, ox, oy, slot)
            return
        if el.tag == "ListConfiguration":
            for o in el:
                if o.get("id") == s.zone:
                    for c in o: s.draw(im, c, ox, oy, slot)
            return
        if el.tag == "BooleanConfiguration":
            for o in el:
                if (o.get("id") == "TRUE") == s.h24:
                    for c in o: s.draw(im, c, ox, oy, slot)
            return
        L = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(L)
        if el.tag in ("Group", "Scene"):
            for c in el: s.draw(L, c, x, y, slot)
        elif el.tag == "ComplicationSlot":
            c = next(c for c in el.findall("Complication") if c.get("type") == "SHORT_TEXT")
            for k in c: s.draw(L, k, x, y, el.get("slotId"))
        elif el.tag == "PartDraw":
            for sh in el:
                b = s.attrs(sh); q = lambda k: float(b.get(k, 0))
                fill, st = sh.find("Fill"), sh.find("Stroke")
                if sh.tag == "Arc":
                    r = q("width") / 2 * S; t = float(st.get("thickness")) * S
                    cx, cy = (x + q("centerX")) * S, (y + q("centerY")) * S; r += t / 2
                    if q("endAngle") > q("startAngle"):
                        d.arc((cx-r, cy-r, cx+r, cy+r), q("startAngle") - 90, q("endAngle") - 90, fill=s.col(st.get("color")), width=round(t))
                elif sh.tag in ("Ellipse", "Rectangle"):
                    X, Y = (x + q("x")) * S, (y + q("y")) * S
                    x0, x1 = (max(X, x * S), min(X + q("width") * S, (x + w) * S)) if CLIP else (X, X + q("width") * S)
                    bx = (x0, Y, x1 - 1, Y + q("height") * S - 1)
                    if bx[2] > bx[0]: (d.ellipse if sh.tag == "Ellipse" else d.rectangle)(bx, fill=s.col(fill.get("color")))
        elif el.tag == "PartText":
            t = el.find("Text"); f = t.find("Font"); tp = f.find("Template")
            if tp is not None:
                ex = [p.get("expression") for p in tp]
                txt = tp.text % tuple(COMP[slot][1] if "COMPLICATION" in e else s.ev(e) for e in ex)
            else: txt = f.text
            s.text(L, (x, y, w, h), f.get("family"), float(f.get("size")), s.col(f.get("color")), txt, t.get("align"))
        elif el.tag == "DigitalClock":
            t = el.find("TimeText"); f = t.find("Font"); H, M, _ = s.now
            loc = el.find("Localization")
            if loc is not None:      # sample date, watch set to Italian time
                n = datetime(2026, s.d["MONTH"], s.d["DAY"], *s.now, tzinfo=ZoneInfo("Europe/Rome")).astimezone(ZoneInfo(loc.get("timeZone")))
                H, M = n.hour, n.minute
            if t.get("hourFormat") == "12": H = H % 12 or 12
            s.text(L, (x, y, w, h), f.get("family"), float(f.get("size")), s.col(f.get("color")), f"{H:02d}" if t.get("format") == "hh" else f"{H:02d}:{M:02d}", t.get("align"))
        elif el.tag == "PartImage":
            src = el.find("Image").get("resource"); W, Hh = round(w * S), round(h * S)
            if "COMPLICATION" in src: ic = sample(COMP[slot][0], W)
            else: ic = Image.open(os.path.join(RES, "drawable-nodpi", src + ".png")).convert("RGBA").resize((W, Hh), Image.LANCZOS)
            tint = Image.new("RGBA", ic.size, s.col(a["tintColor"])[:3] + (0,)); tint.putalpha(ic.getchannel("A"))
            L.alpha_composite(tint, (round(x * S), round(y * S)))
        else: raise ValueError(el.tag)
        if al < 255: L.putalpha(L.getchannel("A").point(lambda v: v * al // 255))
        im.alpha_composite(L)

    def render(s, size=450):
        im = Image.new("RGBA", (450 * S, 450 * S), (0, 0, 0, 255))
        s.draw(im, s.root.find("Scene"), 0, 0)
        m = Image.new("L", im.size, 0); ImageDraw.Draw(m).ellipse((0, 0, 450*S-1, 450*S-1), fill=255)
        im.putalpha(m)
        return im.resize((size, size), Image.LANCZOS)

def sample(kind, W):   # stand-ins for icons the system provides
    im = Image.new("RGBA", (W, W), (0, 0, 0, 0)); d = ImageDraw.Draw(im); c = (255,) * 4
    if kind == "sun":
        d.ellipse((W*.3, W*.3, W*.7, W*.7), fill=c)
        for i in range(8):
            a = i * math.pi / 4
            d.line([(W/2 + r*W*math.cos(a), W/2 + r*W*math.sin(a)) for r in (.32, .46)], fill=c, width=max(1, W//11))
    else:
        d.pieslice((W*.22, W*.12, W*.78, W*.8), 180, 360, fill=c); d.rectangle((W*.22, W*.45, W*.78, W*.7), fill=c)
        d.rectangle((W*.12, W*.7, W*.88, W*.79), fill=c); d.pieslice((W*.38, W*.7, W*.62, W*.95), 0, 180, fill=c)
    return im

if __name__ == "__main__":
    p = argparse.ArgumentParser(); p.add_argument("out"); p.add_argument("--theme", type=int, default=0)
    p.add_argument("--ambient", action="store_true"); p.add_argument("--h24", action="store_true"); p.add_argument("--zone", default="OFF"); p.add_argument("--main", type=int, default=0); p.add_argument("--minor", type=int, default=0); p.add_argument("--seconds", type=int, default=1); p.add_argument("--set", nargs="*", default=[]); p.add_argument("--now", default="22:48:36")
    p.add_argument("--size", type=int, default=450)
    o = p.parse_args()
    d = dict(STEP_COUNT=7420, STEP_PERCENT=74, HEART_RATE=68, BATTERY_PERCENT=82, DAY_OF_WEEK=5, DAY=31, MONTH=12)
    d.update({k: int(v) for k, v in (x.split("=") for x in o.set)})
    R(o.theme, o.ambient, d, tuple(map(int, o.now.split(":"))), o.h24, o.zone, o.main, o.minor, o.seconds).render(o.size).save(o.out)
