"""DDx Split ep5 - iron deficiency vs thalassemia trait, notebook layout."""
import os, sys, json, math, random, subprocess, skia
import render_ep3 as E3
E2, N, M, R = E3.E2, E3.N, E3.M, E3.R
from render_light import hexc, clamp, prog, ease, eout, back, lerp, paint, text

W, H, FPS = 1080, 1920, 30
D = json.load(open(os.environ.get('EP5_TIMING', 'timing_ep5.json')))
M.WORDS = D['words']; M.SECS = {s['sec']: s for s in D['secs']}; M.CHUNKS = M.make_chunks()
M.KEY.update({'iron': '#FFB08A', 'deficiency': '#FFB08A', 'thalassemia': '#9CC3FF', 'thal': '#9CC3FF', 'ferritin': R.CAP_YEL})
cue, S0, S1 = M.cue, M.S0, M.S1
T_END = S1('06') + float(os.environ.get('END_GAP', '1.0')); DUR = round(T_END + float(os.environ.get('END_HOLD', '2.6')), 2)
M.T_END = N.T_END = T_END; M.DUR = N.DUR = DUR
NAVY, RED, INK, YEL = N.NAVY, N.RED, N.INK, N.YEL
FE, TH = '#B5542C', '#2E6FB7'          # iron deficiency / thalassemia colours
OUT = '#2B2B33'; OL = E2.OL
write, title, heading, hand_arrow, icon, verdict, chip = N.write, N.title, N.heading, N.hand_arrow, E2.icon, E2.verdict, E3.chip
PAGES = [('p1', 0.0, S0('02') - 0.3), ('p2', S0('02') - 0.3, S0('03') - 0.3), ('p3', S0('03') - 0.3, S0('04') - 0.3),
         ('p4', S0('04') - 0.3, S0('05') - 0.3), ('p5', S0('05') - 0.3, S0('5b') - 0.3), ('p5b', S0('5b') - 0.3, S0('06') - 0.3), ('p6', S0('06') - 0.3, T_END), ('end', T_END, DUR + 1)]
XF = 0.4

# ------------------------------------------------------------------ red cells
def rbc(c, x, y, r, pallor=0.35, pale=0.0, target=False, a=1.0):
    """red cell seen face-on: rim colour + central pallor; target cell has a central dense spot"""
    rim = (int(lerp(0xD4, 0xE8, pale)), int(lerp(0x45, 0x9A, pale)), int(lerp(0x4A, 0x9A, pale)))
    col = skia.Color4f(rim[0] / 255, rim[1] / 255, rim[2] / 255, a).toColor()
    c.drawCircle(x, y, r, paint(hexc('#000000', 0.10 * a), blur=3))
    sh = skia.GradientShader.MakeRadial(skia.Point(x, y), r, [skia.Color4f(1, 0.93, 0.92, a).toColor(), skia.Color4f(1, 0.93, 0.92, a).toColor(), col, col],
                                        [0, pallor * 0.85, min(0.98, pallor + 0.25), 1.0])
    c.drawCircle(x, y, r, skia.Paint(AntiAlias=True, Shader=sh))
    if target: c.drawCircle(x, y, r * 0.32, paint(skia.Color4f(0.80, 0.24, 0.27, a).toColor(), blur=1.0))
    c.drawCircle(x, y, r, paint(skia.Color4f(0.55, 0.15, 0.17, 0.5 * a).toColor(), 'stroke', 2))

