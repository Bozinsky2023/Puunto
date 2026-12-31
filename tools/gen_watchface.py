#!/usr/bin/env python3
"""Generates res/raw/watchface.xml and res/values/strings.xml (Watch Face Format v1, Wear OS 4)."""
import itertools, math, os, re

RES = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "app", "src", "main", "res")
STRIDE_KM = 0.00075      # stima: 75 cm a passo
KCAL_STEP = 0.04         # stima: 40 kcal ogni 1000 passi

# id, nome, sfondo, cifre, accento
THEMES = [("mono", "Bianco", "#FF000000", "#FFF4F4F0", "#FFF4F4F0"),
          ("coral", "Bianco / corallo", "#FF000000", "#FFF4F4F0", "#FFFF6B4A"),
          ("amber", "Ambra", "#FF000000", "#FFFFB733", "#FFFFE0A6"),
          ("aqua", "Acquamarina", "#FF000000", "#FF7FFFD4", "#FFF4F4F0"),
          ("turquoise", "Turchese", "#FF000000", "#FF40E0D0", "#FFFFC24A"),
          ("red", "Rosso notte", "#FF000000", "#FFFF5A4F", "#FFFF9C94"),
          ("ice", "Ghiaccio", "#FF0B1524", "#FFD6E8FF", "#FF6FB4FF"),
          ("paper", "Chiaro", "#FFE6E8E1", "#FF16181A", "#FFC23A1C"),
          ("suunto", "Stile Suunto", "#FF000000", "#FFFFFFFF", "#FF147EAB"),
          ("olive", "Oliva chiarissimo", "#FF000000", "#FFF0F3DC", "#FFE9EDB8")]
# colori delle tacche: il colore che caratterizza ogni tema, piu quelli dell'immagine originale
TICKS = [("orig", "Originale", "Original", None), ("white", "Bianco", "White", "#FFF4F4F0"),
         ("coral", "Corallo", "Coral", "#FFFF6B4A"), ("amber", "Ambra", "Amber", "#FFFFB733"),
         ("aqua", "Acquamarina", "Aquamarine", "#FF7FFFD4"), ("turquoise", "Turchese", "Turquoise", "#FF40E0D0"),
         ("red", "Rosso notte", "Night red", "#FFFF5A4F"), ("ice", "Ghiaccio", "Ice", "#FF6FB4FF"),
         ("black", "Nero (tema Chiaro)", "Black, for the Light theme", "#FF16181A"),
         ("suunto", "Stile Suunto", "Suunto style", "#FF147EAB"), ("olive", "Oliva chiarissimo", "Palest olive", "#FFF0F3DC")]
ORIG_MAIN, ORIG_MINOR = "#FFA4A4A4", "#FF343434"
# sigla, nome, nome inglese, fuso IANA (l'ora legale la gestisce il sistema)
ZONES = [("ROM", "Roma", "Rome", "Europe/Rome"), ("UTC", "UTC", "UTC", "Etc/UTC"),
         ("ANC", "Anchorage", "Anchorage", "America/Anchorage"), ("ATH", "Atene", "Athens", "Europe/Athens"),
         ("AKL", "Auckland", "Auckland", "Pacific/Auckland"), ("PDL", "Azzorre", "Azores", "Atlantic/Azores"),
         ("BKK", "Bangkok", "Bangkok", "Asia/Bangkok"), ("BOG", "Bogotà", "Bogota", "America/Bogota"),
         ("BUE", "Buenos Aires", "Buenos Aires", "America/Argentina/Buenos_Aires"),
         ("LPA", "Canarie", "Canary Islands", "Atlantic/Canary"), ("CCS", "Caracas", "Caracas", "America/Caracas"),
         ("CHI", "Chicago", "Chicago", "America/Chicago"), ("MEX", "Città del Messico", "Mexico City", "America/Mexico_City"),
         ("DAC", "Dacca", "Dhaka", "Asia/Dhaka"), ("DEL", "Delhi", "Delhi", "Asia/Kolkata"),
         ("DEN", "Denver", "Denver", "America/Denver"), ("DXB", "Dubai", "Dubai", "Asia/Dubai"),
         ("JKT", "Giacarta", "Jakarta", "Asia/Jakarta"), ("HKG", "Hong Kong", "Hong Kong", "Asia/Hong_Kong"),
         ("HNL", "Honolulu", "Honolulu", "Pacific/Honolulu"), ("CAI", "Il Cairo", "Cairo", "Africa/Cairo"),
         ("IST", "Istanbul", "Istanbul", "Europe/Istanbul"), ("JNB", "Johannesburg", "Johannesburg", "Africa/Johannesburg"),
         ("KHI", "Karachi", "Karachi", "Asia/Karachi"), ("LOS", "Lagos", "Lagos", "Africa/Lagos"),
         ("LIS", "Lisbona", "Lisbon", "Europe/Lisbon"), ("LON", "Londra", "London", "Europe/London"),
         ("LAX", "Los Angeles", "Los Angeles", "America/Los_Angeles"), ("MLE", "Maldive", "Maldives", "Indian/Maldives"),
         ("MRU", "Mauritius", "Mauritius", "Indian/Mauritius"), ("MOW", "Mosca", "Moscow", "Europe/Moscow"),
         ("NBO", "Nairobi", "Nairobi", "Africa/Nairobi"), ("NYC", "New York", "New York", "America/New_York"),
         ("BJS", "Pechino", "Beijing", "Asia/Shanghai"), ("PER", "Perth", "Perth", "Australia/Perth"),
         ("REK", "Reykjavik", "Reykjavik", "Atlantic/Reykjavik"), ("SAO", "San Paolo", "Sao Paulo", "America/Sao_Paulo"),
         ("SCL", "Santiago", "Santiago", "America/Santiago"), ("SEL", "Seul", "Seoul", "Asia/Seoul"),
         ("SIN", "Singapore", "Singapore", "Asia/Singapore"), ("SYD", "Sydney", "Sydney", "Australia/Sydney"),
         ("TYO", "Tokyo", "Tokyo", "Asia/Tokyo")]
