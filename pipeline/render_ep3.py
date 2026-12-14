"""DDx Split ep3 - PSGN vs IgA nephropathy, notebook layout."""
import os, sys, json, math, random, subprocess, skia
import render_ep2 as E2
N, M, R, V = E2.N, E2.M, E2.R, E2.V
from render_light import hexc, clamp, prog, ease, eout, back, lerp, paint, text

W, H, FPS = 1080, 1920, 30
D = json.load(open(os.environ.get('EP3_TIMING', 'timing_ep3.json')))
M.WORDS = D['words']; M.SECS = {s['sec']: s for s in D['secs']}; M.CHUNKS = M.make_chunks()
M.KEY.update({'psgn': R.CAP_CORAL, 'iga': R.CAP_TEAL, 'c3': R.CAP_YEL})
cue, S0, S1 = M.cue, M.S0, M.S1
T_END = S1('06') + 1.0; DUR = round(T_END + 2.6, 2)
M.T_END = N.T_END = T_END; M.DUR = N.DUR = DUR
NAVY, RED, INK, TEAL, CORAL, YEL = N.NAVY, N.RED, N.INK, N.TEAL, N.CORAL, N.YEL
PS, IG = '#D9483B', '#1C8C82'          # PSGN / IgA colours
OUT = '#2B2B33'; OL = E2.OL
write, title, heading, hand_arrow, beaker, icon, clue, verdict, node = N.write, N.title, N.heading, N.hand_arrow, N.beaker, E2.icon, E2.clue, E2.verdict, E2.node
PAGES = [('p1', 0.0, S0('02') - 0.3), ('p2', S0('02') - 0.3, S0('03') - 0.3), ('p3', S0('03') - 0.3, S0('04') - 0.3),
         ('p4', S0('04') - 0.3, S0('05') - 0.3), ('p5', S0('05') - 0.3, S0('06') - 0.3), ('p6', S0('06') - 0.3, T_END), ('end', T_END, DUR + 1)]
XF = 0.4
COLA, BLOODY = '#5B2C17', '#C8322B'

# ------------------------------------------------------------------ icons
def face(c, hair='#3B2A20', kid=False, puffy=False, sick=False):
    r = 58 if kid else 54
    c.drawCircle(0, 0, r, paint(hexc(N.SKIN))); c.drawCircle(0, 0, r, OL())
    hp = skia.Path()
    if kid: hp.moveTo(-30, -50); hp.quadTo(-6, -78, 6, -54); hp.quadTo(20, -80, 34, -48); hp.quadTo(0, -40, -30, -50)
    else: hp.moveTo(-r, -4); hp.cubicTo(-r - 4, -70, r + 4, -76, r, -8); hp.cubicTo(30, -36, -20, -40, -r, -4)
    c.drawPath(hp, paint(hexc(hair))); c.drawPath(hp, OL(4))
    for ex in (-20, 20):
        if puffy:
            c.drawOval(skia.Rect.MakeLTRB(ex - 18, 6, ex + 18, 26), paint(hexc('#F2A3A3'))); c.drawOval(skia.Rect.MakeLTRB(ex - 18, 6, ex + 18, 26), OL(3))
            c.drawLine(ex - 9, 2, ex + 9, 2, OL(4))
        else: c.drawCircle(ex, 0, 6, paint(hexc(OUT)))
    if sick: c.drawRect(skia.Rect.MakeLTRB(-18, 26, 18, 30), paint(hexc(OUT)))
    else:
        p = skia.Path(); p.moveTo(-14, 28); p.quadTo(0, 38, 14, 28); c.drawPath(p, OL(4))
    for bx in (-34, 34): c.drawCircle(bx, 20, 9, paint(hexc('#F28C8C', 0.5)))