# ------------------------------------------------------------------ icons
def ic_gauge(c, level, col, label='Fe'):
    c.drawRoundRect(skia.Rect.MakeLTRB(-120, -100, 120, 70), 30, 30, paint(hexc('#FFFFFF'))); c.drawRoundRect(skia.Rect.MakeLTRB(-120, -100, 120, 70), 30, 30, OL())
    arc = skia.Path(); arc.addArc(skia.Rect.MakeLTRB(-90, -70, 90, 110), 200, 140)
    c.drawPath(arc, paint(hexc('#E8E2D0'), 'stroke', 18))
    seg = skia.Path(); seg.addArc(skia.Rect.MakeLTRB(-90, -70, 90, 110), 200, 140 * level); c.drawPath(seg, paint(hexc(col), 'stroke', 18))
    text(c, 'E', -92, 46, 30, hexc(RED), 'anton', 'center'); text(c, 'F', 92, 46, 30, hexc(N.TEAL), 'anton', 'center')
    a = math.radians(200 + 140 * level)
    c.drawLine(0, 20, 78 * math.cos(a), 20 + 78 * math.sin(a), paint(hexc(OUT), 'stroke', 7)); c.drawCircle(0, 20, 10, paint(hexc(OUT)))
    text(c, label, 0, 58, 30, hexc(OUT), 'nbl', 'center')

def ic_factory(c, t, t0):
    c.drawRect(skia.Rect.MakeLTRB(-110, -40, 60, 70), paint(hexc('#D9C9B0'))); c.drawRect(skia.Rect.MakeLTRB(-110, -40, 60, 70), OL())
    roof = skia.Path(); roof.moveTo(-110, -40)
    for i in range(3): roof.lineTo(-110 + i * 57 + 28, -80); roof.lineTo(-110 + (i + 1) * 57, -40)
    c.drawPath(roof, paint(hexc('#C2AE8C'))); c.drawPath(roof, OL())
    c.drawRect(skia.Rect.MakeLTRB(20, -120, 46, -60), paint(hexc('#A9927A'))); c.drawRect(skia.Rect.MakeLTRB(20, -120, 46, -60), OL(4))
    c.drawRoundRect(skia.Rect.MakeLTRB(-40, 20, 0, 70), 6, 6, paint(hexc('#8A6E52')))
    text(c, 'MARROW', -26, -4, 22, hexc(OUT), 'nbl', 'center')
    c.drawRect(skia.Rect.MakeLTRB(60, 50, 420, 64), paint(hexc('#8A96A8')))                 # conveyor
    el = max(0.0, t - t0)
    for i in range(12):
        x = 70 + ((el * 120 + i * 30) % 350)
        rbc(c, x, 38, 11, pallor=0.3, pale=0.3)

def ic_gel(c, k_hl):
    c.drawRoundRect(skia.Rect.MakeLTRB(-170, -150, 170, 150), 16, 16, paint(hexc('#DDE6F2'))); c.drawRoundRect(skia.Rect.MakeLTRB(-170, -150, 170, 150), 16, 16, OL())
    for lx, lab in ((-70, 'normal'), (70, 'beta thal\ntrait')):
        c.drawRect(skia.Rect.MakeLTRB(lx - 45, -130, lx + 45, 120), paint(hexc('#C8D5E8')))
        for by, h, nm, base in ((-80, 22, 'A', 0.9), (20, 10, 'A2', 0.55), (80, 8, 'F', 0.3)):
            hh, a = h, base
            if nm == 'A2' and lx > 0: hh, a = h + 10 * k_hl, base + 0.4 * k_hl
            c.drawRoundRect(skia.Rect.MakeLTRB(lx - 38, by - hh / 2, lx + 38, by + hh / 2), 5, 5, paint(hexc('#1E2D5A', a)))
    for by, nm in ((-80, 'A'), (20, 'A2'), (80, 'F')): text(c, nm, -150, by + 10, 26, hexc(OUT), 'nbl', 'center')
    text(c, 'normal', -70, 146, 24, hexc(OUT, 0.8), 'nb', 'center'); text(c, 'beta thal trait', 70, 146, 24, hexc(TH), 'nbl', 'center')
    if k_hl > 0:
        c.drawRoundRect(skia.Rect.MakeLTRB(20, 0, 120, 40), 10, 10, paint(hexc(YEL, k_hl), 'stroke', 6))
        R.arrow_up(c, 150, 20, 40, hexc(RED, k_hl))