BG, FG, AC = (f"[CONFIGURATION.themeColor.{i}]" for i in range(3))
DOW = ["DOM", "LUN", "MAR", "MER", "GIO", "VEN", "SAB"]
MON = ["GEN", "FEB", "MAR", "APR", "MAG", "GIU", "LUG", "AGO", "SET", "OTT", "NOV", "DIC"]
TXT, DOT = "puunto_text", "puunto_matrix"

def esc(s): return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")
def tpl(fmt, *ex): return f"<Template>{fmt}" + "".join(f'<Parameter expression="{esc(e)}"/>' for e in ex) + "</Template>"
def text(x, y, w, h, font, size, color, content, align="CENTER", alpha=255, extra=""):
    a = f' alpha="{alpha}"' if alpha != 255 else ""
    return (f'<PartText x="{x}" y="{y}" width="{w}" height="{h}"{a}>{extra}<Text align="{align}">'
            f'<Font family="{font}" size="{size}" color="{color}">{content}</Font></Text></PartText>')
def launch(t): return f'<Launch target="{t}"/>'
def image(x, y, s, res, color, alpha=255):
    return (f'<PartImage x="{x}" y="{y}" width="{s}" height="{s}" tintColor="{color}" alpha="{alpha}">'
            f'<Image resource="{res}"/></PartImage>')
def cond(x, y, w, h, cases, default):
    """cases: [(expression, body)]"""
    ex = "".join(f'<Expression name="e{i}">{esc(e)}</Expression>' for i, (e, _) in enumerate(cases))
    cm = "".join(f'<Compare expression="e{i}">{b}</Compare>' for i, (_, b) in enumerate(cases))
    return (f'<Group name="G" x="{x}" y="{y}" width="{w}" height="{h}"><Condition><Expressions>{ex}</Expressions>'
            f'{cm}<Default>{default}</Default></Condition></Group>')
def clock(x, y, w, h, hf, size, color, zone=None):
    return (f'<DigitalClock x="{x}" y="{y}" width="{w}" height="{h}">'
            + (f'<Localization timeZone="{zone}"/>' if zone else "") + f'<TimeText format="hh:mm" hourFormat="{hf}" '
            f'align="CENTER" x="0" y="0" width="{w}" height="{h}"><Font family="{DOT}" size="{size}" color="{color}"/>'
            f'</TimeText></DigitalClock>')

