"""DDx Split ep7 - microcytic anemias (TAILS) split by iron studies, notebook layout."""
import os, sys, json, math, random, subprocess, skia
import render_ep6 as E6
E5, E3, E2, N, M, R = E6.E5, E6.E3, E6.E2, E6.N, E6.M, E6.R
from render_light import hexc, clamp, prog, ease, eout, back, lerp, paint, text

W, H, FPS = 1080, 1920, 30
D = json.load(open(os.environ.get('EP7_TIMING', 'timing_ep7.json')))
M.WORDS = D['words']; M.SECS = {s['sec']: s for s in D['secs']}; M.CHUNKS = M.make_chunks()
M.KEY.update({'tails': '#FFB08A', 'ferritin': R.CAP_YEL, 'tibc': R.CAP_YEL, 'hepcidin': '#FF9B7A'})
cue, S0, S1 = M.cue, M.S0, M.S1
T_END = S1('07') + float(os.environ.get('END_GAP', '0.3')); DUR = round(T_END + float(os.environ.get('END_HOLD', '1.6')), 2)
M.T_END = N.T_END = T_END; M.DUR = N.DUR = DUR
NAVY, RED, INK, YEL = N.NAVY, N.RED, N.INK, N.YEL
MI = E6.MI
COLS = {'T': '#2E6FB7', 'A': '#D9772E', 'I': '#B5542C', 'L': '#5A6170', 'S': '#7B4BC4'}
OUT = '#2B2B33'; OL = E2.OL
write, title, heading, icon, chip, rbc = N.write, N.title, N.heading, E2.icon, E3.chip, E5.rbc
PAGES = [('p1', 0.0, S0('02') - 0.3), ('p2', S0('02') - 0.3, S0('03') - 0.3), ('p3', S0('03') - 0.3, S0('04') - 0.3),
         ('p4', S0('04') - 0.3, S0('05') - 0.3), ('p5', S0('05') - 0.3, S0('06') - 0.3), ('p6', S0('06') - 0.3, S0('07') - 0.3), ('p7', S0('07') - 0.3, DUR + 1)]
XF = 0.4

# ------------------------------------------------------------------ icons
def ic_lock(c):
    c.drawRoundRect(skia.Rect.MakeLTRB(-46, -6, 46, 64), 12, 12, paint(hexc('#E3B23C'))); c.drawRoundRect(skia.Rect.MakeLTRB(-46, -6, 46, 64), 12, 12, OL())
    arc = skia.Path(); arc.addArc(skia.Rect.MakeLTRB(-30, -54, 30, 6), 180, 180); c.drawPath(arc, paint(hexc(OUT), 'stroke', 10))
    c.drawCircle(0, 24, 8, paint(hexc(OUT))); c.drawRect(skia.Rect.MakeLTRB(-3, 24, 3, 44), paint(hexc(OUT)))
def ic_store(c, locked_k=0.0):
    c.drawRoundRect(skia.Rect.MakeLTRB(-90, -60, 90, 60), 22, 22, paint(hexc('#F2E6D4'))); c.drawRoundRect(skia.Rect.MakeLTRB(-90, -60, 90, 60), 22, 22, OL())
    rnd = random.Random(2)
    for i in range(16): c.drawCircle(rnd.uniform(-70, 70), rnd.uniform(-40, 40), rnd.uniform(7, 11), paint(hexc('#8A4B2A')))
    text(c, 'iron stores', 0, 92, 26, hexc(OUT, 0.7), 'nb', 'center')
    if locked_k > 0:
        c.save(); c.translate(70, -46); c.scale(0.7 * locked_k, 0.7 * locked_k); ic_lock(c); c.restore()
def ic_globin(c, broken=0.0):
    for (x, y, lab, col) in ((-34, -34, 'a', '#E8828A'), (34, -34, 'a', '#E8828A'), (-34, 34, 'b', '#7FA8E0'), (34, 34, 'b', '#7FA8E0')):
        a = 1.0 if not (lab == 'b' and x > 0) else 1 - 0.75 * broken
        c.drawCircle(x, y, 34, paint(hexc(col, a))); c.drawCircle(x, y, 34, paint(hexc(OUT, a), 'stroke', 4))
        text(c, 'alpha' if lab == 'a' else 'beta', x, y + 7, 17, hexc(OUT, a), 'nbl', 'center')
    if broken > 0:
        c.drawLine(10, 10, 58, 58, paint(hexc(RED, broken), 'stroke', 7)); c.drawLine(58, 10, 10, 58, paint(hexc(RED, broken), 'stroke', 7))