def ic_throat(c):
    c.drawOval(skia.Rect.MakeLTRB(-60, -46, 60, 46), paint(hexc('#B8323A'))); c.drawOval(skia.Rect.MakeLTRB(-60, -46, 60, 46), OL())
    c.drawOval(skia.Rect.MakeLTRB(-40, -30, 40, 34), paint(hexc('#7A1E28')))
    c.drawOval(skia.Rect.MakeLTRB(-10, -32, 10, -6), paint(hexc('#E46A72')))           # uvula
    for x in (-34, 34): c.drawCircle(x, 6, 13, paint(hexc('#F07C84')))                 # tonsils
    for i in range(5): c.drawCircle(-24 + i * 12, 54 + (i % 2) * 6, 7, paint(hexc('#7FC241'))); c.drawCircle(-24 + i * 12, 54 + (i % 2) * 6, 7, OL(3))  # strep chain
def ic_virus(c):
    for i in range(10):
        a = i / 10 * 2 * math.pi; c.drawLine(40 * math.cos(a), 40 * math.sin(a), 58 * math.cos(a), 58 * math.sin(a), OL(5))
        c.drawCircle(60 * math.cos(a), 60 * math.sin(a), 8, paint(hexc('#F2B84B'))); c.drawCircle(60 * math.cos(a), 60 * math.sin(a), 8, OL(3))
    c.drawCircle(0, 0, 42, paint(hexc('#8BC86A'))); c.drawCircle(0, 0, 42, OL())
    for ex in (-13, 13): c.drawCircle(ex, -4, 5, paint(hexc(OUT)))
    p = skia.Path(); p.moveTo(-12, 16); p.quadTo(0, 8, 12, 16); c.drawPath(p, OL(4))
def ic_bp(c):
    c.drawCircle(0, 0, 56, paint(hexc('#FFFFFF'))); c.drawCircle(0, 0, 56, OL())
    for i in range(9):
        a = math.radians(-210 + i * 30); c.drawLine(44 * math.cos(a), 44 * math.sin(a), 52 * math.cos(a), 52 * math.sin(a), OL(3))
    arc = skia.Path(); arc.addArc(skia.Rect.MakeLTRB(-44, -44, 44, 44), 0, -60); c.drawPath(arc, paint(hexc(RED), 'stroke', 8))
    a = math.radians(-20); c.drawLine(0, 0, 40 * math.cos(a), 40 * math.sin(a), paint(hexc(RED), 'stroke', 6)); c.drawCircle(0, 0, 7, paint(hexc(OUT)))
    text(c, 'BP', 0, 36, 22, hexc(OUT), 'nbl', 'center')
def ic_cola(c): N.beaker(c, 0, 0, COLA, 1.3)

def chip(c, x, y, label, val, col, t0, t, up=None):
    k = back(prog(t, t0, t0 + 0.35))
    if k <= 0: return
    f1, f2 = N.font('anton', 46), N.font('nbl', 40)
    w = f1.measureText(label) + f2.measureText(val) + (110 if up is not None else 70)
    c.save(); c.translate(x, y); c.scale(k, k)
    r = skia.Rect.MakeLTRB(-w / 2, -42, w / 2, 42)
    c.drawRoundRect(r, 42, 42, paint(hexc('#FFFFFF'))); c.drawRoundRect(r, 42, 42, paint(hexc(col), 'stroke', 5))
    xx = -w / 2 + 30; c.drawString(label, xx, 16, f1, paint(hexc(OUT))); xx += f1.measureText(label) + 16
    c.drawString(val, xx, 15, f2, paint(hexc(col))); xx += f2.measureText(val) + 26
    if up is not None: R.arrow_up(c, xx, -2, 40, hexc(col), not up)
    c.restore()

def timeline(c, y, left_fn, mid, right_fn, col, t1, t2, t3, t):
    icon(c, left_fn, 180, y, back(prog(t, t1, t1 + 0.4)), 0.9)
    hand_arrow(c, (270, y, 400, y - 40, 560, y - 40, 680, y), t2, t, col, 7)
    k = back(prog(t, t2 + 0.2, t2 + 0.6))
    if k > 0:
        c.save(); c.translate(475, y - 66); c.scale(k, k); c.rotate(-3)
        R.pill(c, 0, 0, mid, 40, col, '#FFFFFF', 'anton', h=72); c.restore()
    icon(c, right_fn, 790, y, back(prog(t, t3, t3 + 0.4)), 0.95)