def date(color, y):
    d = lambda s: text(0, 0, 54, 30, TXT, 23, color, s, "END")
    m = lambda s: text(0, 0, 54, 30, TXT, 23, color, s, "START")
    return (cond(150, y, 54, 30, [(f"[DAY_OF_WEEK] == {i+1}", d(DOW[i])) for i in range(6)], d(DOW[6]))
            + text(201, y, 48, 30, TXT, 23, color, tpl("%s", "[DAY]"))
            + cond(246, y, 54, 30, [(f"[MONTH] == {i+1}", m(MON[i])) for i in range(11)], m(MON[11])))

def bezel():
    """Ring of minor ticks in their own colour, an arc in the seconds colour that grows over it, then
    the background-coloured mask with the ticks cut out, and the hour ticks on top."""
    arc = lambda cfg, end, tr="": (f'<Arc centerX="225" centerY="225" width="426" height="426" startAngle="0.3" endAngle="{end}">'
                                   f'{tr}<Stroke color="[CONFIGURATION.{cfg}.0]" thickness="17"/></Arc>')
    layer = lambda res, col: (f'<PartImage x="0" y="0" width="450" height="450" tintColor="{col}">'
                              f'<Image resource="{res}"/></PartImage>')
    part = lambda b: f'<PartDraw x="0" y="0" width="450" height="450">{b}</PartDraw>'
    return (part(arc("minorColor", 359.7))
            + part(arc("secondsColor", 5.7, '<Transform target="endAngle" value="[SECOND] * 6 + 5.7"/>'))
            + layer("ticks_mask", BG) + layer("ticks_main", "[CONFIGURATION.mainColor.0]"))

DOT_P, DOT_D = 9, 6.4        # pitch and size of the dots in the two progress bars

def dots10(x, y, percent, mirror=False):
    """10 dots; the veil slides away as the value grows, leftwards in the mirrored bar."""
    w, o = DOT_P * 10, (DOT_P - DOT_D) / 2
    dots = "".join(f'<Ellipse x="{i*DOT_P+o:.1f}" y="1" width="{DOT_D}" height="{DOT_D}"><Fill color="{AC}"/></Ellipse>' for i in range(10))
    move = f"round({percent} / 10) * {-DOT_P if mirror else DOT_P}"
    veil = (f'<PartDraw x="{x}" y="{y}" width="{w}" height="9" alpha="190"><Rectangle x="0" y="0" width="{w}" height="9">'
            f'<Transform target="x" value="{move}"/><Fill color="{BG}"/></Rectangle></PartDraw>')
    return f'<PartDraw x="{x}" y="{y}" width="{w}" height="9">{dots}</PartDraw>' + veil

STEPS = "clamp([STEP_PERCENT], 0, 100)"
STEPS_TXT = 'numberFormat("0", clamp([STEP_PERCENT], 0, 999))'
PCT = 18                     # size of the percentages

def pct_left(right, y, expr):
    """Percentage ending at x = right. "%" is fixed text, since "%%" in a Template is undocumented."""
    return (text(right - 17, y, 18, 22, TXT, PCT, FG, "%", "START")
            + text(right - 18 - 40, y, 40, 22, TXT, PCT, FG, tpl("%s", expr), "END"))

def pct_from(left, y, src, expr):
    """Percentage starting at x = left: the position of "%" depends on the number of digits."""
    v = lambda n: ('<Group name="G" x="0" y="0" width="64" height="22">' + text(0, 0, n + 6, 22, TXT, PCT, FG, tpl("%s", expr), "END")
                   + text(n + 7, 0, 18, 22, TXT, PCT, FG, "%", "START") + "</Group>")
    return cond(left - 6, y, 64, 22, [(f"{src} >= 100", v(27)), (f"{src} < 10", v(9))], v(18))

def progress_row(y=317):
    """Mirror-image row: icons in the middle, bars filling outwards, percentages at the ends.
    Drawn before the bezel, whose mask hides whatever part of the sliding veils sticks out."""
    return (image(203, y + 3, 18, "ic_steps", FG, 200) + dots10(108, y + 8, STEPS, True) + pct_left(103, y, STEPS_TXT)
            + f'<Group name="G" x="228" y="{y}" width="168" height="22">' + launch("BATTERY_STATUS")
            + image(0, 1, 20, "ic_battery", FG, 200) + dots10(24, 8, "[BATTERY_PERCENT]")
            + pct_from(118, 0, "[BATTERY_PERCENT]", "[BATTERY_PERCENT]") + "</Group>")

