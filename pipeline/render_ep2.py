"""DDx Split ep2 - 'how the vignettes ask' in the notebook layout (helpers from render_notes)."""
import os, sys, json, math, subprocess, skia
import render_notes as N
M, R, V = N.M, N.R, N.V
from render_light import hexc, clamp, prog, ease, eout, back, lerp, paint, text, drop

W, H, FPS = 1080, 1920, 30
D = json.load(open(os.environ.get('EP2_TIMING', 'timing_ep2.json')))
M.WORDS = D['words']; M.SECS = {s['sec']: s for s in D['secs']}; M.CHUNKS = M.make_chunks()
cue, S0, S1 = M.cue, M.S0, M.S1
T_END = S1('06') + 1.0; DUR = round(T_END + 2.6, 2)
M.T_END = N.T_END = T_END; M.DUR = N.DUR = DUR
NAVY, RED, INK, TEAL, CORAL, PP, YEL = N.NAVY, N.RED, N.INK, N.TEAL, N.CORAL, N.PP, N.YEL
OUT = '#2B2B33'; OL = lambda w=5: paint(hexc(OUT), 'stroke', w)
write, title, heading, hand_arrow, beaker, underline = N.write, N.title, N.heading, N.hand_arrow, N.beaker, N.underline
PAGES = [('p1', 0.0, S0('02') - 0.3), ('p2', S0('02') - 0.3, S0('03') - 0.3), ('p3', S0('03') - 0.3, S0('04') - 0.3),
         ('p4', S0('04') - 0.3, S0('05') - 0.3), ('p5', S0('05') - 0.3, S0('06') - 0.3), ('p6', S0('06') - 0.3, T_END), ('end', T_END, DUR + 1)]
XF = 0.4

# ------------------------------------------------------------------ icons (drawn around 0,0, ~120 px)
def ic_lungs(c):
    for sx in (-1, 1):
        p = skia.Path(); p.moveTo(sx * 8, -30); p.cubicTo(sx * 60, -50, sx * 62, 40, sx * 50, 52); p.cubicTo(sx * 30, 60, sx * 10, 50, sx * 8, 20); p.close()
        c.drawPath(p, paint(hexc('#F59AA0'))); c.drawPath(p, OL())
    c.drawLine(0, -58, 0, -24, OL(8)); c.drawLine(0, -26, -14, -12, OL(6)); c.drawLine(0, -26, 14, -12, OL(6))
    c.drawCircle(-30, 14, 11, paint(hexc('#3A3340')))                 # the tumour
    # cigarette
    c.save(); c.translate(52, 58); c.rotate(-20)
    c.drawRoundRect(skia.Rect.MakeLTRB(-38, -8, 30, 8), 4, 4, paint(hexc('#FFFFFF'))); c.drawRect(skia.Rect.MakeLTRB(-38, -8, -18, 8), paint(hexc('#E8A050')))
    c.drawRoundRect(skia.Rect.MakeLTRB(-38, -8, 30, 8), 4, 4, OL(4)); c.drawCircle(32, 0, 6, paint(hexc('#F05A28')))
    c.restore()

def ic_bottle(c, label, col='#E8873A'):
    c.drawRoundRect(skia.Rect.MakeLTRB(-40, -36, 40, 60), 14, 14, paint(hexc(col))); c.drawRoundRect(skia.Rect.MakeLTRB(-40, -36, 40, 60), 14, 14, OL())
    c.drawRoundRect(skia.Rect.MakeLTRB(-46, -62, 46, -36), 8, 8, paint(hexc('#FFFFFF'))); c.drawRoundRect(skia.Rect.MakeLTRB(-46, -62, 46, -36), 8, 8, OL())
    c.drawRect(skia.Rect.MakeLTRB(-40, -12, 40, 38), paint(hexc('#FFFFFF')))
    text(c, label, 0, 24, 30 if len(label) > 3 else 36, hexc(OUT), 'nbl', 'center')

