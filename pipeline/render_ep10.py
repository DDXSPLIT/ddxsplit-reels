"""DDx Split ep10 - iron deficiency vs anemia of chronic disease: hook on frame one, cause, ferritin side by side, ferritin trick payoff."""
import os, sys, json, math, random, subprocess, skia
import render_ep7 as E7
E6, E5, E3, E2, N, M, R = E7.E6, E7.E5, E7.E3, E7.E2, E7.N, E7.M, E7.R
from render_light import hexc, clamp, prog, ease, eout, back, lerp, paint, text

W, H, FPS = 1080, 1920, 30
D = json.load(open(os.environ.get('EP10_TIMING', 'timing_ep10.json')))
M.WORDS = D['words']; M.SECS = {s['sec']: s for s in D['secs']}; M.CHUNKS = M.make_chunks()
M.KEY.update({'ferritin': R.CAP_YEL, 'tibc': R.CAP_YEL, 'hepcidin': '#FF9B7A', 'deficiency': '#FFB08A', 'chronic': '#9CC3FF'})
cue, S0, S1 = M.cue, M.S0, M.S1
T_END = S1('04') + float(os.environ.get('END_GAP', '0.3')); DUR = round(T_END + float(os.environ.get('END_HOLD', '1.2')), 2)
M.T_END = N.T_END = T_END; M.DUR = N.DUR = DUR
NAVY, RED, INK, YEL = N.NAVY, N.RED, N.INK, N.YEL
IDA, ACD = '#B5542C', '#2E6FB7'
OUT = '#2B2B33'; OL = E2.OL
write, title, icon, chip, rbc, note = N.write, N.title, E2.icon, E3.chip, E5.rbc, E7.note
PAGES = [('p1', 0.0, S0('02') - 0.3), ('p2', S0('02') - 0.3, S0('03') - 0.3), ('p3', S0('03') - 0.3, S0('04') - 0.3), ('p4', S0('04') - 0.3, DUR + 1)]
XF = 0.35

# ------------------------------------------------------------------ icons
def ic_store_empty(c):
    c.drawRoundRect(skia.Rect.MakeLTRB(-90, -60, 90, 60), 22, 22, paint(hexc('#F2E6D4'))); c.drawRoundRect(skia.Rect.MakeLTRB(-90, -60, 90, 60), 22, 22, OL())
    rnd = random.Random(2)
    for i in range(3): c.drawCircle(rnd.uniform(-60, 60), rnd.uniform(-30, 30), 9, paint(hexc('#8A4B2A')))
    text(c, 'iron stores', 0, 92, 26, hexc(OUT, 0.7), 'nb', 'center')
def ic_store_locked(c): E7.ic_store(c, 1.0)
def ic_macrophage(c, k=1.0):
    p = skia.Path(); p.moveTo(-80, 0)
    for i in range(10):
        a0, a1 = i / 10 * 2 * math.pi, (i + 1) / 10 * 2 * math.pi
        r1 = 92 if i % 2 else 78
        p.quadTo(r1 * math.cos((a0 + a1) / 2), r1 * math.sin((a0 + a1) / 2), 80 * math.cos(a1), 80 * math.sin(a1))
    p.close(); c.drawPath(p, paint(hexc('#E9D7EE'))); c.drawPath(p, OL())
    c.drawOval(skia.Rect.MakeLTRB(-30, -26, 22, 20), paint(hexc('#8B5BA8')))
    rnd = random.Random(4)
    for i in range(int(12 * k)): c.drawCircle(rnd.uniform(-60, 60), rnd.uniform(-55, 55) * 0.8, 8, paint(hexc('#8A4B2A')))
    text(c, 'macrophage', 0, 122, 26, hexc(OUT, 0.7), 'nb', 'center')

def vs_head(c, y, t0, t, size=58):
    """two column headers, IDA left and ACD right, with a divider"""
    for x, lab, col in ((280, 'IRON DEFICIENCY', IDA), (800, 'CHRONIC DISEASE', ACD)):
        kk = back(prog(t, t0, t0 + 0.35))
        if kk > 0: c.save(); c.translate(x, y); c.scale(kk, kk); R.pill(c, 0, 0, lab, 40, col, '#FFFFFF', 'anton', h=78); c.restore()