def metric(cx, y, label, body_expr, zero=None, target=None):
    w = 88
    val = text(0, 0, w, 32, TXT, 28, FG, tpl("%s", body_expr))
    if zero:
        val = cond(0, 0, w, 32, [(zero, text(0, 0, w, 32, TXT, 28, FG, "--"))], val)
    return (f'<Group name="G" x="{cx - w//2}" y="{y}" width="{w}" height="48">' + (launch(target) if target else "")
            + val + text(0, 29, w, 18, TXT, 14, FG, label, alpha=185) + "</Group>")

def shortcut(cx, y, icon, target):
    return (f'<Group name="G" x="{cx-23}" y="{y}" width="46" height="46">{launch(target)}'
            f'<PartDraw x="0" y="0" width="46" height="46" alpha="34"><Ellipse x="0" y="0" width="46" height="46">'
            f'<Fill color="{FG}"/></Ellipse></PartDraw>{image(10, 10, 26, icon, FG)}</Group>')

def slot(sid, name, x, y, provider):
    w, h = 68, 52
    img = '<PartImage x="14" y="6" width="40" height="40"%s><Image resource="[COMPLICATION.%s]"/></PartImage>'
    body = (f'<PartImage x="24" y="1" width="20" height="20" tintColor="{FG}"><Image '
            f'resource="[COMPLICATION.MONOCHROMATIC_IMAGE]"/></PartImage>'
            + text(0, 24, w, 24, TXT, 19, FG, tpl("%s", "[COMPLICATION.TEXT]")))
    comps = ('<Complication type="MONOCHROMATIC_IMAGE">' + img % (f' tintColor="{FG}"', "MONOCHROMATIC_IMAGE") + "</Complication>"
             '<Complication type="SMALL_IMAGE">' + img % ("", "SMALL_IMAGE") + "</Complication>"
             + "".join(f'<Complication type="{t}">{body}</Complication>' for t in ("SHORT_TEXT", "RANGED_VALUE")))
    return (f'<ComplicationSlot slotId="{sid}" name="{name}" displayName="@string/slot_{name}" x="{x}" y="{y}" width="{w}" '
            f'height="{h}" supportedTypes="SHORT_TEXT RANGED_VALUE MONOCHROMATIC_IMAGE SMALL_IMAGE" isCustomizable="TRUE">'
            f'<DefaultProviderPolicy defaultSystemProvider="{provider}" defaultSystemProviderType="SHORT_TEXT"/>'
            f'<BoundingBox x="0" y="0" width="{w}" height="{h}"/>{comps}</ComplicationSlot>')

DIGIT_X, DIGIT_Y, DW, DH = (35, 123, 254, 342), 150, 73, 102

def pic(res, color, x=0, y=DIGIT_Y, w=DW, alpha=255):
    return (f'<PartImage x="{x}" y="{y}" width="{w}" height="{DH}" tintColor="{color}" alpha="{alpha}">'
            f'<Image resource="{res}"/></PartImage>')

def by_format(h24, h12):
    """Picks one of two bodies from the user's 12/24 h switch. Keep it small, and never inside a
    ComplicationSlot: on Atlas Watch duplicated option content crashed the watch face."""
    g = lambda b: f'<Group name="G" x="0" y="0" width="450" height="450">{b}</Group>'
    return (f'<BooleanConfiguration id="use24h"><BooleanOption id="TRUE">{g(h24)}</BooleanOption>'
            f'<BooleanOption id="FALSE">{g(h12)}</BooleanOption></BooleanConfiguration>')