def ic_head_bandage(c):
    c.drawCircle(0, 6, 54, paint(hexc(N.SKIN))); c.drawCircle(0, 6, 54, OL())
    band = skia.Path(); band.moveTo(-56, -14); band.cubicTo(-20, -34, 20, -34, 56, -14); band.lineTo(52, 4); band.cubicTo(20, -14, -20, -14, -52, 4); band.close()
    c.drawPath(band, paint(hexc('#FFFFFF'))); c.drawPath(band, OL(4))
    c.drawRect(skia.Rect.MakeLTRB(14, -28, 30, -10), paint(hexc(RED)))
    for ex in (-18, 18): c.drawLine(ex - 8, 18, ex + 8, 26, OL(4)); c.drawLine(ex - 8, 26, ex + 8, 18, OL(4))   # dazed x-eyes
    p = skia.Path(); p.moveTo(-12, 44); p.quadTo(0, 36, 12, 44); c.drawPath(p, OL(4))

def ic_bone(c):
    c.save(); c.rotate(-30)
    c.drawRoundRect(skia.Rect.MakeLTRB(-46, -12, 46, 12), 10, 10, paint(hexc('#FFFDF5')))
    for x in (-46, 46):
        for y in (-14, 14): c.drawCircle(x, y, 16, paint(hexc('#FFFDF5')))
    for x in (-46, 46):
        for y in (-14, 14): c.drawCircle(x, y, 16, OL(4))
    c.drawRoundRect(skia.Rect.MakeLTRB(-46, -12, 46, 12), 10, 10, paint(hexc('#FFFDF5')))
    c.drawLine(-40, -12, 40, -12, OL(4)); c.drawLine(-40, 12, 40, 12, OL(4))
    c.restore()
    c.drawCircle(38, -44, 26, paint(hexc(CORAL))); text(c, 'Ca', 38, -34, 28, hexc('#FFFFFF'), 'nbl', 'center')
    N.R.arrow_up(c, 78, -44, 30, hexc(CORAL))

def ic_brain(c):
    p = skia.Path(); pts = [(-52, 0), (-46, -34), (-14, -50), (20, -50), (50, -32), (56, 2), (36, 26), (-36, 26)]
    p.moveTo(*pts[0])
    for i in range(1, len(pts) + 1):
        a, b = pts[i - 1], pts[i % len(pts)]; p.quadTo((a[0] + b[0]) / 2 * 1.18, (a[1] + b[1]) / 2 * 1.18, *b)
    c.drawPath(p, paint(hexc('#F7B4C2'))); c.drawPath(p, OL())
    for q in (((-30, -20), (-10, -6)), ((6, -34), (16, -12)), ((24, -6), (40, 4))):
        c.drawLine(*q[0], *q[1], OL(4))
    c.drawLine(0, 28, 0, 54, OL(6)); c.drawCircle(0, 58, 10, paint(hexc('#F7B4C2'))); c.drawCircle(0, 58, 10, OL(4))   # pituitary
    for k in range(-2, 3): c.drawLine(18 + k * 9, 46, 24 + k * 9, 62, paint(hexc(RED), 'stroke', 4))                # stitches
    c.drawLine(10, 54, 54, 54, paint(hexc(RED), 'stroke', 3))

def ic_clipboard(c):
    c.drawRoundRect(skia.Rect.MakeLTRB(-44, -52, 44, 60), 10, 10, paint(hexc('#D9A866'))); c.drawRoundRect(skia.Rect.MakeLTRB(-44, -52, 44, 60), 10, 10, OL())
    c.drawRect(skia.Rect.MakeLTRB(-34, -38, 34, 50), paint(hexc('#FFFFFF')))
    c.drawRoundRect(skia.Rect.MakeLTRB(-18, -62, 18, -42), 6, 6, paint(hexc('#8A96A8'))); c.drawRoundRect(skia.Rect.MakeLTRB(-18, -62, 18, -42), 6, 6, OL(4))
    text(c, 'PSYCH', 0, -10, 18, hexc(PP), 'nbl', 'center'); text(c, 'Hx', 0, 16, 22, hexc(PP), 'nbl', 'center')
    for y in (30, 40): c.drawLine(-24, y, 24, y, paint(hexc('#B0B8C6'), 'stroke', 3))

