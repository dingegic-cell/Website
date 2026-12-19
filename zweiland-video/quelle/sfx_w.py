import json, wave, sys, numpy as np
OUT = sys.argv[1] if len(sys.argv) > 1 else 'sfx.wav'
SR = 48000
DUR = 38.8
rng = np.random.default_rng(42)
mix = np.zeros((int(SR * DUR), 2))

def lp(x, fc):
    a = np.exp(-2 * np.pi * fc / SR); y = np.empty_like(x); s = 0.0
    for i, v in enumerate(x):
        s = (1 - a) * v + a * s; y[i] = s
    return y

def hp(x, fc):
    return x - lp(x, fc)

def env(n, att, dec):
    t = np.arange(n) / SR
    e = np.exp(-t / dec)
    a = int(att * SR)
    if a > 0: e[:a] *= np.linspace(0, 1, a)
    return e

WP = json.load(open('warp.json'))
def inv(t):
    for (u0, t0), (u1, t1) in zip(WP, WP[1:]):
        if t0 <= t <= t1:
            return u0 + (t - t0) * (u1 - u0) / (t1 - t0)
    return t
def add(t0, sig, gain=1.0, pan=0.0):
    t0 = inv(t0)
    i = int(t0 * SR); n = min(len(sig), len(mix) - i)
    l = np.cos((pan + 1) * np.pi / 4); r = np.sin((pan + 1) * np.pi / 4)
    mix[i:i+n, 0] += sig[:n] * gain * l * 1.414
    mix[i:i+n, 1] += sig[:n] * gain * r * 1.414

def stamp(big=True):
    n = int(SR * (0.45 if big else 0.3)); t = np.arange(n) / SR
    f = (90 if big else 130) * np.exp(-t * 18) + 45
    body = np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.001, 0.09 if big else 0.06)
    click = hp(rng.standard_normal(n), 1800) * env(n, 0, 0.008)
    thud = lp(rng.standard_normal(n), 400) * env(n, 0.001, 0.05)
    s = body * 0.9 + click * 0.5 + thud * 1.6
    return s / np.max(np.abs(s))

def whoosh(d=0.5, f0=600, f1=3000):
    n = int(SR * d); x = rng.standard_normal(n)
    t = np.linspace(0, 1, n); e = np.sin(np.pi * t) ** 2
    # sweeping band via two lowpass stages with time-varying mix
    a = lp(x, f0); b = lp(x, f1)
    s = (a * (1 - t) + hp(b, 300) * t) * e
    return s / np.max(np.abs(s))

def paper(d=0.22):
    n = int(SR * d); x = hp(rng.standard_normal(n), 2500)
    mod = 0.6 + 0.4 * np.abs(np.sin(np.linspace(0, 9, n) + rng.random(n) * 0.6))
    s = x * mod * np.sin(np.linspace(0, np.pi, n)) ** 1.5
    return s / np.max(np.abs(s))

def pop():
    n = int(SR * 0.06); t = np.arange(n) / SR
    f = 700 * np.exp(-t * 60) + 180
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.0005, 0.012)
    return s / np.max(np.abs(s))

def tick():
    n = int(SR * 0.025)
    s = hp(rng.standard_normal(n), 3000) * env(n, 0, 0.003) + lp(rng.standard_normal(n), 1200) * env(n, 0, 0.004) * 0.6
    return s / np.max(np.abs(s))

def pen(d=0.35):
    n = int(SR * d); x = hp(lp(rng.standard_normal(n), 6000), 1500)
    t = np.arange(n) / SR
    mod = (0.5 + 0.5 * np.sin(2 * np.pi * 22 * t)) * np.sin(np.pi * t / d)
    s = x * mod
    return s / np.max(np.abs(s))

def marker(d=0.35):
    n = int(SR * d); x = lp(hp(rng.standard_normal(n), 900), 4000)
    t = np.arange(n) / SR
    s = x * np.sin(np.pi * t / d) ** 0.7 * (0.8 + 0.2 * np.sin(2 * np.pi * 40 * t))
    return s / np.max(np.abs(s))

def heart():
    a = pop(); b = tick()
    s = np.zeros(int(SR * 0.08)); s[:len(a)] += a; s[:len(b)] += b * 0.4
    return s / np.max(np.abs(s))