# ------------------------------------------------------------------ pages
def p1(c, t):
    title(c, 'IRON DEFICIENCY', 430, 132, FE, cue('01', 'Iron deficiency'), t)
    title(c, 'vs', 530, 64, INK, cue('01', 'thalassemia trait') - 0.2, t)
    title(c, 'THALASSEMIA TRAIT', 650, 116, TH, cue('01', 'thalassemia trait'), t)
    ts = cue('01', 'small pale red cells')
    k = back(prog(t, ts, ts + 0.5))
    if k > 0:
        c.save(); c.translate(W / 2, 880); c.scale(k, k)
        rbc(c, -250, 0, 78, pallor=0.32); text(c, 'normal', -250, 120, 34, hexc(INK), 'nb', 'center')
        for i, (dx, dy) in enumerate(((60, -30), (150, 20), (240, -20), (110, 70), (210, 80))):
            rbc(c, dx, dy, 34, pallor=0.55, pale=0.55)
        text(c, 'small + pale', 150, 160, 40, hexc(RED), 'nbl', 'center')
        R.pill(c, 150, -110, 'LOW MCV', 34, RED, '#FFFFFF', 'anton', h=60)
        c.restore()
    N.stamp(c, 330, 1210, back(prog(t, cue('01', '60 seconds'), cue('01', '60 seconds') + 0.45)), 'UNDER', '60 SEC')

LX, RX = 290, 790
def columns(c, sec, t, ttl, size=120, line_end=1330):
    title(c, ttl, 330, size, NAVY, S0(sec) - 0.1, t)
    k = eout(prog(t, S0(sec), S0(sec) + 0.4))
    if k <= 0: return
    c.drawLine(W / 2, 440, W / 2, line_end, paint(hexc(OUT, 0.18 * k), 'stroke', 4))
    if k > 0.4:
        R.pill(c, LX, 470, 'IRON DEFICIENCY', 34, FE, '#FFFFFF', 'anton', h=64)
        R.pill(c, RX, 470, 'THALASSEMIA TRAIT', 34, TH, '#FFFFFF', 'anton', h=64)

def p2(c, t):
    columns(c, '02', t, 'IRON STUDIES')
    tl, tr_ = cue('02', 'In iron deficiency'), cue('02', 'In thalassemia trait')
    icon(c, lambda c: ic_gauge(c, lerp(0.5, 0.03, ease(prog(t, tl, tl + 0.8))), FE), LX, 660, back(prog(t, tl, tl + 0.4)), 0.95)
    icon(c, lambda c: ic_gauge(c, lerp(0.3, 0.85, ease(prog(t, tr_, tr_ + 0.8))), N.TEAL), RX, 660, back(prog(t, tr_, tr_ + 0.4)), 0.95)
    write(c, [('tank ', INK), ('EMPTY', FE)], LX - 110, 790, 44, tl + 0.4, t, 'nbl')
    write(c, [('iron ', INK), ('FINE', N.TEAL)], RX - 90, 790, 44, tr_ + 0.4, t, 'nbl')
    chip(c, LX, 900, 'FERRITIN', 'LOW', FE, cue('02', 'ferritin is low'), t, up=False)
    chip(c, LX, 1020, 'TIBC', 'HIGH', FE, cue('02', 'TIBC is high'), t, up=True)
    tb = cue('02', 'both are normal')
    chip(c, RX, 900, 'FERRITIN', 'NORMAL', TH, tb, t); chip(c, RX, 1020, 'TIBC', 'NORMAL', TH, tb + 0.25, t)

def cell_cluster(c, cx, cy, k, sizes, seed, pale=0.5):
    if k <= 0: return
    rnd = random.Random(seed); pts = []
    for r_ in sizes:
        for _ in range(200):
            x, y = rnd.uniform(-180, 180), rnd.uniform(-110, 110)
            if all((x - qx) ** 2 + (y - qy) ** 2 > (r_ + qr + 6) ** 2 for qx, qy, qr in pts): pts.append((x, y, r_)); break
    for x, y, r_ in pts: rbc(c, cx + x, cy + y, r_ * k, pallor=0.55, pale=pale)