def ic_no_water(c):
    g = skia.Path(); g.moveTo(-34, -46); g.lineTo(34, -46); g.lineTo(26, 50); g.lineTo(-26, 50); g.close()
    c.save(); c.clipPath(g, doAntiAlias=True); c.drawRect(skia.Rect.MakeLTRB(-40, 0, 40, 52), paint(hexc('#7CC4F2'))); c.restore()
    c.drawPath(g, OL()); c.drawLine(-50, 50, 50, -50, paint(hexc(RED), 'stroke', 9))

def ic_sheet(c):
    c.save(); c.rotate(-6)
    c.drawRoundRect(skia.Rect.MakeLTRB(-150, -190, 150, 190), 14, 14, paint(hexc('#000000', 0.08), blur=12))
    c.drawRoundRect(skia.Rect.MakeLTRB(-150, -190, 150, 190), 14, 14, paint(hexc('#FFFFFF'))); c.drawRoundRect(skia.Rect.MakeLTRB(-150, -190, 150, 190), 14, 14, OL(4))
    text(c, 'Q.17', -120, -140, 30, hexc(NAVY), 'anton')
    for i, (w, hl) in enumerate(((240, 0), (210, 0), (230, 1), (180, 0), (240, 0), (200, 1), (150, 0))):
        y = -90 + i * 38
        if hl: c.drawRect(skia.Rect.MakeLTRB(-122, y - 12, -122 + w, y + 12), paint(hexc(YEL, 0.55)))
        c.drawLine(-120, y, -120 + w, y, paint(hexc('#9AA5B8'), 'stroke', 8))
    c.restore()
    # magnifier
    c.drawCircle(110, 70, 62, paint(hexc('#CFE8F7', 0.55))); c.drawCircle(110, 70, 62, OL(9))
    c.drawLine(156, 116, 210, 170, paint(hexc(OUT), 'stroke', 20))

def icon(c, fn, x, y, k, s=1.0):
    if k <= 0: return
    c.save(); c.translate(x, y); c.scale(s * k, s * k); c.saveLayerAlpha(None, int(255 * clamp(k))); fn(c); c.restore(); c.restore()

def clue(c, fn, segs, y, t0, t, col, s=1.0):
    icon(c, fn, 190, y, back(prog(t, t0 - 0.1, t0 + 0.35)), s)
    write(c, segs, 300, y + 18, 54, t0, t)

def verdict(c, x, y, l1, l2, col, t0, t, rot=-6, size=84):
    k = back(prog(t, t0, t0 + 0.4))
    if k <= 0: return
    f = N.font('anton', size); w = max(f.measureText(l2), 200) + 80
    c.save(); c.translate(x, y); c.scale(k, k); c.rotate(rot); c.saveLayerAlpha(None, int(255 * clamp(k)))
    r = skia.Rect.MakeLTRB(-w / 2, -size * 0.95, w / 2, size * 0.95)
    c.drawRoundRect(r, 22, 22, paint(hexc(col))); r2 = skia.Rect.MakeLTRB(-w / 2 + 12, -size * 0.95 + 12, w / 2 - 12, size * 0.95 - 12)
    c.drawRoundRect(r2, 16, 16, paint(hexc('#FFFFFF', 0.9), 'stroke', 4))
    text(c, l1, 0, -size * 0.32, 30, hexc('#FFFFFF'), 'nbl', 'center', spacing=5)
    text(c, l2, 0, size * 0.62, size, hexc('#FFFFFF'), 'anton', 'center')
    c.restore(); c.restore()

