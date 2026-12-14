"""Shared building blocks for DDx Split 'map' reels (root question -> branches, minimap, summary, render loop).
Usage in render_epN.py:
    import mapkit as K
    K.setup(N)                       # loads timing_epN_voice.json (or EPN_TIMING), sets captions/timing
    K.BR = [(name, sub, colour), ...]; K.ROOT = 'QUESTION'
    def p1(c, t): ...                # page functions
    K.PAGES = [('p1', a, b, p1), ...]
    K.main()
"""
import os, sys, json, math, subprocess, skia
import render_ep6 as E6x
N, M, R = E6x.N, E6x.M, E6x.R
from render_light import hexc, clamp, prog, ease, eout, back, lerp, paint, text

W, H, FPS = 1080, 1920, 30
NAVY, RED, INK, YEL = N.NAVY, N.RED, N.INK, N.YEL
OUT, WHITE = '#2B2B33', '#FFFFFF'
GREEN, BLUE, ORANGE, PURPLE, CRIM = '#3E9B5C', '#2E6FB7', '#D9822B', '#6A4FB3', '#C8322B'
write, title, stamp = N.write, N.title, N.stamp
EP = None; D = None; CL = {}; PAGES = []; XF = 0.4; BR = []; ROOT = ''; ROOT_W = 280; KEYS = {}
cue = S0 = S1 = None; T_END = DUR = 0

def setup(ep, tail=0.8):
    global EP, D, CL, cue, S0, S1, T_END, DUR
    EP = ep
    D = json.load(open(os.environ.get(f'EP{ep}_TIMING', f'timing_ep{ep}_voice.json')))
    M.WORDS = D['words']; M.SECS = {s['sec']: s for s in D['secs']}; M.CHUNKS = M.make_chunks()
    CL = {c['k']: c for c in D.get('clips', [])}
    cue, S0, S1 = M.cue, M.S0, M.S1
    last = D['secs'][-1]['sec']
    T_END = S1(last) + 0.3; DUR = round(T_END + tail, 2)
    M.T_END = N.T_END = T_END; M.DUR = N.DUR = DUR

def keys(d): M.KEY.update(d)

def rrect(c, l, t_, r, b, rad, fill, stroke=None, sw=5):
    rc = skia.Rect.MakeLTRB(l, t_, r, b)
    if fill: c.drawRoundRect(rc, rad, rad, paint(hexc(fill) if isinstance(fill, str) else fill))
    if stroke: c.drawRoundRect(rc, rad, rad, paint(hexc(stroke), 'stroke', sw))

def bx(i):
    n = len(BR); gap = 18; w = (1000 - gap * (n - 1)) / n
    return 40 + w / 2 + i * (w + gap), w

def root(c, y=285):
    f = R.font('anton', 46); w = max(ROOT_W, f.measureText(ROOT) + 60)
    rrect(c, 540 - w / 2, y, 540 + w / 2, y + 70, 18, NAVY); text(c, ROOT, 540, y + 51, 46, hexc(WHITE), 'anton', 'center')

def branches(c, active=None, y=405, name_size=None):
    n = len(BR)
    for i, b in enumerate(BR):
        nm, sub, col = b[0], b[1], b[2]
        x, w = bx(i); on = active is None or i == active; a = 1.0 if on else 0.28
        c.drawLine(540, y - 50, x, y, paint(hexc(OUT, 0.5 * a + 0.1), 'stroke', 5))
        rr = skia.Rect.MakeLTRB(x - w / 2, y, x + w / 2, y + 100)
        c.drawRoundRect(rr, 20, 20, paint(hexc(col if on else WHITE, 1.0 if on else 0.6))); c.drawRoundRect(rr, 20, 20, paint(hexc(col, a), 'stroke', 5))
        ns = name_size or (44 if n <= 3 else 34 if n == 4 else 30)
        fit = R.font('anton', ns)
        while fit.measureText(nm) > w - 16: ns -= 2; fit = R.font('anton', ns)
        text(c, nm, x, y + 47, ns, hexc(WHITE if on else col, 1 if on else 0.5), 'anton', 'center')
        ss = 28 if n <= 3 else 24; fs = R.font('nbl', ss)
        while fs.measureText(sub) > w - 14: ss -= 1; fs = R.font('nbl', ss)
        text(c, sub, x, y + 85, ss, hexc(WHITE if on else col, 0.9 if on else 0.45), 'nbl', 'center')

