#!/usr/bin/env python3
"""Checks the bezel layers: each option must drive its own ticks only, in every theme and second."""
import math
import render_preview as rp
from gen_watchface import ORIG_MAIN, ORIG_MINOR, THEMES, TICKS

rp.S = 2
D = dict(STEP_COUNT=0, STEP_PERCENT=0, HEART_RATE=0, BATTERY_PERCENT=50, DAY_OF_WEEK=5, DAY=31, MONTH=12)
rgb = lambda c: tuple(int(c[i:i + 2], 16) for i in (3, 5, 7))
near = lambda a, b: max(abs(x - y) for x, y in zip(a, b)) <= 14

def face(sec, **k):
    r = rp.R(k.pop("theme", 0), False, dict(D), (10, 10, sec), **k)
    for g in r.root.iter("Group"):                 # keep the row under the bezel and the bezel itself
        if g.get("name") == "active":
            last = next(i for i, e in enumerate(g) if "ticks_main" in rp.ET.tostring(e, "unicode"))
            for e in list(g)[last + 1:]: g.remove(e)
    for sc in r.root.iter("Scene"):
        for e in list(sc)[1:]: sc.remove(e)
    return r.render(900)

def at(im, ang, radius=213):
    a = math.radians(ang)
    return im.getpixel((round((225 + radius * math.sin(a)) * 2), round((225 - radius * math.cos(a)) * 2)))[:3]

n = 0
def check(im, sec, theme, m, mi, s):
    global n
    col = lambda i, o: rgb(TICKS[i][3] or o)
    for h in range(1, 12):
        assert near(at(im, h * 30, 216), col(m, ORIG_MAIN)), ("main", h, m); n += 1
    for i in range(1, 119):
        ang = i * 3 + 1.5
        want = col(s, None) if ang < sec * 6 + 6 else col(mi, ORIG_MINOR)
        assert near(at(im, ang), want), ("minor", i, sec, at(im, ang), want); n += 1
        if i % 10 not in (9, 0): assert near(at(im, i * 3 + 3), rgb(THEMES[theme][2])), ("gap", i); n += 1

for rp.CLIP in (True, False):
  for v in range(0, 101, 10):                     # the bars never touch the ticks
    D.update(STEP_PERCENT=v, BATTERY_PERCENT=100 - v); check(face(30), 30, 0, 0, 0, 1)
for m in range(len(TICKS)): check(face(30, main=m), 30, 0, m, 0, 1)
for i in range(len(TICKS)): check(face(30, minor=i), 30, 0, 0, i, 1)
for s in range(1, len(TICKS)): check(face(30, seconds=s), 30, 0, 0, 0, s)
for t in range(len(THEMES)): check(face(17, theme=t, main=2, minor=4, seconds=3), 17, t, 2, 4, 3)
for sec in range(60): check(face(sec, main=1, minor=9, seconds=2), sec, 0, 1, 9, 2)
print("ghiera corretta:", n, "punti controllati")