# ------------------------------------------------------------------ pages
def p1(c, t):
    kp = back(prog(t, 0.1, 0.5))
    if kp > 0:
        c.save(); c.translate(W / 2, 300); c.scale(kp, kp); N.R.pill(c, 0, 0, 'EPISODE 2', 34, RED, '#FFFFFF', 'anton', h=64); c.restore()
    title(c, 'HOW THE EXAM', 470, 140, NAVY, 0.3, t)
    title(c, 'ASKS IT', 620, 150, NAVY, 0.6, t)
    for i, (w, col, x, sz) in enumerate((('SIADH', TEAL, 230, 44), ('DI', CORAL, 450, 44), ('PRIMARY POLYDIPSIA', PP, 760, 30))):
        k = back(prog(t, cue('01', w), cue('01', w) + 0.4))
        if k > 0: c.save(); c.translate(x, 740); c.scale(k, k); N.R.pill(c, 0, 0, w, sz, col, '#FFFFFF', 'anton', h=78); c.restore()
    icon(c, ic_sheet, W / 2 - 40, 1060, back(prog(t, 1.0, 1.5)), 0.82)

def p2(c, t):
    heading(c, '1', 'SIADH', TEAL, S0('02') - 0.1, t, 340)
    write(c, [('In the stem:', INK)], 110, 450, 44, S0('02'), t, 'nb')
    clue(c, ic_lungs, [('Smoker + ', INK), ('small cell lung ca', TEAL)], 600, cue('02', 'smoker'), t, TEAL)
    clue(c, lambda c: ic_bottle(c, 'SSRI'), [('New ', INK), ('SSRI', TEAL)], 770, cue('02', 'SSRI'), t, TEAL, 0.9)
    clue(c, ic_head_bandage, [('Head ', INK), ('injury', TEAL)], 940, cue('02', 'head injury'), t, TEAL, 0.9)
    tn = cue('02', 'sodium is low')
    write(c, [('+ Serum Na ', INK), ('LOW', TEAL)], 120, 1130, 58, tn, t, 'nbl')
    if t > tn + 0.3: N.R.arrow_up(c, 655, 1112, 50, hexc(TEAL), True)
    verdict(c, 830, 1170, "THAT'S", 'SIADH', TEAL, cue('02', 'thats SIADH'), t)

def p3(c, t):
    heading(c, '2', 'DI', CORAL, S0('03') - 0.1, t, 340)
    write(c, [('In the stem:', INK)], 110, 450, 44, S0('03'), t, 'nb')
    clue(c, lambda c: ic_bottle(c, 'Li', '#8FB3E8'), [('On ', INK), ('lithium', CORAL)], 600, cue('03', 'lithium'), t, CORAL, 0.9)
    clue(c, ic_bone, [('High ', INK), ('calcium', CORAL)], 770, cue('03', 'high calcium'), t, CORAL, 0.9)
    clue(c, ic_brain, [('Pituitary ', INK), ('surgery', CORAL)], 940, cue('03', 'pituitary surgery'), t, CORAL, 0.95)
    tl = cue('03', 'litres')
    write(c, [('+ Litres of ', INK), ('dilute urine', CORAL)], 120, 1110, 54, tl, t, 'nbl')
    for i in range(3): beaker(c, 170 + i * 90, 1210, N.PALE_URINE, 0.9, back(prog(t, tl + 0.15 * i, tl + 0.4 + 0.15 * i)))
    verdict(c, 820, 1210, "THAT'S", 'DI', CORAL, cue('03', 'thats DI'), t)

def p4(c, t):
    heading(c, '3', 'PRIMARY', PP, S0('04') - 0.1, t, 330); heading(c, '', 'POLYDIPSIA', PP, S0('04') + 0.05, t, 450)
    clue(c, ic_clipboard, [('Psychiatric ', INK), ('history', PP)], 620, cue('04', 'psychiatric history'), t, PP, 0.95)
    write(c, [('(e.g. schizophrenia)', INK)], 300, 682, 40, cue('04', 'schizophrenia'), t, 'nb')
    tc = cue('04', 'cant stop')
    write(c, [("Can't stop ", INK), ('drinking water', PP)], 300, 790, 54, tc, t)
    N.drinker(c, 300, 920, 0.8, t, tc)
    verdict(c, 780, 1220, "THAT'S", 'POLYDIPSIA', PP, cue('04', 'Thats primary polydipsia'), t, size=76)