def p3(c, t):
    columns(c, '03', t, 'RDW')
    tv, tu = cue('03', 'vary in size'), cue('03', 'uniformly small')
    rnd = random.Random(3)
    cell_cluster(c, LX, 700, eout(prog(t, tv, tv + 0.5)), [rnd.choice((14, 20, 28, 36, 44)) for _ in range(12)], 8)
    cell_cluster(c, RX, 700, eout(prog(t, tu, tu + 0.5)), [19] * 16, 9, pale=0.3)
    write(c, [('sizes ', INK), ('vary', FE)], LX - 90, 880, 44, tv, t, 'nbl')
    write(c, [('all ', INK), ('small', TH)], RX - 80, 880, 44, tu, t, 'nbl')
    chip(c, LX, 1000, 'RDW', 'HIGH', FE, cue('03', 'RDW is high'), t, up=True)
    chip(c, RX, 1000, 'RDW', 'NORMAL', TH, cue('03', 'RDW is normal'), t)

def p4(c, t):
    columns(c, '04', t, 'RBC COUNT', line_end=850)
    tl, tr_ = cue('04', 'low in iron deficiency'), cue('04', 'normal or high in thalassemia')
    cell_cluster(c, LX, 640, eout(prog(t, tl, tl + 0.5)), [30, 26, 34, 28], 4)
    icon(c, lambda c: ic_factory(c, t, tr_), RX - 150, 650, back(prog(t, tr_, tr_ + 0.4)), 0.8)
    chip(c, LX, 790, 'RBC', 'LOW', FE, tl + 0.3, t, up=False)
    chip(c, RX, 790, 'RBC', 'NORMAL / HIGH', TH, tr_ + 0.3, t, up=True)
    # Mentzer index across both columns
    tf = cue('04', 'Divide MCV by RBCs')
    k = eout(prog(t, tf, tf + 0.4))
    if k > 0:
        text(c, 'MCV / RBC', W / 2, 960, 64, hexc(INK, k), 'anton', 'center')
        text(c, '(Mentzer index)', W / 2, 1006, 30, hexc(INK, 0.6 * k), 'nb', 'center')
    y = 1180
    kl = eout(prog(t, tf + 0.3, tf + 0.8))
    if kl > 0:
        c.drawLine(120, y, 120 + 840 * kl, y, paint(hexc(OUT), 'stroke', 6))
        for v in range(5, 26, 5):
            x = 120 + (v - 5) / 20 * 840
            if x <= 120 + 840 * kl: c.drawLine(x, y - 14, x, y + 14, paint(hexc(OUT), 'stroke', 4)); text(c, str(v), x, y + 46, 28, hexc(OUT, 0.7), 'nb', 'center')
    x13 = 120 + 8 / 20 * 840
    for tt, lo, lab, col in ((cue('04', 'over 13'), False, 'IRON DEF.', FE), (cue('04', 'under 13'), True, 'THAL', TH)):
        kk = eout(prog(t, tt, tt + 0.4))
        if kk <= 0: continue
        r = skia.Rect.MakeLTRB(120 if lo else x13, y - 34, x13 if lo else 960, y + 34)
        c.drawRect(r, paint(hexc(col, 0.22 * kk)))
        b_ = back(prog(t, tt, tt + 0.4)); c.save(); c.translate((r.left() + r.right()) / 2, y - 84); c.scale(b_, b_)
        R.pill(c, 0, 0, ('< 13  ' if lo else '> 13  ') + lab, 34, col, '#FFFFFF', 'anton', h=64); c.restore()
    k13 = eout(prog(t, cue('04', 'over 13'), cue('04', 'over 13') + 0.3))
    if k13 > 0:
        c.drawLine(x13, y - 50, x13, y + 50, paint(hexc(RED, k13), 'stroke', 7)); text(c, '13', x13, y + 92, 42, hexc(RED, k13), 'anton', 'center')