# ------------------------------------------------------------------ pages
def p1(c, t):
    # the whole hook is on screen from frame one
    text(c, 'IRON DEFICIENCY', W / 2 + 4, 405, 116, hexc('#000000', 0.10), 'anton', 'center'); text(c, 'IRON DEFICIENCY', W / 2, 400, 116, hexc(IDA), 'anton', 'center')
    text(c, 'vs', W / 2, 500, 70, hexc(INK), 'nbl', 'center')
    text(c, 'CHRONIC DISEASE', W / 2 + 4, 625, 116, hexc('#000000', 0.10), 'anton', 'center'); text(c, 'CHRONIC DISEASE', W / 2, 620, 116, hexc(ACD), 'anton', 'center')
    for x, col in ((290, IDA), (790, ACD)):
        c.save(); c.translate(x, 790); c.scale(0.7, 0.7); E5.ic_gauge(c, 0.12, col); c.restore()
        text(c, 'iron LOW', x, 890, 40, hexc(INK), 'nbl', 'center')
    text(c, 'both look the same?', W / 2, 990, 46, hexc(INK, 0.75), 'nb', 'center')
    ts = cue('01', 'Stay to the end')
    kk = 1.0 + 0.08 * math.sin(math.pi * clamp(prog(t, ts, ts + 0.5)))
    c.save(); c.translate(W / 2, 1160); c.scale(kk, kk); c.rotate(-3)
    c.drawRoundRect(skia.Rect.MakeLTRB(-380, -58, 380, 58), 20, 20, paint(hexc(YEL)))
    text(c, 'FERRITIN TRICK AT THE END', 0, 22, 58, hexc(NAVY), 'anton', 'center'); c.restore()

def p2(c, t):
    title(c, 'WHY IS THE IRON LOW?', 330, 96, NAVY, S0('02') - 0.1, t)
    vs_head(c, 470, cue('02', 'In iron deficiency'), t)
    k = eout(prog(t, cue('02', 'In iron deficiency'), cue('02', 'In iron deficiency') + 0.4))
    if k > 0: c.drawLine(W / 2, 430, W / 2, 1270, paint(hexc(OUT, 0.18 * k), 'stroke', 4))
    te, tb = cue('02', 'stores are empty'), cue('02', 'blood loss')
    icon(c, ic_store_empty, 280, 640, back(prog(t, te, te + 0.35)), 1.0)
    write(c, [('stores ', INK), ('EMPTY', IDA)], 150, 800, 44, te + 0.1, t, 'nbl')
    icon(c, E6.ic_drop, 280, 960, back(prog(t, tb, tb + 0.35)), 0.8)
    write(c, [('usually ', INK), ('blood loss', RED)], 140, 1090, 40, tb + 0.1, t, 'nbl')
    ti, th, tm = cue('02', 'inflammation raises hepcidin'), cue('02', 'raises hepcidin'), cue('02', 'locks iron inside macrophages')
    icon(c, E6.ic_flame, 680, 620, back(prog(t, ti, ti + 0.35)), 0.75)
    kh = back(prog(t, th + 0.2, th + 0.55))
    if kh > 0:
        c.save(); c.translate(880, 620); c.scale(kh, kh); R.pill(c, 0, 0, 'HEPCIDIN', 38, ACD, '#FFFFFF', 'anton', h=70); c.restore()
        R.arrow_up(c, 990, 620, 40, hexc(ACD, clamp(kh)))
    km = back(prog(t, tm, tm + 0.4))
    icon(c, lambda c: ic_macrophage(c, 1.0), 800, 860, km, 0.95)
    if km > 0:
        c.save(); c.translate(880, 790); c.scale(0.55 * clamp(km), 0.55 * clamp(km)); E7.ic_lock(c); c.restore()
    write(c, [('iron ', INK), ('LOCKED IN', ACD)], 660, 1050, 44, tm + 0.3, t, 'nbl')
    write(c, [('stores are full', INK)], 660, 1100, 34, tm + 0.5, t, 'nb')

ROWS = [('FERRITIN', ('LOW', '< 30 ng/mL', False), ('NORMAL / HIGH', 'often > 100', True), 'check the ferritin'),
        ('TIBC', ('HIGH', '> 400 µg/dL', True), ('LOW', '< 250 µg/dL', False), 'TIBC goes the opposite way'),
        ('RDW', ('HIGH', '> 14.5%', True), ('NORMAL', '', None), 'the RDW is high')]
def cell(c, x, y, val, sub, up, col, k):
    if k <= 0: return
    c.save(); c.translate(x, y); c.scale(k, k)
    f = N.font('anton', 50); w = f.measureText(val) + (64 if up is not None else 0)
    text(c, val, -w / 2, 14, 50, hexc(col), 'anton')
    if up is not None: R.arrow_up(c, w / 2 - 22, -4, 40, hexc(col), not up)
    if sub: text(c, sub, 0, 62, 32, hexc(OUT, 0.8), 'nbl', 'center')
    c.restore()