def node(c, x, y, w, h, segs, col, t0, t, fill='#FFFFFF', size=40, face='nbl'):
    k = back(prog(t, t0, t0 + 0.35))
    if k <= 0: return
    c.save(); c.translate(x, y); c.scale(k, k); c.saveLayerAlpha(None, int(255 * clamp(k)))
    r = skia.Rect.MakeLTRB(-w / 2, -h / 2, w / 2, h / 2)
    c.drawRoundRect(r, 18, 18, paint(hexc('#000000', 0.07), blur=8)); c.drawRoundRect(r, 18, 18, paint(hexc(fill))); c.drawRoundRect(r, 18, 18, paint(hexc(col), 'stroke', 5))
    f = N.font(face, size); tw_ = sum(f.measureText(s) for s, _ in segs); xx = -tw_ / 2
    for s, cc in segs: c.drawString(s, xx, size * 0.36, f, paint(hexc(cc))); xx += f.measureText(s)
    c.restore(); c.restore()

def p5(c, t):
    title(c, 'DI OR POLYDIPSIA?', 350, 112, NAVY, S0('05') - 0.1, t)
    tw_ = cue('05', 'water deprivation test')
    icon(c, ic_no_water, 190, 520, back(prog(t, tw_, tw_ + 0.4)), 0.8)
    node(c, 610, 520, 620, 110, [('Water deprivation test', NAVY)], NAVY, tw_, t, size=44)
    tpp, tdi = cue('05', 'concentrates'), cue('05', 'stays dilute')
    hand_arrow(c, (470, 580, 400, 640, 290, 650, 270, 700), tpp - 0.1, t)
    node(c, 270, 760, 400, 92, [('Urine ', INK), ('concentrates', PP)], PP, tpp, t, size=36)
    node(c, 270, 880, 420, 84, [('PRIMARY POLYDIPSIA', '#FFFFFF')], PP, tpp + 0.35, t, fill=PP, size=34, face='anton')
    hand_arrow(c, (750, 580, 820, 640, 830, 650, 810, 700), tdi - 0.1, t)
    node(c, 810, 760, 380, 92, [('Stays ', INK), ('dilute', CORAL)], CORAL, tdi, t, size=36)
    node(c, 810, 870, 160, 80, [('DI', '#FFFFFF')], CORAL, tdi + 0.35, t, fill=CORAL, size=46, face='anton')
    td = cue('05', 'give desmopressin')
    hand_arrow(c, (810, 915, 830, 950, 820, 960, 810, 985), td - 0.1, t)
    node(c, 760, 1030, 500, 84, [('+ desmopressin', NAVY)], NAVY, td, t, size=40)
    tc, tn = cue('05', 'its central'), cue('05', 'nephrogenic')
    hand_arrow(c, (640, 1075, 600, 1110, 470, 1120, 400, 1150), tc - 0.3, t)
    node(c, 330, 1190, 470, 84, [('concentrates = ', INK), ('CENTRAL', TEAL)], TEAL, tc, t, size=34)
    hand_arrow(c, (860, 1075, 880, 1110, 870, 1120, 850, 1150), tn - 0.4, t)
    node(c, 820, 1190, 440, 84, [('no change = ', INK), ('NEPHRO', CORAL)], CORAL, tn, t, size=34)