# ------------------------------------------------------------------ immunofluorescence (drawn illustration)
LOOPS = [(-70, -60, 62), (10, -95, 58), (85, -45, 60), (95, 45, 56), (25, 95, 58), (-60, 70, 60), (-100, 5, 52), (8, 4, 46)]
def if_field(c, x, y, r, mode, k, t):
    if k <= 0: return
    c.save(); c.translate(x, y); c.scale(k, k)
    c.drawCircle(0, 0, r + 10, paint(hexc('#2B2B33'))); c.drawCircle(0, 0, r, paint(hexc('#05070A')))
    c.save(); c.clipPath(skia.Path.Circle(0, 0, r), doAntiAlias=True)
    c.drawCircle(0, 0, 172, paint(hexc('#1B5E2A', 0.35), 'stroke', 3))                       # Bowman capsule
    for lx, ly, lr in LOOPS: c.drawCircle(lx, ly, lr, paint(hexc('#1E6B2F', 0.30), 'stroke', 3))
    rnd = random.Random(7); tw = 0.75 + 0.25 * math.sin(t * 3)
    if mode == 'psgn':        # granular, lumpy-bumpy deposits along the capillary walls: starry sky
        for lx, ly, lr in LOOPS:
            for i in range(int(lr / 4)):
                a = rnd.random() * 2 * math.pi; rr = lr + rnd.uniform(-5, 5); px, py = lx + rr * math.cos(a), ly + rr * math.sin(a)
                s = rnd.uniform(3.5, 8)
                c.drawCircle(px, py, s * 2.4, paint(skia.Color4f(0.35, 1.0, 0.45, 0.22 * tw).toColor(), blur=6))
                c.drawCircle(px, py, s, paint(hexc('#A8FF9C', 0.95)))
    else:                     # mesangial IgA: bright branching stalks between loops
        # mesangial areas sit in the gaps between capillary loops: a lobular, branching network in the tuft centre
        hubs = [(x * 1.9, y * 1.9) for x, y in [(0, 0), (-38, -40), (45, -28), (48, 40), (-30, 40), (-70, -5), (10, -55), (5, 55)]]
        net = skia.Path()
        for i, (ax, ay) in enumerate(hubs[1:], 1):
            net.moveTo(0, 0); net.quadTo(ax * 0.5 + (8 if i % 2 else -8), ay * 0.5, ax, ay)
        for (ax, ay), (bx, by) in ((hubs[1], hubs[6]), (hubs[6], hubs[2]), (hubs[2], hubs[3]), (hubs[3], hubs[7]), (hubs[7], hubs[4]), (hubs[4], hubs[5]), (hubs[5], hubs[1])):
            net.moveTo(ax, ay); net.lineTo(bx, by)
        c.drawPath(net, paint(skia.Color4f(0.35, 1.0, 0.45, 0.28 * tw).toColor(), 'stroke', 34, blur=14))
        c.drawPath(net, paint(hexc('#7DF27A', 0.8), 'stroke', 14, blur=4))
        for hx, hy in hubs:
            c.drawCircle(hx, hy, 24, paint(skia.Color4f(0.4, 1.0, 0.5, 0.35 * tw).toColor(), blur=10))
            for j in range(5):
                a = rnd.random() * 2 * math.pi; d = rnd.uniform(0, 22)
                c.drawCircle(hx + d * math.cos(a), hy + d * math.sin(a), rnd.uniform(4, 7), paint(hexc('#C9FFC2', 0.9)))
    c.restore()
    text(c, 'illustration', r - 30, r - 8, 18, hexc('#FFFFFF', 0.45), 'nb', 'right')
    c.restore()

# ------------------------------------------------------------------ electron microscopy schematics
import em_tem
EM = {k: v for k, v in (('p0', em_tem.psgn(False)), ('p1', em_tem.psgn(True)), ('i0', em_tem.iga(False)), ('i1', em_tem.iga(True)))}

def tag(c, s_, x, y, col='#FFFFFF', bg='#14213A', size=24):
    f = N.font('nbl', size); w = f.measureText(s_) + 22
    c.drawRoundRect(skia.Rect.MakeLTRB(x - w / 2, y - size * 0.95, x + w / 2, y + size * 0.45), 10, 10, paint(hexc(bg, 0.82)))
    text(c, s_, x, y, size, hexc(col), 'nbl', 'center')

