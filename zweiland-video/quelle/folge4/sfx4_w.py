import json, wave, numpy as np
SR = 48000
DUR = 43.6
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

WP = json.load(open('warp4.json'))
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


def coin():
    n = int(SR * 0.35); t = np.arange(n) / SR
    s = sum(a * np.sin(2 * np.pi * f * t + rng.random() * 6) * np.exp(-t * d) for f, a, d in
            [(2950, 1, 14), (4170, .7, 18), (5630, .5, 22), (7380, .35, 28), (1730, .4, 30)])
    s = s + hp(rng.standard_normal(n), 4000) * env(n, 0, 0.004) * 0.8
    return s / np.max(np.abs(s))

def subdrop(d=1.2):
    n = int(SR * d); t = np.arange(n) / SR
    f = 30 + 90 * np.exp(-t * 5)
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.002, 0.45)
    s += lp(rng.standard_normal(n), 250) * env(n, 0.001, 0.12) * 1.5
    return s / np.max(np.abs(s))

def riser(d=1.0):
    n = int(SR * d); t = np.linspace(0, 1, n); x = rng.standard_normal(n)
    a = lp(x, 500); b = hp(x, 2000)
    s = (a * (1 - t) + b * t) * t ** 2.2
    fo = int(SR * 0.03); s[-fo:] *= np.linspace(1, 0, fo)
    return s / np.max(np.abs(s))

def rattle(d=0.7):
    n = int(SR * d); s = np.zeros(n); tk = tick(); k = 0.0
    while k < d:
        i = int(k * SR)
        if i + len(tk) < n: s[i:i+len(tk)] += tk * (0.6 + 0.4 * rng.random())
        k += 0.028 + 0.06 * (k / d) ** 2
    return s / np.max(np.abs(s))

def key():
    n = int(SR * 0.05)
    s = hp(rng.standard_normal(n), 1500) * env(n, 0, 0.006) + lp(rng.standard_normal(n), 600) * env(n, 0, 0.01) * 0.7
    return s / np.max(np.abs(s))


def heartbeat():
    n = int(SR * 0.5); s = np.zeros(n)
    for off, g in ((0, 1.0), (0.18, 0.7)):
        m = int(SR * 0.16); t = np.arange(m) / SR
        b = np.sin(2 * np.pi * (55 + 25 * np.exp(-t * 30)) * t) * np.exp(-t * 28)
        i = int(off * SR); s[i:i+m] += b * g
    return s / np.max(np.abs(s))

def flip():
    a = paper(0.12); b = tick()
    s = np.zeros(int(SR * 0.15)); s[:len(a)] += a * 0.7; s[int(SR*0.09):int(SR*0.09)+len(b)] += b
    return s / np.max(np.abs(s))

def clank():
    n = int(SR * 1.2); t = np.arange(n) / SR
    s = sum(a * np.sin(2 * np.pi * f * t + rng.random() * 6) * np.exp(-t * d) for f, a, d in
            [(187, 1, 5), (431, .8, 7), (749, .6, 9), (1123, .5, 12), (1611, .35, 15), (2390, .25, 20)])
    s = s * 0.6 + lp(rng.standard_normal(n), 300) * env(n, 0.001, 0.08) * 1.4 + hp(rng.standard_normal(n), 2500) * env(n, 0, 0.01) * 0.5
    return s / np.max(np.abs(s))

def roll(d=1.6):
    n = int(SR * d); t = np.arange(n) / SR
    x = lp(hp(rng.standard_normal(n), 150), 900) * (0.6 + 0.4 * np.abs(np.sin(2 * np.pi * 7 * t)))
    return x * np.sin(np.pi * t / d) / np.max(np.abs(x))

T = json.load(open('times4.json')); S = T['S']
ticks=[t for t in T['ticks']][::2]
# Hook
for i in range(5): add(S['bagIn'][0]+i*0.2, roll(0.3), 0.25, -0.5+i*0.1)
add(S['bar']-0.3, whoosh(0.3, 600, 3000), 0.45)
add(S['bar'], clank(), 1.0); add(S['bar'], subdrop(1.0), 0.75)
add(S['zahl'], stamp(True), 1.0); add(S['zahl'], subdrop(0.6), 0.4)
# Intro
add(S['t1']-0.1, paper(), 0.3); add(S['t1']+0.5, marker(0.35), 0.2); add(S['t1']+0.3, pop(), 0.3)
for i, t in enumerate(T['bags']): add(t, roll(1.6), 0.2, -0.5 + i * 0.18)
add(S['weg']-0.8, riser(0.8), 0.35); add(S['weg'], stamp(True), 0.9); add(S['weg'], subdrop(0.9), 0.6)
# Optionen
for k in ['A','B','C']:
    t=S[k]; add(t-0.1, paper(), 0.3); add(t, whoosh(0.45, 500, 3500), 0.45); add(t+0.5, marker(0.35), 0.2)
    add(t+0.8, pop(), 0.3)
add(S['B']+(S['C']-S['B'])*0.55, pop(), 0.3); add(S['A']+(S['B']-S['A'])*0.55, pop(), 0.3); add(S['C']+(S['v']-S['C'])*0.55, pop(), 0.3)
# Abstimmen
add(S['v']-0.1, paper(), 0.3); add(S['v']+0.5, marker(0.35), 0.2)
for i,t in enumerate(T['chips']): add(t, whoosh(0.25, 800, 3000), 0.18, -0.4 if i<3 else 0.4)
for t in T['hearts']: add(t, heart(), 0.4)
# Cliffhanger
add(S['cl'], subdrop(1.2), 0.7); add(S['cl']+0.5, marker(0.35), 0.2)
for t in T['ticks']: add(t, tick(), 0.32)
for i in range(int((S['end']-S['cl'])/0.85)): add(S['cl']+0.4+i*0.85, heartbeat(), 0.55)
for i,t in enumerate(T['fly']): add(t, whoosh(0.35, 400, 2500), 0.25, -0.6+i*0.15)
add(S['weg2']-0.9, riser(0.9), 0.45); add(S['weg2'], stamp(True), 1.0); add(S['weg2'], subdrop(1.0), 0.7)
# Ende
add(S['end'], whoosh(0.4, 400, 2500), 0.35); add(S['end']+0.5, pop(), 0.45)
add(S['so'], stamp(True), 0.9)


room = lp(rng.standard_normal(len(mix)), 300) * 0.004
mix[:, 0] += room; mix[:, 1] += room
peak = np.max(np.abs(mix)); mix = mix / peak * 0.89
fo = int(SR * 0.4); mix[-fo:] *= np.linspace(1, 0, fo)[:, None]
pcm = (mix * 32767).astype('<i2')
with wave.open('sfx4_w.wav', 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
print('ok')