def minimap(c, active, t, t0):
    k = eout(prog(t, t0, t0 + 0.4))
    if k <= 0: return
    c.saveLayerAlpha(None, int(255 * k)); root(c); branches(c, active); c.restore()

def slide_in(c, t, t0, dx=70):
    """returns k; caller must call c.restore() twice if k > 0"""
    k = eout(prog(t, t0, t0 + 0.35))
    if k <= 0: return 0
    c.save(); c.translate((1 - k) * dx, 0); c.saveLayerAlpha(None, int(255 * k)); return k

def card(c, t, t0, y, h, col, name, clue=None, name_size=48):
    k = slide_in(c, t, t0)
    if not k: return False
    rrect(c, 80, y, 1000, y + h, 26, WHITE, col, 5)
    text(c, name, 115, y + 62, name_size, hexc(col), 'anton')
    if clue: text(c, clue, 115, y + 106, 32, hexc(INK), 'nbl')
    return True

def chip(c, t, t0, x, y, label, col, size=40, fg=WHITE):
    k = back(prog(t, t0, t0 + 0.4))
    if t < t0 or k <= 1e-3: return
    c.save(); c.translate(x, y); c.scale(k, k); R.pill(c, 0, 0, label, size, col, fg, 'anton', h=int(size * 1.7)); c.restore()

def big_stamp(c, t, t0, label, y=1000, col=None, size=84, rot=-4, w=None):
    if t < t0: return
    kk = back(prog(t, t0, t0 + 0.4))
    if kk <= 1e-3: return
    f = R.font('anton', size); w = w or f.measureText(label) / 2 + 50
    c.save(); c.translate(W / 2, y); c.scale(kk, kk); c.rotate(rot)
    rrect(c, -w, -size * 0.83, w, size * 0.83, 22, col or YEL)
    text(c, label, 0, size * 0.36, size, hexc(NAVY), 'anton', 'center', spacing=2); c.restore()

def summary(c, t, t0, lists, y0=570, size=30, gap=44):
    k0 = eout(prog(t, t0, t0 + 0.5))
    if k0 <= 0: return
    c.saveLayerAlpha(None, int(255 * k0)); root(c); branches(c)
    for i, b in enumerate(BR):
        x, w = bx(i)
        for j, s_ in enumerate(lists[i]):
            ss = size; f = R.font('nbl', ss)
            while f.measureText(s_) > w + 10: ss -= 1; f = R.font('nbl', ss)
            text(c, s_, x, y0 + j * gap, ss, hexc(INK), 'nbl', 'center')
    c.restore()

def maptag(c, t, last, follow_text=('Follow for ', 'more')):
    tm = cue(last, 'Thats the map')
    big_stamp(c, t, tm, "THAT'S THE MAP", y=1060)
    write(c, [(follow_text[0], INK), (follow_text[1], RED)], 300, 1260, 50, cue(last, 'Follow'), t, 'nbl')

def frame(t):
    surf = skia.Surface(W, H); c = surf.getCanvas(); N.paper(c)
    for name, a, b, fn in PAGES:
        if t < a - 1e-6 or t >= b + XF: continue
        kin = ease(prog(t, a, a + XF)) if a > 0 else 1.0; kout = ease(prog(t, b, b + XF))
        alpha = kin * (1 - kout)
        if alpha <= 0: continue
        dx = (1 - kin) * 140 - kout * 140
        c.save(); c.translate(dx, 0); c.saveLayerAlpha(None, int(255 * alpha)); fn(c, t); c.restore(); c.restore()
    N.chrome(c, t)
    M.captions(c, t)
    return surf.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType)

def render_range(i0, i1, path):
    tmp = path + '.part.mp4'
    ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', f'{W}x{H}', '-r', str(FPS),
                           '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', tmp], stdin=subprocess.PIPE)
    for i in range(i0, i1): ff.stdin.write(frame(i / FPS).tobytes())
    ff.stdin.close()
    if ff.wait() == 0: os.replace(tmp, path)

def main():
    if sys.argv[1] == 'stills':
        for ts in sys.argv[2:]: skia.Image.fromarray(frame(float(ts)), colorType=skia.kRGBA_8888_ColorType).save(f'e{EP}_{ts}.png')
    elif sys.argv[1] == 'part':
        k, n = int(sys.argv[2]), int(sys.argv[3]); NF = int(DUR * FPS)
        render_range(NF * k // n, NF * (k + 1) // n, f'e{EP}_part{k}.mp4')
    else: print('DUR', DUR)