def em_panel(c, cx, cy, base, dep, col, k, kd):
    if k <= 0: return
    c.save(); c.translate(cx, cy); c.scale(k, k)
    r = skia.Rect.MakeLTRB(-220, -250, 220, 250); rr = skia.RRect.MakeRectXY(r, 22, 22)
    c.drawRRect(rr, paint(hexc('#000000', 0.18), blur=14))
    c.save(); c.clipRRect(rr, True)
    c.drawImageRect(EM[base], r, skia.SamplingOptions(skia.FilterMode.kLinear))
    if kd > 0:
        p = skia.Paint(); p.setAlphaf(clamp(kd)); c.drawImageRect(EM[dep], r, skia.SamplingOptions(skia.FilterMode.kLinear), p)
    c.restore()
    c.drawRRect(rr, paint(hexc(col), 'stroke', 6))
    text(c, 'TEM · illustration', 200, 236, 16, hexc('#FFFFFF', 0.55), 'nb', 'right')
    c.restore()

def em_psgn(c, k, t):
    th = cue('05', 'subepithelial humps'); kd = eout(prog(t, th - 0.2, th + 0.4))
    em_panel(c, 280, 760, 'p0', 'p1', PS, k, kd)
    if k < 0.95: return
    c.save(); c.translate(280, 760)
    tag(c, 'capillary lumen', -100, -205, size=22); tag(c, 'GBM', -168, -48, size=22); tag(c, 'foot processes', 120, 30, size=20)
    if kd > 0.5:
        a = ease(clamp((kd - 0.5) * 2))
        hand_arrow(c, (-120, 160, -110, 110, -90, 70, -58, 40), th + 0.2, t, YEL, 7)
        c.saveLayerAlpha(None, int(255 * a)); tag(c, 'HUMP', -128, 196, '#FFFFFF', PS, 40); c.restore()
    c.restore()

def em_iga(c, k, t):
    td = cue('05', 'mesangial deposits'); kd = eout(prog(t, td - 0.2, td + 0.4))
    em_panel(c, 800, 760, 'i0', 'i1', IG, k, kd)
    if k < 0.95: return
    c.save(); c.translate(800, 760)
    tag(c, 'mesangial cell', 0, 40, size=22); tag(c, 'capillary loop', -110, -205, size=22)
    if kd > 0.5:
        a = ease(clamp((kd - 0.5) * 2))
        hand_arrow(c, (40, 180, 70, 150, 90, 120, 92, 92), td + 0.2, t, YEL, 7)
        hand_arrow(c, (-40, 180, -90, 150, -110, 60, -104, 10), td + 0.3, t, YEL, 7)
        c.saveLayerAlpha(None, int(255 * a)); tag(c, 'DEPOSITS', 0, 205, '#FFFFFF', IG, 36); c.restore()
    c.restore()

# ------------------------------------------------------------------ pages
def p1(c, t):
    title(c, 'PSGN', 450, 200, PS, cue('01', 'PSGN'), t)
    title(c, 'vs', 560, 70, N.INK, cue('01', 'PSGN') + 0.3, t)
    title(c, 'IgA NEPHROPATHY', 690, 112, IG, cue('01', 'IgA nephropathy'), t)
    tr = cue('01', 'turn the urine red')
    for i in range(2): beaker(c, 790 + i * 150, 960, BLOODY, 1.9, back(prog(t, tr + 0.15 * i, tr + 0.45 + 0.15 * i)))
    write(c, 'Red urine', 120, 930, 58, tr, t, 'nbl')
    write(c, [('after an ', N.INK), ('infection', RED)], 120, 1000, 52, cue('01', 'after an infection'), t)
    icon(c, ic_virus, 615, 985, back(prog(t, cue('01', 'infection'), cue('01', 'infection') + 0.4)), 0.7)
    N.stamp(c, 330, 1210, back(prog(t, cue('01', '60 seconds'), cue('01', '60 seconds') + 0.45)), 'UNDER', '60 SEC')