def smear(c, x, y, r, mode, k, t):
    if k <= 0: return
    c.save(); c.translate(x, y); c.scale(k, k)
    c.drawCircle(0, 0, r + 10, paint(hexc('#2B2B33'))); c.drawCircle(0, 0, r, paint(hexc('#F4E9EC')))
    c.save(); c.clipPath(skia.Path.Circle(0, 0, r), doAntiAlias=True)
    rnd = random.Random(12 if mode == 'ida' else 13); pts = []
    for i in range(140):
        px, py = rnd.uniform(-r, r), rnd.uniform(-r, r)
        if all((px - qx) ** 2 + (py - qy) ** 2 > 48 ** 2 for qx, qy in pts): pts.append((px, py))
    for i, (px, py) in enumerate(pts):
        if mode == 'ida':
            if i % 5 == 1:   # pencil cells
                c.save(); c.translate(px, py); c.rotate(rnd.uniform(-60, 60)); c.scale(1.9, 0.45); rbc(c, 0, 0, 21, pallor=0.45, pale=0.45); c.restore()
            else: rbc(c, px, py, rnd.uniform(13, 26), pallor=0.62, pale=0.55)
        else: rbc(c, px, py, rnd.uniform(19, 23), pallor=0.7, pale=0.2, target=(i % 4 != 3))
    c.restore(); c.restore()

def p5(c, t):
    columns(c, '05', t, 'THE SMEAR')
    tp, tt = cue('05', 'pencil cells'), cue('05', 'target cells')
    smear(c, LX, 760, 230, 'ida', back(prog(t, tp - 0.3, tp + 0.2)), t)
    smear(c, RX, 760, 230, 'thal', back(prog(t, tt - 0.3, tt + 0.2)), t)
    write(c, [('pencil cells', FE)], LX - 110, 1060, 44, tp, t, 'nbl')
    write(c, [('target cells', TH)], RX - 110, 1060, 44, tt, t, 'nbl')

def gel_lane(c, cx, cy, raised, col, k):
    if k <= 0: return
    c.save(); c.translate(cx, cy); c.scale(k, k)
    c.drawRoundRect(skia.Rect.MakeLTRB(-130, -200, 130, 200), 18, 18, paint(hexc('#DDE6F2'))); c.drawRoundRect(skia.Rect.MakeLTRB(-130, -200, 130, 200), 18, 18, OL())
    c.drawRect(skia.Rect.MakeLTRB(-60, -180, 60, 180), paint(hexc('#C8D5E8')))
    for by, h, nm, a in ((-110, 30, 'HbA', 0.9), (20, 12 + 16 * raised, 'HbA2', 0.5 + 0.45 * raised), (110, 10, 'HbF', 0.3)):
        c.drawRoundRect(skia.Rect.MakeLTRB(-50, by - h / 2, 50, by + h / 2), 6, 6, paint(hexc('#1E2D5A', a)))
        text(c, nm, -96, by + 10, 26, hexc(OUT), 'nbl', 'center')
    if raised > 0:
        c.drawRoundRect(skia.Rect.MakeLTRB(-62, -10, 62, 50), 12, 12, paint(hexc(YEL, raised), 'stroke', 7))
        R.arrow_up(c, 100, 20, 46, hexc(RED, raised))
    c.restore()

def p5b(c, t):
    columns(c, '5b', t, 'ELECTROPHORESIS', 104)
    tn, tr_ = cue('5b', 'normal in iron deficiency'), cue('5b', 'raised in beta thal trait')
    gel_lane(c, LX, 780, 0.0, FE, back(prog(t, tn - 0.2, tn + 0.3)))
    gel_lane(c, RX, 780, ease(prog(t, tr_ + 0.2, tr_ + 0.7)), TH, back(prog(t, tr_ - 0.2, tr_ + 0.3)))
    chip(c, LX, 1060, 'HbA2', 'NORMAL', FE, tn + 0.3, t)
    chip(c, RX, 1060, 'HbA2', 'RAISED', TH, tr_ + 0.4, t, up=True)
    for x, val, col, tt in ((LX, '< 3.5%', FE, tn + 0.5), (RX, '> 3.5%', TH, tr_ + 0.6)):
        k = back(prog(t, tt, tt + 0.4))
        if k > 0:
            c.save(); c.translate(x, 1175); c.scale(k, k)
            text(c, 'HbA2', -12, 0, 40, hexc(INK), 'anton', 'right'); text(c, val, 0, 0, 52, hexc(col), 'anton')
            c.restore()
    kn = eout(prog(t, tn + 0.7, tn + 1.1))
    if kn > 0:
        c.drawRoundRect(skia.Rect.MakeLTRB(290, 1225, 790, 1285), 30, 30, paint(hexc('#FFFFFF', 0.9 * kn)))
        text(c, 'normal HbA2: 2 – 3.5%', W / 2, 1266, 34, hexc(INK, kn), 'nbl', 'center')