def p6(c, t):
    kp = back(prog(t, S0('06') - 0.1, S0('06') + 0.3))
    if kp > 0: c.save(); c.translate(W / 2, 300); c.scale(kp, kp); N.R.pill(c, 0, 0, 'YOUR TURN', 52, YEL, NAVY, 'anton', h=96); c.restore()
    k = eout(prog(t, S0('06'), S0('06') + 0.4))
    if k > 0:
        c.saveLayerAlpha(None, int(255 * k))
        r = skia.Rect.MakeLTRB(90, 390, 990, 860)
        c.drawRoundRect(r, 24, 24, paint(hexc('#000000', 0.08), blur=12)); c.drawRoundRect(r, 24, 24, paint(hexc('#FFFFFF'))); c.drawRoundRect(r, 24, 24, OL(4))
        text(c, 'CASE', 140, 450, 30, hexc(RED), 'anton', spacing=5); c.restore()
    rows = [(cue('06', 'lithium'), 'Lithium', 'for years', NAVY), (cue('06', 'five litres'), 'Urine output', '5 L / day', N.R.WATER),
            (cue('06', 'after water deprivation'), 'After water deprivation', 'dilute', CORAL), (cue('06', 'after desmopressin'), 'After desmopressin', 'dilute', CORAL)]
    y = 530
    for tt, a, b, col in rows:
        rk = eout(prog(t, tt - 0.05, tt + 0.3))
        if rk > 0:
            c.saveLayerAlpha(None, int(255 * rk))
            text(c, a, 140 + (1 - rk) * 20, y, 40, hexc(INK), 'nb'); text(c, b, 940, y, 42, hexc(col), 'nbl', 'right')
            c.drawLine(140, y + 30, 940, y + 30, paint(hexc(INK, 0.1), 'stroke', 2, cap=False)); c.restore()
        y += 84
    tq = cue('06', 'Which one')
    opts = [('SIADH', TEAL), ('CENTRAL DI', TEAL), ('NEPHROGENIC DI', CORAL), ('PRIMARY POLYDIPSIA', PP)]
    for i, (s_, col) in enumerate(opts):
        k = back(prog(t, tq + i * 0.1, tq + 0.35 + i * 0.1))
        if k <= 0: continue
        x = 300 + (i % 2) * 480; yy = 960 + (i // 2) * 120
        c.save(); c.translate(x, yy); c.scale(k, k)
        r = skia.Rect.MakeLTRB(-220, -48, 220, 48)
        c.drawRoundRect(r, 48, 48, paint(hexc('#FFFFFF'))); c.drawRoundRect(r, 48, 48, paint(hexc(col), 'stroke', 5))
        text(c, f'{"ABCD"[i]}', -180, 14, 38, hexc(col), 'anton')
        text(c, s_, 20, 14, 36 if i < 3 else 30, hexc(INK), 'anton', 'center'); c.restore()
    ta = cue('06', 'Comment your answer')
    ak = eout(prog(t, ta, ta + 0.35))
    if ak > 0:
        text(c, 'Comment your answer', W / 2, 1250, 52, hexc(RED, ak), 'nbl', 'center')
        N.R.arrow_up(c, W / 2, 1320, 46, hexc(RED, ak), True)

def end(c, t):
    k = back(prog(t, T_END, T_END + 0.45))
    def card():
        c.drawImageRect(M.ICON, skia.Rect.MakeXYWH(-170, -360, 340, 340), M.SAMP)
        text(c, 'DDx Split', 0, 100, 110, hexc(NAVY), 'anton', 'center', spacing=2)
        text(c, 'Look-alike diagnoses, split.', 0, 165, 40, hexc(INK, 0.7), 'nb', 'center')
        c.save(); c.rotate(-2)
        c.drawRoundRect(skia.Rect.MakeLTRB(-400, 230, 400, 420), 26, 26, paint(hexc('#FFF7C8')))
        c.drawRoundRect(skia.Rect.MakeLTRB(-400, 230, 400, 420), 26, 26, paint(hexc(YEL), 'stroke', 5))
        text(c, 'ANSWER IN THE COMMENTS', 0, 300, 34, hexc(RED), 'anton', 'center', spacing=4)
        text(c, 'Follow for the next split', 0, 375, 52, hexc(INK), 'nbl', 'center')
        c.restore()
    N.R.pop(c, W / 2, 800, k, card)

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
        for ts in sys.argv[2:]: skia.Image.fromarray(frame(float(ts)), colorType=skia.kRGBA_8888_ColorType).save(f'e2_{ts}.png')
    elif sys.argv[1] == 'part':
        k, n = int(sys.argv[2]), int(sys.argv[3]); NF = int(DUR * FPS)
        render_range(NF * k // n, NF * (k + 1) // n, f'e2_part{k}.mp4')
    else: print('DUR', DUR)
