"""DDx Split ep4 - how the exam asks PSGN vs IgA nephropathy, notebook layout."""
import os, sys, json, math, random, subprocess, skia
import render_ep3 as E3
E2, N, M, R = E3.E2, E3.N, E3.M, E3.R
from render_light import hexc, clamp, prog, ease, eout, back, lerp, paint, text

W, H, FPS = 1080, 1920, 30
D = json.load(open(os.environ.get('EP4_TIMING', 'timing_ep4.json')))
M.WORDS = D['words']; M.SECS = {s['sec']: s for s in D['secs']}; M.CHUNKS = M.make_chunks()
M.KEY.update({'hsp': '#D7A6FF', 'vasculitis': '#D7A6FF'})
cue, S0, S1 = M.cue, M.S0, M.S1
T_END = S1('06') + 1.0; DUR = round(T_END + 2.6, 2)
M.T_END = N.T_END = T_END; M.DUR = N.DUR = DUR
NAVY, RED, INK, YEL = N.NAVY, N.RED, N.INK, N.YEL
PS, IG, HSP = E3.PS, E3.IG, '#8E44AD'
OUT = '#2B2B33'; OL = E2.OL
write, title, heading, hand_arrow, beaker, icon, clue, verdict, chip = N.write, N.title, N.heading, N.hand_arrow, N.beaker, E2.icon, E2.clue, E2.verdict, E3.chip
face, ic_throat, ic_virus, ic_bp = E3.face, E3.ic_throat, E3.ic_virus, E3.ic_bp
PAGES = [('p1', 0.0, S0('02') - 0.3), ('p2', S0('02') - 0.3, S0('03') - 0.3), ('p3', S0('03') - 0.3, S0('04') - 0.3),
         ('p4', S0('04') - 0.3, S0('06') - 0.3), ('p6', S0('06') - 0.3, T_END), ('end', T_END, DUR + 1)]
XF = 0.4

# ------------------------------------------------------------------ new icons
def ic_skin(c):
    c.drawRoundRect(skia.Rect.MakeLTRB(-60, -46, 60, 46), 20, 20, paint(hexc(N.SKIN))); c.drawRoundRect(skia.Rect.MakeLTRB(-60, -46, 60, 46), 20, 20, OL())
    rnd = random.Random(4)
    for i in range(6):
        x, y = rnd.uniform(-38, 38), rnd.uniform(-26, 26)
        c.drawCircle(x, y, rnd.uniform(9, 14), paint(hexc('#E8A23A'))); c.drawCircle(x, y, rnd.uniform(4, 7), paint(hexc('#F6D06B')))   # honey crusts
def ic_legs(c):
    for sx in (-1, 1):
        p = skia.Path(); x = sx * 26
        p.moveTo(x - 22, -70); p.lineTo(x + 22, -70); p.lineTo(x + 18, 50); p.lineTo(x + 30, 66); p.lineTo(x - 18, 66); p.lineTo(x - 18, 50); p.close()
        c.drawPath(p, paint(hexc(N.SKIN))); c.drawPath(p, OL(4))
    rnd = random.Random(9)
    for i in range(26):
        sx = rnd.choice((-1, 1)); c.drawCircle(sx * 26 + rnd.uniform(-14, 14), rnd.uniform(-20, 48), rnd.uniform(3, 6), paint(hexc('#8E2C6A', 0.85)))
def ic_belly(c):
    c.drawRoundRect(skia.Rect.MakeLTRB(-50, -60, 50, 60), 40, 40, paint(hexc(N.SKIN))); c.drawRoundRect(skia.Rect.MakeLTRB(-50, -60, 50, 60), 40, 40, OL())
    c.drawCircle(0, 10, 5, paint(hexc(OUT)))
    bolt = skia.Path(); bolt.moveTo(-8, -40); bolt.lineTo(14, -12); bolt.lineTo(0, -10); bolt.lineTo(16, 24); bolt.lineTo(-12, -6); bolt.lineTo(2, -8); bolt.close()
    c.save(); c.translate(26, 0); c.drawPath(bolt, paint(hexc(YEL))); c.drawPath(bolt, OL(3)); c.restore()