def p2(c, t):
    heading(c, '1', 'PSGN', PS, S0('02') - 0.1, t, 330)
    timeline(c, 520, ic_throat, '1-3 WEEKS', lambda c: face(c, kid=True), PS, cue('02', 'strep throat'), cue('02', 'one to three weeks'), cue('02', 'child'), t)
    write(c, [('child', PS)], 860, 630, 40, cue('02', 'child'), t, 'nbl')
    clue(c, ic_cola, [('Cola-colored ', N.INK), ('urine', PS)], 740, cue('02', 'cola-colored urine'), t, PS, 0.75)
    clue(c, lambda c: face(c, puffy=True), [('Puffy ', N.INK), ('eyes', PS)], 880, cue('02', 'puffy eyes'), t, PS, 0.8)
    clue(c, ic_bp, [('High ', N.INK), ('blood pressure', PS)], 1020, cue('02', 'high blood pressure'), t, PS, 0.8)
    chip(c, 300, 1180, 'C3', 'LOW', PS, cue('02', 'C3 is low'), t, up=False)
    chip(c, 760, 1180, 'ASO', 'HIGH', PS, cue('02', 'ASO titer'), t, up=True)

def p3(c, t):
    heading(c, '2', 'IgA NEPHROPATHY', IG, S0('03') - 0.1, t, 330, 104)
    timeline(c, 540, ic_virus, '1-3 DAYS', lambda c: face(c), IG, cue('03', 'after an infection'), cue('03', 'one to three days'), cue('03', 'young adult'), t)
    write(c, [('young adult', IG)], 730, 660, 40, cue('03', 'young adult'), t, 'nbl')
    tb = cue('03', 'keeps coming back')
    write(c, [('Red urine ', N.INK), ('keeps coming back', IG)], 120, 800, 54, cue('03', 'The red urine'), t)
    for i in range(3):
        beaker(c, 230 + i * 300, 940, BLOODY, 1.15, back(prog(t, tb + 0.25 * i, tb + 0.55 + 0.25 * i)))
        if i < 2: hand_arrow(c, (290 + i * 300, 930, 330 + i * 300, 880, 400 + i * 300, 880, 440 + i * 300, 925), tb + 0.25 * i + 0.2, t, IG, 5)
    write(c, [('episodic, recurrent', N.INK)], 120, 1060, 40, tb + 0.6, t, 'nb')
    chip(c, W / 2, 1180, 'C3', 'NORMAL', IG, cue('03', 'C3 is normal'), t)

def p4(c, t):
    title(c, 'IMMUNOFLUORESCENCE', 340, 100, NAVY, S0('04') - 0.1, t)
    tp, ti = cue('04', 'PSGN looks lumpy-bumpy'), cue('04', 'IgA nephropathy lights up')
    if_field(c, 285, 660, 215, 'psgn', back(prog(t, tp, tp + 0.5)), t)
    if_field(c, 795, 660, 215, 'iga', back(prog(t, ti, ti + 0.5)), t)
    kp = eout(prog(t, tp, tp + 0.3))
    if kp > 0: R.pill(c, 285, 925, 'PSGN', 40, PS, '#FFFFFF', 'anton', h=70)
    write(c, [('granular ', N.INK), ('IgG + C3', PS)], 90, 1020, 40, cue('04', 'granular'), t, 'nbl')
    write(c, [('"lumpy-bumpy"', N.INK)], 90, 1075, 36, cue('04', 'lumpy-bumpy'), t, 'nb')
    write(c, [('starry sky', PS)], 90, 1125, 36, cue('04', 'starry sky'), t, 'nb')
    ki = eout(prog(t, ti, ti + 0.3))
    if ki > 0: R.pill(c, 795, 925, 'IgA', 40, IG, '#FFFFFF', 'anton', h=70)
    write(c, [('mesangial ', N.INK), ('IgA', IG)], 610, 1020, 40, cue('04', 'mesangium'), t, 'nbl')
    write(c, [('lights up the stalks', N.INK)], 610, 1075, 36, cue('04', 'mesangium') + 0.3, t, 'nb')

