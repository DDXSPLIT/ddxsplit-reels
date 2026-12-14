import numpy as np, json, wave
SR = 44100
DUR = 10.5
N = int(SR * DUR)
out = np.zeros(N)
rng = np.random.default_rng(7)
T = {d['k']: d for d in json.load(open('timing.json'))}
T_SIADH, T_DI, T_SPLIT = T['siadh']['t0'], T['di']['t0'], T['split']['t0']
T_CHIME = T_SPLIT + 0.91

def add(sig, t0, gain=1.0):
    i = int(t0 * SR); j = min(N, i + len(sig))
    if i < N: out[i:j] += gain * sig[:j - i]

def lp(x, a):  # one-pole low-pass, a in (0,1)
    y = np.zeros_like(x); s = 0.0
    for i, v in enumerate(x):
        s += a * (v - s); y[i] = s
    return y

def env(n, att, dec):
    t = np.arange(n) / SR
    return np.minimum(1, t / max(att, 1e-4)) * np.exp(-t / dec)

# ambient pad bed (A2 + E3), gently breathing
t = np.arange(N) / SR
bed = np.zeros(N)
for f, g in ((110, 1.0), (164.81, 0.7), (220, 0.35), (329.63, 0.18)):
    bed += g * np.sin(2 * np.pi * f * t + 0.3 * np.sin(2 * np.pi * 0.2 * t))
bed *= 0.75 + 0.25 * np.sin(2 * np.pi * 0.35 * t)
fade = np.clip(t / 0.8, 0, 1) * np.clip((DUR - t) / 0.7, 0, 1)
duck = 1 - 0.55 * np.clip((t - T_SPLIT) / 0.3, 0, 1)
out += 0.035 * bed * fade * duck

def whoosh(dur, up=True):
    n = int(SR * dur); x = rng.standard_normal(n)
    a = np.linspace(0.02, 0.25, n) if up else np.linspace(0.25, 0.02, n)
    y = np.zeros(n); s = 0.0
    for i in range(n):
        s += a[i] * (x[i] - s); y[i] = s
    e = np.sin(np.linspace(0, np.pi, n)) ** 2
    return y * e

def tick(f=1400, dur=0.05):
    n = int(SR * dur); tt = np.arange(n) / SR
    return np.sin(2 * np.pi * f * tt) * env(n, 0.001, 0.012)

def thud(f=85, dur=0.35):
    n = int(SR * dur); tt = np.arange(n) / SR
    fr = f * (1 + 0.6 * np.exp(-tt / 0.03))
    ph = 2 * np.pi * np.cumsum(fr) / SR
    return np.sin(ph) * env(n, 0.002, 0.09)

def bell(f, dur=2.2):
    n = int(SR * dur); tt = np.arange(n) / SR
    y = np.zeros(n)
    for r, g, d in ((1, 1.0, 1.2), (2.0, 0.45, 0.7), (2.76, 0.3, 0.45), (5.4, 0.12, 0.2)):
        y += g * np.sin(2 * np.pi * f * r * tt) * np.exp(-tt / d)
    return y * np.minimum(1, tt / 0.003)

def blip(f, dur=0.07):
    n = int(SR * dur); tt = np.arange(n) / SR
    fr = f * (1 + 1.2 * tt / dur)
    return np.sin(2 * np.pi * np.cumsum(fr) / SR) * env(n, 0.003, 0.02)

add(whoosh(0.6), 0.0, 0.5)
hk = T['hook']['t0']
add(tick(1200), hk, 0.25); add(tick(1500), hk + 1.0, 0.25)
add(whoosh(0.5), 2.0, 0.45)
add(tick(1800), 2.6, 0.2)
add(whoosh(0.18, False) * 0.6 + np.concatenate([np.zeros(int(0.15 * SR)), tick(900, 0.03)]), T_SIADH + 0.45, 0.5)  # gate slides open
add(thud(), T_DI + 0.45, 0.55); add(tick(600, 0.04), T_DI + 0.45, 0.3)  # gate slams shut
# soft water blips while drops pass through the open gate (SIADH) and later while DI drops flow
for k in range(40):
    tt = T_SIADH + 1.05 + k * 0.3
    if tt < T_SPLIT - 0.1: add(blip(700 + (k * 53) % 300), tt, 0.06)
add(whoosh(0.45), T_SPLIT - 0.45, 0.35)       # riser into freeze
add(thud(60, 0.5), T_SPLIT, 0.45)              # freeze impact
add(bell(880), T_CHIME, 0.22); add(bell(1318.5), T_CHIME + 0.11, 0.16)  # signature fork chime

out = out / max(1e-9, np.max(np.abs(out))) * 0.7
with wave.open('sfx.wav', 'wb') as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((out * 32767).astype(np.int16).tobytes())
print('sfx ok')