def p3(c, t):
    title(c, 'CHECK THE FERRITIN', 330, 104, NAVY, S0('03') - 0.1, t)
    vs_head(c, 450, S0('03'), t)
    k0 = eout(prog(t, S0('03'), S0('03') + 0.4))
    if k0 > 0: c.drawLine(W / 2, 410, W / 2, 1250, paint(hexc(OUT, 0.18 * k0), 'stroke', 4))
    y = 580
    for i, (lab, l, r, ph) in enumerate(ROWS):
        tt = cue('03', ph)
        if i == 0: tl, tr = cue('03', 'low in iron deficiency'), cue('03', 'normal or high')
        else: tl, tr = tt, tt + 0.4
        kl = eout(prog(t, tt - 0.1, tt + 0.3))
        if kl > 0:
            text(c, lab, W / 2, y - 24, 34, hexc(OUT, 0.65 * kl), 'anton', 'center')
            c.drawLine(140, y + 100, W - 140, y + 100, paint(hexc(OUT, 0.10 * kl), 'stroke', 3))
        cell(c, 280, y + 30, l[0], l[1], l[2], IDA, back(prog(t, tl, tl + 0.35)))
        cell(c, 800, y + 30, r[0], r[1], r[2], ACD, back(prog(t, tr, tr + 0.35)))
        y += 210
    note(c, [('serum iron is ', INK), ('LOW in both', RED), (', so it can\'t tell them apart', INK)], 1230, cue('03', 'the RDW is high') + 0.6, t, 30)

def p4(c, t):
    title(c, 'THE FERRITIN TRICK', 330, 104, RED, S0('04') - 0.1, t)
    tc = cue('04', 'read the caption')
    kb = back(prog(t, tc, tc + 0.4))
    if kb > 0:
        c.save(); c.translate(W / 2, 1250); c.scale(kb, kb); c.rotate(-2)
        c.drawRoundRect(skia.Rect.MakeLTRB(-360, -54, 360, 54), 20, 20, paint(hexc(YEL)))
        text(c, 'TREATMENT: READ THE CAPTION', 0, 19, 48, hexc(NAVY), 'anton', 'center'); c.restore()
    tr = cue('04', 'ferritin rises with inflammation')
    icon(c, E6.ic_flame, 300, 540, back(prog(t, tr, tr + 0.35)), 0.8)
    kf = back(prog(t, tr + 0.3, tr + 0.65))
    if kf > 0:
        c.save(); c.translate(640, 540); c.scale(kf, kf); R.pill(c, 0, 0, 'FERRITIN', 50, NAVY, '#FFFFFF', 'anton', h=90); c.restore()
        R.arrow_up(c, 800, 540, 50, hexc(RED, clamp(kf)))
    write(c, [('acute-phase reactant: it ', INK), ('rises with inflammation', RED)], 150, 680, 36, tr + 0.5, t, 'nbl')
    ti = cue('04', 'in an inflamed patient')
    kk = back(prog(t, ti, ti + 0.4))
    if kk > 0:
        c.save(); c.translate(W / 2, 880); c.scale(kk, kk)
        c.drawRoundRect(skia.Rect.MakeLTRB(-420, -110, 420, 110), 30, 30, paint(hexc('#FFFFFF'))); c.drawRoundRect(skia.Rect.MakeLTRB(-420, -110, 420, 110), 30, 30, paint(hexc(RED), 'stroke', 6))
        text(c, 'INFLAMED PATIENT +', 0, -30, 52, hexc(OUT), 'anton', 'center')
        text(c, 'FERRITIN < 100', 0, 50, 76, hexc(RED), 'anton', 'center'); c.restore()
    tm = cue('04', 'can still mean iron deficiency')
    R.arrow_up(c, W / 2, 1035, 50, hexc(OUT, eout(prog(t, tm - 0.2, tm + 0.2))), True)
    kd = back(prog(t, tm, tm + 0.4))
    if kd > 0:
        c.save(); c.translate(W / 2, 1120); c.scale(kd, kd); R.pill(c, 0, 0, 'STILL THINK IRON DEFICIENCY', 46, IDA, '#FFFFFF', 'anton', h=88); c.restore()

FN = {'p1': p1, 'p2': p2, 'p3': p3, 'p4': p4}

def frame(t):
    surf = skia.Surface(W, H); c = surf.getCanvas(); N.paper(c)
    for name, a, b in PAGES:
        if t < a - 1e-6 or t >= b + XF: continue
        kin = ease(prog(t, a, a + XF)) if a > 0 else 1.0; kout = ease(prog(t, b, b + XF))
        alpha = kin * (1 - kout)
        if alpha <= 0: continue
        dx = (1 - kin) * 140 - kout * 140
        c.save(); c.translate(dx, 0); c.saveLayerAlpha(None, int(255 * alpha)); FN[name](c, t); c.restore(); c.restore()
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
        for ts in sys.argv[2:]: skia.Image.fromarray(frame(float(ts)), colorType=skia.kRGBA_8888_ColorType).save(f'e10_{ts}.png')
    elif sys.argv[1] == 'part':
        k, n = int(sys.argv[2]), int(sys.argv[3]); NF = int(DUR * FPS)
        render_range(NF * k // n, NF * (k + 1) // n, f'e10_part{k}.mp4')
    else: print('DUR', DUR)