def second_zone():
    """City clock drawn over the normal small clock, on a patch of background colour, in the same
    format as the large clock. Options cannot be nested, so the format is compared in a Condition;
    clock and label always share a branch, so the label is right whichever branch is drawn."""
    patch = (f'<PartDraw x="150" y="86" width="150" height="42"><Rectangle x="0" y="0" width="150" height="42">'
             f'<Fill color="{BG}"/></Rectangle></PartDraw>')
    g = lambda b, w=450, h=450: f'<Group name="G" x="0" y="0" width="{w}" height="{h}">{b}</Group>'
    off = (f'<PartDraw x="224" y="86" width="2" height="1" alpha="0"><Rectangle x="0" y="0" width="2" height="1">'
           f'<Fill color="{BG}"/></Rectangle></PartDraw>')
    o = f'<ListOption id="OFF">{g(off)}</ListOption>'
    for code, _, _, zone in ZONES:
        ampm_zone = (f'<DigitalClock x="271" y="87" width="32" height="20"><Localization timeZone="{zone}"/><TimeText format="hh" '
                     f'hourFormat="24" align="START" x="0" y="0" width="32" height="20"><Font family="puunto_ampm" size="15" color="{AC}"/>'
                     f'</TimeText></DigitalClock>')
        h12 = g(clock(144, 88, 135, 38, "12", 36, AC, zone) + ampm_zone)
        h24 = g(clock(144, 88, 135, 38, "24", 36, AC, zone) + text(271, 87, 32, 20, TXT, 15, AC, "24h", "START"))
        o += (f'<ListOption id="{code}">' + g(patch + cond(0, 0, 450, 450, [('[CONFIGURATION.use24h] == "FALSE"', h12)], h24)
              + text(271, 104, 32, 20, TXT, 15, AC, code, "START")) + "</ListOption>")
    return f'<ListConfiguration id="zone">{o}</ListConfiguration>'

def big_digits(color, first, cases):
    return "".join(cond(x, DIGIT_Y, DW, DH, c, dflt) for x, (c, dflt) in zip(DIGIT_X[first:], cases))

def big_hours(color, h24):
    """Large time is made of images, so its size never depends on the text engine."""
    d = lambda n: pic(f"d{n}", color, y=0)
    if h24:
        tens, src = [("[HOUR_0_23] >= 20", d(2)), ("([HOUR_0_23] >= 10) && ([HOUR_0_23] < 20)", d(1))], "HOUR_0_23"
    else:
        tens, src = [("[HOUR_1_12] >= 10", d(1))], "HOUR_1_12"
    return big_digits(color, 0, [(tens, d(0)), ([(f"([{src}] % 10) == {n}", d(n)) for n in range(9)], d(9))])

def big_minutes(color, off=False):
    d = lambda n: pic(f"d{n}", color, y=0)
    tens = [(f"([MINUTE] >= {n*10}) && ([MINUTE] < {n*10+10})", d(n)) for n in range(5)]
    units = [(f"([MINUTE] % 10) == {n}", d(n)) for n in range(9)]
    o = "".join(pic("d_off", color, x, alpha=30) for x in DIGIT_X) if off else ""
    return o + big_digits(color, 2, [(tens, d(5)), (units, d(9))]) + pic("d_colon", color, 213, w=24)

def ampm(color, x=203, y=232, w=44, size=17):
    t = lambda s: text(0, 0, w, 20, TXT, size, color, s)
    return cond(x, y, w, 20, [("[AMPM_STATE] == 0", t("AM"))], t("PM"))

def active():
    o = [progress_row(), bezel(), f'<Group name="G" x="140" y="40" width="170" height="32">{launch("CALENDAR")}'
         + re.sub(r'x="(\d+)" y="40"', lambda m: f'x="{int(m[1]) - 140}" y="0"', date(FG, 40)) + "</Group>"]
    o.append(big_minutes(FG, off=True))
    # the small clock always shows the other format; AM/PM follows whichever is the 12 h one
    o.append(by_format(big_hours(FG, True) + clock(150, 88, 135, 38, "12", 36, AC) + ampm(AC, 271, 105, 27, 15),
                       big_hours(FG, False) + clock(164, 88, 135, 38, "24", 36, AC) + ampm(AC)))
    o.append(second_zone())
    my = 263
    o.append(metric(90, my, "PASSI", "[STEP_COUNT]"))
    o.append(metric(180, my, "KM", f'numberFormat("0.00", [STEP_COUNT] * {STRIDE_KM})'))
    o.append(metric(270, my, "KCAL", f'numberFormat("0", [STEP_COUNT] * {KCAL_STEP})'))
    o.append(metric(360, my, "BPM", "[HEART_RATE]", zero="[HEART_RATE] <= 0", target="HEALTH_HEART_RATE"))
    for cx, ic, tg in ((144, "ic_phone", "PHONE"), (198, "ic_message", "MESSAGE"),
                       (252, "ic_music", "MUSIC_PLAYER"), (306, "ic_settings", "SETTINGS")):
        o.append(shortcut(cx, 350, ic, tg))
    return "\n".join(o)

def ambient():
    return date("#FF8E9399", 84) + big_minutes("#FFB9BDC2") + by_format(
        big_hours("#FFB9BDC2", True), big_hours("#FFB9BDC2", False) + ampm("#FF8E9399"))