def ic_mito(c, k):
    p = skia.Path(); p.addOval(skia.Rect.MakeLTRB(-120, -60, 120, 60))
    c.drawPath(p, paint(hexc('#F4C8A6'))); c.drawPath(p, OL())
    cr = skia.Path(); cr.moveTo(-95, 0)
    for i in range(9): cr.quadTo(-85 + i * 22, -40 if i % 2 == 0 else 40, -74 + i * 22, 0)
    c.drawPath(cr, paint(hexc('#C9875E'), 'stroke', 5))
    rnd = random.Random(6)
    for i in range(int(18 * k)): c.drawCircle(rnd.uniform(-90, 90), rnd.uniform(-34, 34), 9, paint(hexc('#1F4E9C')))
    text(c, 'mitochondrion', 0, 92, 26, hexc(OUT, 0.7), 'nb', 'center')
def ic_stipple(c):
    rbc(c, 0, 0, 60, pallor=0.3, pale=0.1)
    rnd = random.Random(8)
    for i in range(26):
        a = rnd.uniform(0, 6.28); r_ = rnd.uniform(0, 50); c.drawCircle(r_ * math.cos(a), r_ * math.sin(a), 3.5, paint(hexc('#24407A')))
def ic_ring(c, label=True):
    c.drawCircle(0, 0, 66, paint(hexc('#E3D6EE'))); c.drawCircle(0, 0, 66, OL(4))
    c.drawCircle(0, 0, 30, paint(hexc('#6A3D9A')))
    for i in range(16):
        a = i / 16 * 2 * math.pi; c.drawCircle(42 * math.cos(a), 42 * math.sin(a), 7, paint(hexc('#1F4E9C')))
    if label: text(c, 'Prussian blue stain', 0, 100, 24, hexc(OUT, 0.7), 'nb', 'center')

# ------------------------------------------------------------------ TAILS strip
LET = [('T', 'thal'), ('A', 'chronic dz'), ('I', 'iron def.'), ('L', 'lead'), ('S', 'sidero')]
def tails_strip(c, active, t, t0, y=300):
    k = eout(prog(t, t0, t0 + 0.4))
    if k <= 0: return
    for i, (L, lab) in enumerate(LET):
        x = 220 + i * 160; on = L in active
        col = COLS[L] if on else '#C9C1B0'
        if on:
            c.drawRoundRect(skia.Rect.MakeLTRB(x - 62, y - 92, x + 62, y + 40), 22, 22, paint(hexc(col, 0.14 * k)))
            c.drawRoundRect(skia.Rect.MakeLTRB(x - 62, y - 92, x + 62, y + 40), 22, 22, paint(hexc(col, k), 'stroke', 4))
        text(c, L, x, y, 100, hexc(col, k), 'anton', 'center')
        text(c, lab, x, y + 30, 22, hexc(col, k * (1 if on else 0.8)), 'nbl', 'center')

def note(c, segs, y, t0, t, size=34):
    k = eout(prog(t, t0, t0 + 0.35))
    if k <= 0: return
    f = N.font('nbl', size); w = sum(f.measureText(s) for s, _ in segs) + 60
    c.drawRoundRect(skia.Rect.MakeLTRB(W / 2 - w / 2, y - size - 6, W / 2 + w / 2, y + 22), 26, 26, paint(hexc('#FFF7C8', 0.95 * k)))
    c.drawRoundRect(skia.Rect.MakeLTRB(W / 2 - w / 2, y - size - 6, W / 2 + w / 2, y + 22), 26, 26, paint(hexc(YEL, k), 'stroke', 4))
    x = W / 2 - w / 2 + 30
    for s, col in segs: c.drawString(s, x, y, f, paint(hexc(col, k))); x += f.measureText(s)

