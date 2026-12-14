import numpy as np, json, wave
SR = 44100
ROWS = json.load(open('timing_full.json')); P = {r['id']: r for r in ROWS}
t0 = lambda k: P[k]['t0']; t1 = lambda k: P[k]['t1']
END_Q = t1('q6'); DUR = round(END_Q + 3.6, 2)
T_FREEZE = t0('x1'); T_CHIME = T_FREEZE + 0.80; T_LANES = t0('a1') - 0.05; T_SHUT = t0('d1') + 1.3
N = int(SR * DUR); out = np.zeros(N); rng = np.random.default_rng(7)

def add(sig, t, gain=1.0):
    i = int(t * SR); j = min(N, i + len(sig))
    if 0 <= i < N: out[i:j] += gain * sig[:j - i]
def env(n, att, dec):
    tt = np.arange(n) / SR; return np.minimum(1, tt / max(att, 1e-4)) * np.exp(-tt / dec)
def whoosh(dur, up=True):
    n = int(SR * dur); x = rng.standard_normal(n)
    a = np.linspace(0.02, 0.25, n) if up else np.linspace(0.25, 0.02, n)
    y = np.zeros(n); s = 0.0
    for i in range(n): s += a[i] * (x[i] - s); y[i] = s
    return y * np.sin(np.linspace(0, np.pi, n)) ** 2
def tick(f=1400, dur=0.05):
    n = int(SR * dur); tt = np.arange(n) / SR; return np.sin(2 * np.pi * f * tt) * env(n, 0.001, 0.012)
def pop(f=520, dur=0.12):
    n = int(SR * dur); tt = np.arange(n) / SR; fr = f * (1 + 0.8 * np.exp(-tt / 0.02))
    return np.sin(2 * np.pi * np.cumsum(fr) / SR) * env(n, 0.002, 0.04)
def thud(f=85, dur=0.35):
    n = int(SR * dur); tt = np.arange(n) / SR; fr = f * (1 + 0.6 * np.exp(-tt / 0.03))
    return np.sin(2 * np.pi * np.cumsum(fr) / SR) * env(n, 0.002, 0.09)
def bell(f, dur=2.2):
    n = int(SR * dur); tt = np.arange(n) / SR; y = np.zeros(n)
    for r, g, d in ((1, 1.0, 1.2), (2.0, 0.45, 0.7), (2.76, 0.3, 0.45), (5.4, 0.12, 0.2)):
        y += g * np.sin(2 * np.pi * f * r * tt) * np.exp(-tt / d)
    return y * np.minimum(1, tt / 0.003)
def blip(f, dur=0.07):
    n = int(SR * dur); tt = np.arange(n) / SR; fr = f * (1 + 1.2 * tt / dur)
    return np.sin(2 * np.pi * np.cumsum(fr) / SR) * env(n, 0.003, 0.02)

# pad bed
t = np.arange(N) / SR; bed = np.zeros(N)
for f, g in ((110, 1.0), (164.81, 0.7), (220, 0.35), (329.63, 0.18)):
    bed += g * np.sin(2 * np.pi * f * t + 0.3 * np.sin(2 * np.pi * 0.2 * t))
bed *= 0.75 + 0.25 * np.sin(2 * np.pi * 0.35 * t)
fade = np.clip(t / 0.8, 0, 1) * np.clip((DUR - t) / 1.2, 0, 1)
duck = 1 - 0.5 * np.clip((t - T_FREEZE) / 0.3, 0, 1) * np.clip((t0('m1') - 0.4 - t) / 0.3, 0, 1)
out += 0.03 * bed * fade * duck

add(whoosh(0.6), 0.0, 0.5)
add(tick(1200), t0('h1'), 0.25); add(tick(1500), t0('h2'), 0.25)
add(pop(700), t0('h3'), 0.3)
add(whoosh(0.5), T_LANES - 0.45, 0.45); add(tick(1800), T_LANES, 0.2)
add(pop(520), t0('a1') + 0.1, 0.35); add(whoosh(0.5, False), t0('a1') + 1.4, 0.3)
add(whoosh(0.18, False) * 0.6, t0('a2') - 0.2, 0.5); add(tick(900, 0.03), t0('a2') - 0.05, 0.3)
k = 0; tt_ = t0('a2') + 0.6
while tt_ < T_FREEZE - 0.1:
    add(blip(700 + (k * 53) % 300), tt_, 0.05); tt_ += 0.3; k += 1
add(tick(1600), t0('s1') + 0.2, 0.18)
for pid in ('s3', 's4', 's5', 'd3', 'd4'): add(tick(1100, 0.04), t0(pid), 0.15)
add(thud(), T_SHUT, 0.55); add(tick(600, 0.04), T_SHUT, 0.3)
add(whoosh(0.45), T_FREEZE - 0.45, 0.35); add(thud(60, 0.5), T_FREEZE, 0.45)
add(bell(880), T_CHIME, 0.22); add(bell(1318.5), T_CHIME + 0.11, 0.16)
# scene transitions
for sid in ('m1', 't1', 'p1', 'n1', 'q1'):
    add(whoosh(0.45), t0(sid) - 0.55 + (0.1 if sid == 'm1' else 0.25), 0.35)
for pid in ('m1', 'm2'): add(pop(600), t0(pid) - 0.1, 0.3)
for pid in ('t3', 't4', 't5', 't6', 't8', 't9', 't10'): add(pop(640), t0(pid) - 0.05, 0.25)
add(thud(150, 0.25), t0('p1'), 0.35); add(thud(110, 0.3), t0('p1') + 0.18, 0.35)  # warning two-tone
for pid in ('p3', 'p4', 'p5'): add(pop(560), t0(pid) - 0.05, 0.25)
for pid in ('p4', 'p5'): add(tick(1700), t0(pid) + 0.4, 0.15)
for tt in (t0('n2') + 0.4, t0('n3') + 0.1, t0('n3') + 1.9, t0('n4') + 0.4, t0('n4') + 1.8, t0('n5') + 0.1, t0('n6') + 0.1):
    add(pop(600), tt, 0.25)
for pid in ('q1', 'q2', 'q3', 'q4'): add(tick(1300, 0.04), t0(pid), 0.18)
add(pop(480), t0('q5'), 0.35)
add(bell(880, 2.5), END_Q + 0.6, 0.14); add(bell(1318.5, 2.5), END_Q + 0.71, 0.10)

out = out / max(1e-9, np.max(np.abs(out))) * 0.7
with wave.open('sfx_full.wav', 'wb') as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out * 32767).astype(np.int16).tobytes())
print('sfx ok', DUR)
