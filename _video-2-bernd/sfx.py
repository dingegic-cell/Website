"""Sound effects for the Bernd chat story, timed to video.html (design times, warped by timeline.json if present)."""
import json, os, wave, numpy as np
from sfxlib import *

DESIGN_DUR = 29.5
TL = json.load(open("timeline.json")) if os.path.exists("timeline.json") else {"total": DESIGN_DUR, "warp": [[0, 0], [DESIGN_DUR, DESIGN_DUR]]}
DUR = TL["total"]
def to_real(d):
    w = TL["warp"]
    for (r0, d0), (r1, d1) in zip(w, w[1:]):
        if d <= d1: return r0 + (r1 - r0) * (d - d0) / (d1 - d0)
    return w[-1][0]
L = np.zeros(int(SR * DUR) + SR); R = np.zeros_like(L)
def add(t, sig, gain=1.0, pan=0.0):
    i = int(to_real(t) * SR); sig = sig[: max(0, len(L) - i)] * gain
    L[i:i + len(sig)] += sig * np.sqrt((1 - pan) / 2) * 1.414; R[i:i + len(sig)] += sig * np.sqrt((1 + pan) / 2) * 1.414

def send():      # messenger "sent": short upward swoosh + soft pop
    n = int(.12 * SR); tt = np.arange(n) / SR; f = 600 + 900 * tt / tt[-1]
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * env_exp(n, .03) * .6 + whoosh(.12, up=True, bright=1.2)[:n] * .25
def receive():   # two soft tones
    n = int(.35 * SR); tt = np.arange(n) / SR; x = np.zeros(n)
    for off, f in [(0, 880), (int(.09 * SR), 1320)]:
        m = n - off; x[off:] += np.sin(2 * np.pi * f * tt[:m]) * env_exp(m, .08)
    return x * .5
def typing(dur):  # soft keyboard taps
    n = int(dur * SR); x = np.zeros(n); t = 0.0
    while t < dur - .05:
        c = click(); i = int(t * SR); x[i:i + len(c)] += c[: n - i] * (.25 + .2 * rng.random()); t += .07 + .09 * rng.random()
    return x
def whistle_fall(dur=.75):  # cartoon falling whistle
    n = int(dur * SR); tt = np.arange(n) / SR; f = 2200 - 1500 * (tt / dur) ** 1.3
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.minimum(1, tt / .05) * .35
def register():
    n = int(1.2 * SR); x = np.zeros(n); c = shutter(); x[:len(c)] += c * .8
    d = ding(); off = int(.07 * SR); x[off:] += d[: n - off] * 1.6; return x

MSGS = [  # (time, side, typing, fx, kind) mirrors video.html
 (2.2, "r", None, None, "t"), (4.4, "l", 3.5, None, "t"), (6.3, "l", 5.6, None, "t"), (8.5, "l", 7.6, "shock", "t"),
 (10.2, "r", None, None, "t"), (11.6, "r", None, "laugh", "t"), (13.6, "r", None, None, "t"), (15.0, "l", 14.4, None, "t"),
 (16.3, "r", None, None, "photos"), (17.5, None, None, None, "divider"), (18.3, "l", None, None, "video"), (19.6, "l", None, None, "t"),
 (20.9, "r", None, None, "t"), (22.5, "l", 21.7, "price", "t"), (23.9, "r", None, "drop", "t"),
]
add(0.05, pop(), .6); add(0.05, whoosh(.3, bright=.8), .3)                 # hook caption
add(1.9, whoosh(.35, bright=.6), .3)
for t, side, ty, fx, kind in MSGS:
    if ty is not None: add(ty + .1, typing(max(.1, to_real(t) - to_real(ty) - .2)), .5, -.3)
    if kind == "divider": add(t, ding(), .25); add(t - .2, whoosh(.5, bright=.4), .25); continue
    if kind == "photos":
        for k in range(3): add(t + k * .12, shutter(), .45, .3)
        continue
    add(t, send() if side == "r" else receive(), .7, .35 if side == "r" else -.35)
    if fx == "shock": add(t + .02, impact(1.0), .9)
    if fx == "price": add(t + .02, register(), .8); add(t, impact(.5), .5)
add(12.55, whoosh(.55, bright=1.0), .6, .6)                                 # swipe to the second chat
add(24.3, whistle_fall(), .7); add(25.05, impact(1.1), 1.0)                 # croissant falls
add(END := 25.6, whoosh(.5, bright=.6), .4); add(END + .15, impact(.6), .6)
add(END + 1.2, pop(), .6); add(END + 1.4, click(), .4)

st = np.stack([L, R], 1)[: int(SR * DUR)]
st = np.tanh(st / np.abs(st).max() * 1.3); st = st / np.abs(st).max() * .89
with wave.open("sfx.wav", "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((st * 32767).astype("<i2").tobytes())
print("ok", DUR)