# ------------------------------------------------------------------ pages
def p1(c, t):
    title(c, 'MICROCYTIC', 420, 170, MI, 0.2, t)
    title(c, 'ANEMIAS', 560, 120, NAVY, 0.45, t)
    tt = cue('01', 'TAILS')
    for i, ((L, lab), fn) in enumerate(zip(LET, (E6.ic_target, E6.ic_flame, E6.ic_iron, E6.ic_lead, E6.ic_sidero))):
        x = 130 + i * 205; tk = tt + 0.15 * i
        k = eout(prog(t, tk, tk + 0.3))
        if k > 0: text(c, L, x, 760, 130, hexc(COLS[L], k), 'anton', 'center')
        icon(c, fn, x, 880, back(prog(t, tk + 0.1, tk + 0.45)), 0.65)
        if k > 0: text(c, lab, x, 980, 30, hexc(INK, k), 'nbl', 'center')
    ti = cue('01', 'how each one is diagnosed')
    kk = back(prog(t, ti, ti + 0.4))
    if kk > 0:
        c.save(); c.translate(W / 2, 1130); c.scale(kk, kk); c.rotate(-3)
        c.drawRoundRect(skia.Rect.MakeLTRB(-350, -62, 350, 62), 20, 20, paint(hexc(YEL)))
        text(c, 'HOW EACH IS DIAGNOSED', 0, 24, 62, hexc(NAVY), 'anton', 'center'); c.restore()

def p2(c, t):   # T - thalassemia
    tails_strip(c, 'T', t, S0('02') - 0.2)
    title(c, 'THALASSEMIA', 470, 110, COLS['T'], S0('02'), t)
    chip(c, 300, 600, 'IRON STUDIES', 'NORMAL', COLS['T'], cue('02', 'normal iron studies'), t)
    chip(c, 790, 600, 'RDW', 'NORMAL', COLS['T'], cue('02', 'normal RDW'), t)
    tt = cue('02', 'target cells')
    k = back(prog(t, tt, tt + 0.4))
    if k > 0:
        c.save(); c.translate(250, 790); c.scale(k, k)
        for dx, dy in ((-60, -20), (10, -40), (70, 10), (-30, 50), (40, 70)): rbc(c, dx, dy, 34, pallor=0.7, pale=0.2, target=True)
        c.restore()
        text(c, 'target cells', 250, 930, 38, hexc(COLS['T'], clamp(k)), 'nbl', 'center')
    te, th = cue('02', 'Electrophoresis confirms it'), cue('02', 'raised HbA2')
    E5.gel_lane(c, 760, 860, ease(prog(t, th, th + 0.5)), COLS['T'], back(prog(t, te, te + 0.4)) * 0.75)
    write(c, [('electrophoresis', COLS['T'])], 600, 1060, 38, te, t, 'nbl')
    note(c, [('beta thal trait: ', INK), ('HbA2 > 3.5%', COLS['T'])], 1170, th, t, 38)
    note(c, [('alpha thal trait: electrophoresis ', INK), ('normal', COLS['T'])], 1270, th + 0.6, t, 30)

def p3(c, t):   # A - chronic disease
    tails_strip(c, 'A', t, S0('03') - 0.2)
    title(c, 'ANEMIA OF CHRONIC DISEASE', 470, 80, COLS['A'], S0('03'), t)
    ti, th, tl = cue('03', 'inflammation'), cue('03', 'Hepcidin locks iron away'), cue('03', 'locks iron away')
    icon(c, E6.ic_flame, 180, 660, back(prog(t, ti, ti + 0.4)), 0.9)
    N.hand_arrow(c, (250, 660, 300, 620, 340, 620, 380, 650), ti + 0.3, t, OUT, 6)
    kh = back(prog(t, th, th + 0.4))
    if kh > 0:
        c.save(); c.translate(520, 660); c.scale(kh, kh); R.pill(c, 0, 0, 'HEPCIDIN', 44, COLS['A'], '#FFFFFF', 'anton', h=80); c.restore()
        R.arrow_up(c, 650, 660, 46, hexc(COLS['A'], clamp(kh)))
    N.hand_arrow(c, (690, 660, 740, 620, 780, 620, 820, 650), th + 0.3, t, OUT, 6)
    icon(c, lambda c: ic_store(c, ease(prog(t, tl + 0.3, tl + 0.8))), 900, 660, back(prog(t, th + 0.4, th + 0.8)), 0.75)
    write(c, [('iron gets ', INK), ('locked away', COLS['A'])], 560, 790, 40, tl + 0.2, t, 'nbl')
    note(c, [('e.g. ', INK), ('RA, chronic infection, cancer, CKD', COLS['A'])], 920, ti + 0.4, t, 32)
    chip(c, 300, 1060, 'FERRITIN', 'HIGH', COLS['A'], cue('03', 'ferritin is high'), t, up=True)
    chip(c, 780, 1060, 'TIBC', 'LOW', COLS['A'], cue('03', 'TIBC is low'), t, up=False)