def coin():
    n = int(SR * 0.35); t = np.arange(n) / SR
    s = sum(a * np.sin(2 * np.pi * f * t + rng.random() * 6) * np.exp(-t * d) for f, a, d in
            [(2950, 1, 14), (4170, .7, 18), (5630, .5, 22), (7380, .35, 28), (1730, .4, 30)])
    s = s + hp(rng.standard_normal(n), 4000) * env(n, 0, 0.004) * 0.8
    return s / np.max(np.abs(s))

T = json.load(open('times.json'))

# Szene 1
add(0.0, whoosh(0.4, 400, 2500), 0.35)
add(0.6, stamp(True), 0.9)
add(1.05, marker(0.4), 0.25)
# Szene 2
add(1.9, paper(), 0.3)
add(2.0, whoosh(0.8, 300, 2000), 0.45)
add(2.72, pop(), 0.35)
add(3.2, stamp(False), 0.55, -0.4)
add(3.6, stamp(False), 0.55, 0.4)
add(2.55, marker(0.35), 0.2)
# Szene 3
add(5.9, paper(), 0.3)
add(6.55, marker(0.35), 0.2)
for i, t in enumerate(T['people']):
    add(t + 0.3, pop(), 0.22 + 0.06 * rng.random(), -0.5 if i % 2 == 0 else 0.5)
# Szene 4
add(10.9, paper(), 0.3)
add(11.0, whoosh(0.55, 500, 3500), 0.5)
add(11.45, stamp(False), 0.35)
add(11.55, marker(0.35), 0.2)
add(12.4, pen(0.36), 0.4, -0.3)
add(13.6, pen(0.36), 0.4, 0.3)
add(16.8, whoosh(0.4, 600, 3000), 0.35)
# Szene 5
add(16.9, paper(), 0.25)
add(17.05, whoosh(0.4, 300, 1500), 0.3)
add(17.55, marker(0.35), 0.2)
for t in T['ticks']:
    add(t, tick(), 0.5)
add(20.35, stamp(True), 0.85)
# Szene 6
add(20.9, paper(), 0.3)
add(21.3, pop(), 0.3)
add(21.55, marker(0.35), 0.2)
add(21.6, whoosh(0.4, 800, 3500), 0.3, -0.3)
add(22.0, whoosh(0.4, 800, 3500), 0.3, 0.3)
add(23.2, heart(), 0.55, -0.2)
add(24.4, heart(), 0.55, 0.2)
# Szene 7: Mi Fr So
add(26.85, paper(), 0.3)
add(27.0, whoosh(0.5, 400, 2500), 0.35)
add(27.55, marker(0.35), 0.2)
for i in range(3):
    add(27.6 + i * 0.5, stamp(False), 0.6, (-0.4, 0, 0.4)[i])
add(29.3, marker(0.3), 0.25, 0.4)
add(29.7, stamp(True), 0.8, 0.3)
# Szene 8: Steuern
add(30.85, paper(), 0.3)
add(31.0, whoosh(0.5, 400, 2500), 0.35)
add(31.55, marker(0.35), 0.2)
add(32.0, stamp(True), 0.95)
for i, t in enumerate(T['coins']):
    add(t, coin(), 0.35 + 0.1 * rng.random(), rng.uniform(-0.6, 0.6))
# Szene 9: Folgen
add(34.85, paper(), 0.3)
add(35.0, whoosh(0.6, 300, 2500), 0.4)
add(35.55, marker(0.35), 0.2)
add(35.65, pop(), 0.45)
add(36.6, stamp(True), 0.9)

# leiser Raumton (Papier/Zimmer), damit es nicht "tot" klingt
room = lp(rng.standard_normal(len(mix)), 300) * 0.004
mix[:, 0] += room; mix[:, 1] += room

peak = np.max(np.abs(mix)); mix = mix / peak * 0.89
# Fade out
fo = int(SR * 0.4); mix[-fo:] *= np.linspace(1, 0, fo)[:, None]
pcm = (mix * 32767).astype('<i2')
with wave.open(OUT, 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
print('ok', len(T['ticks']), 'ticks')
