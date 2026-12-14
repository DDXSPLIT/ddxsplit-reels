"""Synthetic ECG strips for teaching (drawn, not real patient data). y units: 1.0 ~ a tall R wave."""
import math, random, skia
from render_light import hexc, paint

def g(x, mu, w, a):
    return a * math.exp(-((x - mu) / w) ** 2)

def beat(u, p=True, wide=False):
    """one PQRST complex, u = seconds since the beat started"""
    y = 0.0
    if p: y += g(u, 0.08, 0.025, 0.14)
    if not wide:
        y += g(u, 0.17, 0.008, -0.12) + g(u, 0.19, 0.010, 1.0) + g(u, 0.21, 0.010, -0.28) + g(u, 0.40, 0.050, 0.28)
    else:
        y += g(u, 0.17, 0.040, 0.95) + g(u, 0.26, 0.045, -0.45)
    return y

random.seed(11)
AF_RR = [0.42 + random.random() * 0.55 for _ in range(400)]
AF_T = [0.0]
for r in AF_RR: AF_T.append(AF_T[-1] + r)

def wave(kind, s):
    if kind == 'nsr':
        return beat(s % 0.8)
    if kind == 'afib':
        import bisect
        i = bisect.bisect_right(AF_T, s) - 1
        u = s - AF_T[max(i, 0)]
        fib = 0.05 * math.sin(2 * math.pi * 7.3 * s) + 0.035 * math.sin(2 * math.pi * 11.1 * s + 1.3) + 0.03 * math.sin(2 * math.pi * 5.2 * s + 0.4)
        return beat(u, p=False) + fib
    if kind == 'svt':
        u = s % 0.34
        return g(u, 0.10, 0.009, -0.1) + g(u, 0.12, 0.010, 1.0) + g(u, 0.14, 0.010, -0.25) + g(u, 0.26, 0.045, 0.22)
    if kind == 'flutter':
        f = (s % 0.2) / 0.2
        saw = 0.22 * (0.5 - f) if f > 0.15 else 0.22 * (f / 0.15 - 0.5)   # slow descent, sharp rise
        u = s % 0.8
        return -saw + g(u, 0.12, 0.009, 1.0) + g(u, 0.14, 0.010, -0.25)
    if kind == 'vt':
        u = s % 0.36
        return g(u, 0.10, 0.045, 1.0) + g(u, 0.22, 0.055, -0.55)
    if kind == 'vf':
        return (0.35 + 0.15 * math.sin(2 * math.pi * 0.7 * s)) * (math.sin(2 * math.pi * 5.1 * s) + 0.6 * math.sin(2 * math.pi * 7.7 * s + 1.1) + 0.4 * math.sin(2 * math.pi * 3.3 * s + 2.2)) / 1.6
    if kind == 'torsades':
        env = math.sin(2 * math.pi * s / 2.6)
        return 0.95 * env * math.sin(2 * math.pi * 4.2 * s) + 0.12 * math.sin(2 * math.pi * 4.2 * s)
    return 0.0

def grid(c, l, t, r, b, dark=False):
    if dark:
        c.drawRect(skia.Rect.MakeLTRB(l, t, r, b), paint(hexc('#071410')))
        minor, major = hexc('#12322A', 0.9), hexc('#1D5446', 0.9)
    else:
        c.drawRect(skia.Rect.MakeLTRB(l, t, r, b), paint(hexc('#FFF3F3')))
        minor, major = hexc('#F3B5B5', 0.55), hexc('#E58A8A', 0.85)
    x = l; k = 0
    while x <= r:
        c.drawLine(x, t, x, b, paint(major if k % 5 == 0 else minor, 'stroke', 2 if k % 5 == 0 else 1, cap=False)); x += 12; k += 1
    y = t; k = 0
    while y <= b:
        c.drawLine(l, y, r, y, paint(major if k % 5 == 0 else minor, 'stroke', 2 if k % 5 == 0 else 1, cap=False)); y += 12; k += 1

def strip(c, kind, l, t, r, b, scroll=0.0, secs=3.0, col='#111111', width=5, dark=False, reveal=1.0):
    """draw a strip of `secs` seconds; scroll shifts the window in seconds; reveal draws the left fraction only"""
    grid(c, l, t, r, b, dark)
    mid = (t + b) / 2 + (b - t) * 0.12; amp = (b - t) * 0.40
    p = skia.Path(); n = int((r - l) * reveal)
    for i in range(0, n + 1, 2):
        s = scroll + secs * i / (r - l)
        y = mid - amp * wave(kind, s)
        if i == 0: p.moveTo(l + i, y)
        else: p.lineTo(l + i, y)
    c.save(); c.clipRect(skia.Rect.MakeLTRB(l, t, r, b))
    c.drawPath(p, paint(hexc(col), 'stroke', width)); c.restore()
    return l + n, mid - amp * wave(kind, scroll + secs * n / (r - l))

def qrs_times(kind, t0, t1):
    """approximate QRS (beep) times for a sweep from t0 to t1 seconds"""
    out = []
    if kind == 'torsades':
        k = math.ceil(t0 * 4.2 - 0.25)
        while (k + 0.25) / 4.2 < t1:
            out.append((k + 0.25) / 4.2); k += 1
    return out