def p4(c, t):   # I - iron deficiency
    tails_strip(c, 'I', t, S0('04') - 0.2)
    title(c, 'IRON DEFICIENCY', 470, 100, COLS['I'], S0('04'), t)
    to = cue('04', 'the opposite')
    icon(c, lambda c: E5.ic_gauge(c, lerp(0.5, 0.03, ease(prog(t, to, to + 0.8))), COLS['I']), W / 2, 650, back(prog(t, S0('04'), S0('04') + 0.4)), 0.85)
    chip(c, 200, 830, 'FERRITIN', 'LOW', COLS['I'], cue('04', 'ferritin is low'), t, up=False)
    chip(c, 540, 830, 'TIBC', 'HIGH', COLS['I'], cue('04', 'TIBC is high'), t, up=True)
    chip(c, 870, 830, 'RDW', 'HIGH', COLS['I'], cue('04', 'so is the RDW'), t, up=True)
    note(c, [('ferritin ', INK), ('< 30 ng/mL', COLS['I']), (' strongly suggests it', INK)], 960, cue('04', 'so is the RDW') + 0.3, t, 32)
    tg = cue('04', 'older adult')
    icon(c, E6.ic_drop, 220, 1130, back(prog(t, tg, tg + 0.4)), 0.9)
    write(c, [('older adult = ', INK), ('find the GI bleed', RED)], 320, 1120, 46, tg, t, 'nbl')
    write(c, [('(think colon cancer)', INK)], 320, 1180, 34, cue('04', 'GI bleed') + 0.2, t, 'nb')

LEADM = [('L', 'Lead lines', 'gums + long bones', 'lead lines'), ('E', 'Encephalopathy', '+ basophilic stippling', 'encephalopathy'),
         ('A', 'Abdominal colic', '+ anemia', 'abdominal colic'), ('D', 'Drops', 'wrist + foot drop', 'wrist or foot drop')]
def p5(c, t):   # L - lead
    tails_strip(c, 'L', t, S0('05') - 0.2)
    title(c, 'LEAD POISONING', 470, 100, COLS['L'], S0('05'), t)
    tb = cue('05', 'basophilic stippling')
    icon(c, ic_stipple, 210, 640, back(prog(t, tb, tb + 0.4)), 1.0)
    write(c, [('basophilic', COLS['L'])], 310, 630, 42, tb, t, 'nbl'); write(c, [('stippling', COLS['L'])], 310, 680, 42, tb + 0.2, t, 'nbl')
    chip(c, 800, 650, 'BLOOD LEAD', 'LEVEL', COLS['L'], cue('05', 'blood lead level'), t)
    k = eout(prog(t, cue('05', 'Remember LEAD'), cue('05', 'Remember LEAD') + 0.4))
    if k > 0: text(c, 'mnemonic', W / 2, 800, 32, hexc(INK, 0.6 * k), 'nb', 'center')
    y = 880
    for L, nm, sub, ph in LEADM:
        tt = cue('05', ph)
        kk = eout(prog(t, tt, tt + 0.3)); kL = eout(prog(t, cue('05', 'Remember LEAD'), cue('05', 'Remember LEAD') + 0.4))
        if kL > 0: text(c, L, 160, y + 30, 92, hexc(COLS['L'] if kk > 0.5 else '#C9C1B0', kL), 'anton', 'center')
        if kk > 0:
            text(c, nm, 240, y + 8, 44, hexc(INK, kk), 'nbl'); text(c, sub, 240, y + 52, 30, hexc(INK, 0.65 * kk), 'nb')
        y += 115