def ic_knee(c):
    p = skia.Path(); p.moveTo(-26, -70); p.lineTo(4, -70); p.lineTo(8, -6); p.quadTo(14, 20, 30, 70); p.lineTo(0, 70); p.quadTo(-14, 24, -30, 0); p.close()
    c.drawPath(p, paint(hexc(N.SKIN))); c.drawPath(p, OL(4))
    c.drawCircle(-4, -4, 22, paint(hexc('#F28C8C', 0.55)))
    for a in (-0.6, 0, 0.6):
        c.drawLine(38 * math.cos(a) + 10, -4 + 38 * math.sin(a), 58 * math.cos(a) + 10, -4 + 58 * math.sin(a), paint(hexc(RED), 'stroke', 5))
def throat_skin(c):
    c.save(); c.translate(-40, 0); c.scale(0.75, 0.75); ic_throat(c); c.restore()
    c.save(); c.translate(52, 6); c.scale(0.6, 0.6); ic_skin(c); c.restore()

# ------------------------------------------------------------------ pages
def p1(c, t):
    kp = back(prog(t, 0.1, 0.5))
    if kp > 0: c.save(); c.translate(W / 2, 300); c.scale(kp, kp); R.pill(c, 0, 0, 'EPISODE 4', 34, RED, '#FFFFFF', 'anton', h=64); c.restore()
    title(c, 'HOW THE EXAM', 470, 140, NAVY, 0.3, t)
    title(c, 'ASKS IT', 620, 150, NAVY, 0.6, t)
    for w, col, x, sz, lab in (('PSGN', PS, 330, 50, 'PSGN'), ('IgA nephropathy', IG, 700, 40, 'IgA NEPHROPATHY')):
        k = back(prog(t, cue('01', w), cue('01', w) + 0.4))
        if k > 0: c.save(); c.translate(x, 750); c.scale(k, k); R.pill(c, 0, 0, lab, sz, col, '#FFFFFF', 'anton', h=84); c.restore()
    icon(c, E2.ic_sheet, W / 2 - 40, 1070, back(prog(t, 1.0, 1.5)), 0.82)

def p2(c, t):
    heading(c, '1', 'PSGN', PS, S0('02') - 0.1, t, 330)
    write(c, [('In the stem:', INK)], 110, 440, 44, S0('02'), t, 'nb')
    clue(c, lambda c: face(c, kid=True), [('A ', INK), ('child', PS)], 570, cue('02', 'child'), t, PS, 0.9)
    clue(c, throat_skin, [('Sore throat ', INK), ('or ', INK), ('skin', PS)], 730, cue('02', 'sore throat'), t, PS, 0.95)
    write(c, [('a few ', INK), ('WEEKS', PS), (' ago', INK)], 300, 800, 44, cue('02', 'a few weeks ago'), t, 'nbl')
    tn = cue('02', 'now with')
    for i, (fn, lab, cc, s) in enumerate(((E3.ic_cola, 'cola urine', 'cola-colored urine', 0.8), (lambda c: face(c, puffy=True), 'puffy eyes', 'puffy eyes', 0.8),
                                         (ic_bp, 'high BP', 'high blood pressure', 0.8))):
        x = 220 + i * 320; tt = cue('02', cc)
        icon(c, fn, x, 950, back(prog(t, tt, tt + 0.4)), s)
        k = eout(prog(t, tt + 0.1, tt + 0.4))
        if k > 0: text(c, lab, x, 1050, 36, hexc(INK, k), 'nbl', 'center')
    verdict(c, W / 2, 1210, "THAT'S", 'PSGN', PS, cue('02', 'thats PSGN'), t)