def p6(c, t):
    columns(c, '06', t, 'THE SPLIT', 140)
    tl, tr_ = cue('06', 'low ferritin'), cue('06', 'Normal ferritin')
    chip(c, LX, 600, 'FERRITIN', 'LOW', FE, tl, t, up=False)
    chip(c, LX, 720, 'RDW', 'HIGH', FE, cue('06', 'high RDW'), t, up=True)
    verdict(c, LX, 900, '', 'IRON DEF.', FE, cue('06', 'mean iron deficiency'), t, size=66)
    chip(c, RX, 600, 'FERRITIN', 'NORMAL', TH, tr_, t)
    chip(c, RX, 720, 'RBC', 'HIGH', TH, cue('06', 'high RBC count'), t, up=True)
    verdict(c, RX, 900, '', 'THALASSEMIA', TH, cue('06', 'means thalassemia'), t, size=60)
    tc = cue('06', 'split')
    if t >= tc:
        kk = back(prog(t, tc, tc + 0.35))
        c.save(); c.translate(W / 2, 1180); c.scale(kk, kk); c.rotate(-4)
        c.drawRoundRect(skia.Rect.MakeLTRB(-330, -70, 330, 70), 20, 20, paint(hexc(YEL)))
        text(c, "THAT'S THE SPLIT", 0, 30, 84, hexc(NAVY), 'anton', 'center', spacing=2); c.restore()

def end(c, t):
    k = back(prog(t, T_END, T_END + 0.45))
    def card():
        c.drawImageRect(M.ICON, skia.Rect.MakeXYWH(-170, -360, 340, 340), M.SAMP)
        text(c, 'DDx Split', 0, 100, 110, hexc(NAVY), 'anton', 'center', spacing=2)
        text(c, 'Look-alike diagnoses, split.', 0, 165, 40, hexc(INK, 0.7), 'nb', 'center')
        c.save(); c.rotate(-2)
        c.drawRoundRect(skia.Rect.MakeLTRB(-420, 220, 420, 500), 26, 26, paint(hexc('#FFF7C8')))
        c.drawRoundRect(skia.Rect.MakeLTRB(-420, 220, 420, 500), 26, 26, paint(hexc(YEL), 'stroke', 5))
        text(c, 'NEXT TIME', 0, 285, 34, hexc(RED), 'anton', 'center', spacing=5)
        text(c, 'How the vignettes ask about', 0, 360, 50, hexc(INK), 'nbl', 'center')
        text(c, 'iron deficiency vs thal', 0, 422, 50, hexc(INK), 'nbl', 'center')
        text(c, 'how to tell them apart + a practice question', 0, 472, 30, hexc(INK, 0.7), 'nb', 'center')
        c.restore()
    R.pop(c, W / 2, 800, k, card)

FN = {'p1': p1, 'p2': p2, 'p3': p3, 'p4': p4, 'p5': p5, 'p5b': p5b, 'p6': p6, 'end': end}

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
        for ts in sys.argv[2:]: skia.Image.fromarray(frame(float(ts)), colorType=skia.kRGBA_8888_ColorType).save(f'e5_{ts}.png')
    elif sys.argv[1] == 'part':
        k, n = int(sys.argv[2]), int(sys.argv[3]); NF = int(DUR * FPS)
        render_range(NF * k // n, NF * (k + 1) // n, f'e5_part{k}.mp4')
    else: print('DUR', DUR)