def main():
    opts = "".join(f'<ColorOption id="{i}" displayName="@string/theme_{k}" colors="{b} {f} {a}"/>'
                   for i, (k, _, b, f, a) in enumerate(THEMES))
    # every option repeats its colour: with a single colour the watch ignores the user's choice
    ticks = lambda orig=None: "".join(f'<ColorOption id="{i}" displayName="@string/tick_{k}" colors="{c or orig} {c or orig}"/>'
                                 for i, (k, _, _, c) in enumerate(TICKS) if c or orig)
    zones = "".join(f'<ListOption id="{c}" displayName="@string/zone_{c.lower()}"/>' for c, *_ in ZONES)
    xml = f'''<?xml version="1.0" encoding="utf-8"?>
<!-- Puunto: Watch Face Format v1 (Wear OS 4+). Generated by tools/gen_watchface.py -->
<WatchFace width="450" height="450" clipShape="CIRCLE">
<Metadata key="CLOCK_TYPE" value="DIGITAL"/>
<Metadata key="PREVIEW_TIME" value="22:48:36"/>
<UserConfigurations>
<ColorConfiguration id="themeColor" displayName="@string/cfg_theme" defaultValue="0">{opts}</ColorConfiguration>
<ColorConfiguration id="mainColor" displayName="@string/cfg_main" defaultValue="0">{ticks(ORIG_MAIN)}</ColorConfiguration>
<ColorConfiguration id="minorColor" displayName="@string/cfg_minor" defaultValue="0">{ticks(ORIG_MINOR)}</ColorConfiguration>
<ColorConfiguration id="secondsColor" displayName="@string/cfg_seconds" defaultValue="1">{ticks()}</ColorConfiguration>
<BooleanConfiguration id="use24h" displayName="@string/cfg_24h" defaultValue="FALSE"/>
<ListConfiguration id="zone" displayName="@string/cfg_zone" defaultValue="OFF"><ListOption id="OFF" displayName="@string/zone_off"/>{zones}</ListConfiguration>
</UserConfigurations>
<Scene backgroundColor="#FF000000">
<Group name="active" x="0" y="0" width="450" height="450" alpha="255">
<Variant mode="AMBIENT" target="alpha" value="0"/>
<PartDraw x="0" y="0" width="450" height="450"><Rectangle x="0" y="0" width="450" height="450"><Fill color="{BG}"/></Rectangle></PartDraw>
{active()}
</Group>
{slot(0, "left", 82, 80, "SUNRISE_SUNSET")}
{slot(1, "right", 300, 80, "UNREAD_NOTIFICATION_COUNT")}
<Group name="ambient" x="0" y="0" width="450" height="450" alpha="0">
<Variant mode="AMBIENT" target="alpha" value="255"/>
<PartDraw x="0" y="0" width="450" height="450"><Rectangle x="0" y="0" width="450" height="450"><Fill color="#FF000000"/></Rectangle></PartDraw>
{ambient()}
</Group>
</Scene>
</WatchFace>
'''
    assert all(len(c.split()) > 1 for c in re.findall(r'colors="([^"]+)"', xml)), "serve piu di un colore per opzione"
    n = itertools.count(1)
    xml = re.sub(r'<Group name="G"', lambda m: f'<Group name="g{next(n)}"', xml)
    open(os.path.join(RES, "raw", "watchface.xml"), "w").write(xml)
    s = {"app_name": "Puunto", "cfg_theme": "Colori", "cfg_main": "Tacche principali", "cfg_minor": "Tacche secondarie", "cfg_seconds": "Secondi",
         "cfg_24h": "Formato 24 ore", "cfg_zone": "Secondo fuso orario", "zone_off": "Spento", "slot_left": "In alto a sinistra", "slot_right": "In alto a destra"}
    s.update({f"theme_{k}": v for k, v, *_ in THEMES})
    s.update({f"tick_{k}": n for k, n, *_ in TICKS})
    s.update({f"zone_{c.lower()}": f"{n} ({c})" if n != c else n for c, n, *_ in ZONES})
    open(os.path.join(RES, "values", "strings.xml"), "w").write('<?xml version="1.0" encoding="utf-8"?>\n<resources>\n'
        + "".join(f'    <string name="{k}">{v}</string>\n' for k, v in s.items()) + "</resources>\n")

if __name__ == "__main__":
    main()