def p3(c, t):
    heading(c, '2', 'IgA NEPHROPATHY', IG, S0('03') - 0.1, t, 330, 104)
    write(c, [('In the stem:', INK)], 110, 440, 44, S0('03'), t, 'nb')
    clue(c, lambda c: face(c), [('Young ', INK), ('man', IG)], 570, cue('03', 'young man'), t, IG, 0.9)
    clue(c, ic_virus, [('Red urine', INK)], 730, cue('03', 'red urine'), t, IG, 0.8)
    write(c, [('1-2 DAYS', IG), (' after a cold', INK)], 300, 800, 44, cue('03', 'a day or two'), t, 'nbl')
    th = cue('03', 'its happened before')
    write(c, [("It's happened ", INK), ('before', IG)], 300, 920, 54, th, t)
    for i in range(3):
        beaker(c, 330 + i * 160, 1020, E3.BLOODY, 1.0, back(prog(t, th + 0.2 * i, th + 0.5 + 0.2 * i)))
    verdict(c, W / 2 + 120, 1210, "THAT'S", 'IgA NEPHROPATHY', IG, cue('03', 'thats IgA nephropathy'), t, size=70)

def p4(c, t):
    title(c, 'THE LABS DECIDE', 350, 120, NAVY, S0('04') - 0.1, t)
    k = eout(prog(t, S0('04'), S0('04') + 0.4))
    if k > 0:
        c.drawLine(W / 2, 470, W / 2, 1080, paint(hexc(OUT, 0.25 * k), 'stroke', 4))
        R.pill(c, 280, 520, 'PSGN', 56, PS, '#FFFFFF', 'anton', h=96) if k > 0.5 else None
        R.pill(c, 800, 520, 'IgA', 56, IG, '#FFFFFF', 'anton', h=96) if k > 0.5 else None
    chip(c, 280, 690, 'C3', 'LOW', PS, cue('04', 'Low C3'), t, up=False)
    chip(c, 280, 830, 'ASO', 'HIGH', PS, cue('04', 'high ASO'), t, up=True)
    chip(c, 800, 690, 'C3', 'NORMAL', IG, cue('04', 'Normal C3'), t)
    tp = cue('04', 'point to PSGN')
    write(c, [('strep was ', INK), ('weeks', PS), (' ago', INK)], 110, 990, 38, tp, t, 'nb')
    write(c, [('serum C3 stays normal', INK)], 600, 830, 34, cue('04', 'points to IgA'), t, 'nb')

def p5(c, t):
    title(c, 'ONE TWIST', 340, 130, NAVY, S0('05') - 0.1, t)
    tv = cue('05', 'IgA vasculitis')
    kp = back(prog(t, tv, tv + 0.4))
    if kp > 0: c.save(); c.translate(W / 2, 480); c.scale(kp, kp); R.pill(c, 0, 0, 'IgA VASCULITIS (HSP)', 50, HSP, '#FFFFFF', 'anton', h=96); c.restore()
    write(c, [('same ', INK), ('IgA', IG), (' problem in the kidney, ', INK), ('PLUS:', HSP)], 110, 620, 42, cue('05', 'same IgA problem'), t, 'nbl')
    for i, (fn, lab, cc) in enumerate(((ic_legs, 'purpura on legs', 'purpura'), (ic_belly, 'belly pain', 'belly pain'), (ic_knee, 'joint pain', 'joint pain'))):
        x = 200 + i * 340; tt = cue('05', cc)
        icon(c, fn, x, 830, back(prog(t, tt, tt + 0.4)), 1.25)
        k = eout(prog(t, tt + 0.1, tt + 0.4))
        if k > 0: text(c, lab, x, 980, 36, hexc(INK, k), 'nbl', 'center')
    k = eout(prog(t, cue('05', 'joint pain') + 0.4, cue('05', 'joint pain') + 0.8))
    if k > 0: text(c, 'usually a child', W / 2, 1090, 40, hexc(HSP, k), 'nbl', 'center')