def p5(c, t):
    title(c, 'ELECTRON MICROSCOPY', 340, 96, NAVY, S0('05') - 0.1, t)
    em_psgn(c, back(prog(t, cue('05', 'PSGN'), cue('05', 'PSGN') + 0.45)), t)
    em_iga(c, back(prog(t, cue('05', 'IgA'), cue('05', 'IgA') + 0.45)), t)
    write(c, [('Subepithelial ', PS), ('humps', N.INK)], 70, 1080, 42, cue('05', 'subepithelial humps'), t, 'nbl')
    write(c, [('Mesangial ', IG), ('deposits', N.INK)], 600, 1080, 42, cue('05', 'mesangial deposits'), t, 'nbl')

def p6(c, t):
    title(c, 'THE SPLIT', 360, 150, NAVY, S0('06') - 0.1, t)
    ti = S0('06')
    k = eout(prog(t, ti, ti + 0.5))
    y = 640
    if k > 0:
        c.drawLine(130, y, 130 + 860 * k, y, paint(hexc(OUT), 'stroke', 6))
        icon(c, ic_virus, 130, y, k, 0.55)
        text(c, 'infection', 130, y + 90, 30, hexc(OUT, k), 'nb', 'center')
    tdw, tdd = cue('06', 'weeks after the infection'), cue('06', 'days after')
    for xx, lab, col, tt, c3, low, tc3, tit, nm in ((850, '1-3 WEEKS', PS, tdw, 'C3 LOW', True, cue('06', 'C3 is low'), cue('06', 'its PSGN'), 'PSGN'),
                                                     (350, '1-3 DAYS', IG, tdd, 'C3 NORMAL', False, cue('06', 'C3 is normal'), cue('06', 'its IgA'), 'IgA')):
        kf = back(prog(t, tt, tt + 0.4))
        if kf > 0:
            c.save(); c.translate(xx, y); c.scale(kf, kf)
            c.drawLine(0, 0, 0, -90, paint(hexc(col), 'stroke', 6)); c.drawCircle(0, 0, 12, paint(hexc(col)))
            R.pill(c, 0, -120, lab, 36, col, '#FFFFFF', 'anton', h=64); c.restore()
        kc = back(prog(t, tc3, tc3 + 0.4))
        if kc > 0:
            c.save(); c.translate(xx, 800); c.scale(kc, kc)
            R.pill(c, 0, 0, c3, 40, '#FFFFFF', col, 'anton', h=76)
            c.drawRoundRect(skia.Rect.MakeLTRB(-130, -38, 130, 38), 38, 38, paint(hexc(col), 'stroke', 5)); c.restore()
        kn = back(prog(t, tit, tit + 0.4))
        if kn > 0:
            c.save(); c.translate(xx, 960); c.scale(kn, kn); R.pill(c, 0, 0, nm, 64, col, '#FFFFFF', 'anton', h=110); c.restore()
    tc = cue('06', 'split')
    if t >= tc:
        k = back(prog(t, tc, tc + 0.35))
        c.save(); c.translate(W / 2, 1180); c.scale(k, k); c.rotate(-4)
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
        text(c, 'How the vignettes ask', 0, 360, 54, hexc(INK), 'nbl', 'center')
        text(c, 'about PSGN vs IgA', 0, 422, 54, hexc(INK), 'nbl', 'center')
        text(c, 'how to tell them apart + a practice question', 0, 472, 30, hexc(INK, 0.7), 'nb', 'center')
        c.restore()
    R.pop(c, W / 2, 800, k, card)

FN = {'p1': p1, 'p2': p2, 'p3': p3, 'p4': p4, 'p5': p5, 'p6': p6, 'end': end}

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
        for ts in sys.argv[2:]: skia.Image.fromarray(frame(float(ts)), colorType=skia.kRGBA_8888_ColorType).save(f'e3_{ts}.png')
    elif sys.argv[1] == 'part':
        k, n = int(sys.argv[2]), int(sys.argv[3]); NF = int(DUR * FPS)
        render_range(NF * k // n, NF * (k + 1) // n, f'e3_part{k}.mp4')
    else: print('DUR', DUR)