def p6(c, t):   # S - sideroblastic
    tails_strip(c, 'S', t, S0('06') - 0.2)
    title(c, 'SIDEROBLASTIC', 470, 110, COLS['S'], S0('06'), t)
    tr_ = cue('06', 'ring sideroblasts')
    icon(c, lambda c: ic_ring(c, False), W / 2, 700, back(prog(t, tr_, tr_ + 0.4)), 1.7)
    write(c, [('ring sideroblasts', COLS['S'])], 330, 920, 46, tr_, t, 'nbl')
    write(c, [('on ', INK), ('Prussian blue', '#1F4E9C'), (' stain (marrow)', INK)], 250, 980, 38, cue('06', 'Prussian blue stain'), t, 'nbl')
    ta, ti = cue('06', 'alcohol'), cue('06', 'isoniazid')
    icon(c, E6.ic_bottle, 250, 1140, back(prog(t, ta, ta + 0.4)), 0.8)
    write(c, [('alcohol', INK)], 320, 1150, 42, ta, t, 'nbl')
    icon(c, lambda c: E2.ic_bottle(c, 'INH', '#8FB3E8'), 640, 1140, back(prog(t, ti, ti + 0.4)), 0.7)
    write(c, [('isoniazid', INK)], 700, 1130, 42, ti, t, 'nbl'); write(c, [('(B6 deficiency)', INK)], 700, 1176, 30, ti + 0.3, t, 'nb')

def p7(c, t):   # recap table
    k0 = eout(prog(t, S0('07') - 0.2, S0('07') + 0.3))
    if k0 <= 0: return
    c.saveLayerAlpha(None, int(255 * k0))
    title(c, 'MICROCYTIC: HOW TO DIAGNOSE', 330, 76, NAVY, S0('07') - 0.3, t)
    rows = [('T', 'Thalassemia', 'electrophoresis (HbA2)'), ('A', 'Chronic disease', 'ferritin HIGH, TIBC LOW'), ('I', 'Iron deficiency', 'ferritin LOW, RDW HIGH'),
            ('L', 'Lead', 'blood lead level, stippling'), ('S', 'Sideroblastic', 'ring sideroblasts')]
    y = 470
    for L, nm, dx in rows:
        r = skia.Rect.MakeLTRB(60, y - 52, W - 40, y + 44)
        c.drawRoundRect(r, 18, 18, paint(hexc('#FFFFFF', 0.8))); c.drawRoundRect(r, 18, 18, paint(hexc(COLS[L]), 'stroke', 4))
        text(c, L, 105, y + 16, 60, hexc(COLS[L]), 'anton', 'center')
        text(c, nm, 150, y + 12, 32, hexc(INK), 'nbl'); text(c, dx, W - 70, y + 12, 30, hexc(COLS[L]), 'nbl', 'right')
        y += 112
    c.restore()
    tc = cue('07', 'split')
    if t >= tc:
        kk = back(prog(t, tc, tc + 0.35))
        c.save(); c.translate(W / 2, 1130); c.scale(kk, kk); c.rotate(-4)
        c.drawRoundRect(skia.Rect.MakeLTRB(-330, -70, 330, 70), 20, 20, paint(hexc(YEL)))
        text(c, "THAT'S THE SPLIT", 0, 30, 84, hexc(NAVY), 'anton', 'center', spacing=2); c.restore()

FN = {'p1': p1, 'p2': p2, 'p3': p3, 'p4': p4, 'p5': p5, 'p6': p6, 'p7': p7}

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
        for ts in sys.argv[2:]: skia.Image.fromarray(frame(float(ts)), colorType=skia.kRGBA_8888_ColorType).save(f'e7_{ts}.png')
    elif sys.argv[1] == 'part':
        k, n = int(sys.argv[2]), int(sys.argv[3]); NF = int(DUR * FPS)
        render_range(NF * k // n, NF * (k + 1) // n, f'e7_part{k}.mp4')
    else: print('DUR', DUR)