def p6(c, t):
    kp = back(prog(t, S0('06') - 0.1, S0('06') + 0.3))
    if kp > 0: c.save(); c.translate(W / 2, 300); c.scale(kp, kp); R.pill(c, 0, 0, 'YOUR TURN', 52, YEL, NAVY, 'anton', h=96); c.restore()
    k = eout(prog(t, S0('06'), S0('06') + 0.4))
    if k > 0:
        c.saveLayerAlpha(None, int(255 * k))
        r = skia.Rect.MakeLTRB(90, 390, 990, 860)
        c.drawRoundRect(r, 24, 24, paint(hexc('#000000', 0.08), blur=12)); c.drawRoundRect(r, 24, 24, paint(hexc('#FFFFFF'))); c.drawRoundRect(r, 24, 24, OL(4))
        text(c, 'CASE', 140, 450, 30, hexc(RED), 'anton', spacing=5); c.restore()
    rows = [(cue('06', '20-year-old'), 'Age', '20', NAVY), (cue('06', 'one day after'), 'Red urine', '1 day after sore throat', E3.BLOODY),
            (cue('06', 'blood pressure is normal'), 'Blood pressure', 'normal', IG), (cue('06', 'so is his C3'), 'C3', 'normal', IG)]
    y = 530
    for tt, a, b, col in rows:
        rk = eout(prog(t, tt - 0.05, tt + 0.3))
        if rk > 0:
            c.saveLayerAlpha(None, int(255 * rk))
            text(c, a, 140 + (1 - rk) * 20, y, 40, hexc(INK), 'nb'); text(c, b, 940, y, 40, hexc(col), 'nbl', 'right')
            c.drawLine(140, y + 30, 940, y + 30, paint(hexc(INK, 0.1), 'stroke', 2, cap=False)); c.restore()
        y += 84
    tq = cue('06', 'Which one')
    opts = [('PSGN', PS), ('IgA NEPHROPATHY', IG), ('ALPORT', HSP), ('THIN BM DISEASE', NAVY)]
    for i, (s_, col) in enumerate(opts):
        k = back(prog(t, tq + i * 0.1, tq + 0.35 + i * 0.1))
        if k <= 0: continue
        x = 300 + (i % 2) * 480; yy = 960 + (i // 2) * 120
        c.save(); c.translate(x, yy); c.scale(k, k)
        r = skia.Rect.MakeLTRB(-220, -48, 220, 48)
        c.drawRoundRect(r, 48, 48, paint(hexc('#FFFFFF'))); c.drawRoundRect(r, 48, 48, paint(hexc(col), 'stroke', 5))
        text(c, 'ABCD'[i], -180, 14, 38, hexc(col), 'anton')
        text(c, s_, 20, 14, 36 if len(s_) < 14 else 30, hexc(INK), 'anton', 'center'); c.restore()
    ta = cue('06', 'Comment your answer')
    ak = eout(prog(t, ta, ta + 0.35))
    if ak > 0:
        text(c, 'Comment your answer', W / 2, 1250, 52, hexc(RED, ak), 'nbl', 'center')
        R.arrow_up(c, W / 2, 1320, 46, hexc(RED, ak), True)

end = E2.end
FN = {'p1': p1, 'p2': p2, 'p3': p3, 'p4': p4, 'p6': p6}

def frame(t):
    surf = skia.Surface(W, H); c = surf.getCanvas(); N.paper(c)
    for name, a, b in PAGES:
        if t < a - 1e-6 or t >= b + XF: continue
        kin = ease(prog(t, a, a + XF)) if a > 0 else 1.0; kout = ease(prog(t, b, b + XF))
        alpha = kin * (1 - kout)
        if alpha <= 0: continue
        dx = (1 - kin) * 140 - kout * 140
        c.save(); c.translate(dx, 0); c.saveLayerAlpha(None, int(255 * alpha))
        if name == 'end':
            E2.T_END = T_END; E2.end(c, t)
        else: FN[name](c, t)
        c.restore(); c.restore()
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

if __name__ == '__main__':
    if sys.argv[1] == 'stills':
        for ts in sys.argv[2:]: skia.Image.fromarray(frame(float(ts)), colorType=skia.kRGBA_8888_ColorType).save(f'e4_{ts}.png')
    elif sys.argv[1] == 'part':
        k, n = int(sys.argv[2]), int(sys.argv[3]); NF = int(DUR * FPS)
        render_range(NF * k // n, NF * (k + 1) // n, f'e4_part{k}.mp4')
    else: print('DUR', DUR)
