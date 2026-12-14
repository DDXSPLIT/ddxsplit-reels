"""DDx Split Short - 'notebook page' alternative layout. Same voice/timing/captions as render_v3 (short mode)."""
import os, sys, math, subprocess, skia
os.environ['DDX_SHORT'] = '1'
import render_v3 as M
import render_light as R
import render_v2 as V
from render_light import hexc, clamp, prog, ease, eout, back, lerp, paint, text, gate, adh_badge, drop

W, H, FPS = 1080, 1920, 30
for k, f in (('anton', 'Anton.ttf'), ('nxb', 'Nunito-XB.ttf'), ('nbl', 'Nunito-Black.ttf'), ('nb', 'Nunito-Bold.ttf')):
    R.TF[k] = skia.Typeface.MakeFromFile('fonts/' + f)
font = R.font
PAPERC, LINE, MARGIN = '#F6F0DA', '#BFC9D6', '#E3A3A3'
NAVY, RED, INK = '#22397A', '#B8332F', '#1E1E24'
TEAL, CORAL, PP, YEL = R.TEAL, R.CORAL, '#5B57D1', R.YEL
cue, S0, S1 = M.cue, M.S0, M.S1
DUR, T_END = M.DUR, M.T_END
T_MIRROR = cue('06', 'Heres a trick') - 0.3
PAGES = [('p1', 0.0, S0('02') - 0.3), ('p2', S0('02') - 0.3, S0('03') - 0.3), ('p3', S0('03') - 0.3, S0('04') - 0.3),
         ('p4', S0('04') - 0.3, S0('05') - 0.3), ('p5', S0('05') - 0.3, S0('06') - 0.3), ('p6', S0('06') - 0.3, T_MIRROR),
         ('p7', T_MIRROR, T_END), ('end', T_END, DUR + 1)]
XF = 0.4

# ------------------------------------------------------------------ paper + chrome
def paper(c):
    c.clear(hexc(PAPERC))
    for y in range(250, H, 66):
        c.drawLine(0, y, W, y, paint(hexc(LINE, 0.55), 'stroke', 2, cap=False))
    c.drawLine(92, 0, 92, H, paint(hexc(MARGIN, 0.7), 'stroke', 3, cap=False))
    # soft vignette
    sh = skia.GradientShader.MakeRadial(skia.Point(W / 2, H / 2), 1150, [skia.Color4f(0, 0, 0, 0).toColor(), skia.Color(90, 70, 30, 46)], [0.55, 1.0])
    c.drawRect(skia.Rect.MakeWH(W, H), skia.Paint(Shader=sh))

def chrome(c, t):
    c.drawImageRect(M.ICON, skia.Rect.MakeXYWH(40, 74, 76, 76), M.SAMP)
    text(c, 'DDx SPLIT', 132, 132, 50, hexc(NAVY), 'anton', spacing=2)
    el = min(t, T_END); cx, cy = 838, 112
    c.drawRoundRect(skia.Rect.MakeLTRB(796, 74, 1040, 150), 38, 38, paint(hexc(NAVY)))
    c.drawCircle(cx, cy, 21, paint(hexc('#FFFFFF'), 'stroke', 4))
    c.drawRect(skia.Rect.MakeLTRB(cx - 6, cy - 33, cx + 6, cy - 27), paint(hexc('#FFFFFF')))
    ang = el / 60 * 2 * math.pi
    c.drawLine(cx, cy, cx + 15 * math.sin(ang), cy - 15 * math.cos(ang), paint(hexc(YEL), 'stroke', 4))
    text(c, f'0:{int(el):02d}', 1012, 128, 42, hexc('#FFFFFF'), 'mono', 'right')
    c.drawRoundRect(skia.Rect.MakeLTRB(40, 178, 1040, 186), 4, 4, paint(hexc(NAVY, 0.12)))
    c.drawRoundRect(skia.Rect.MakeLTRB(40, 178, 40 + 1000 * clamp(t / DUR), 186), 4, 4, paint(hexc(YEL)))

# ------------------------------------------------------------------ building blocks
def title(c, s, y, size, col, t0, t, face='anton'):
    k = back(prog(t, t0, t0 + 0.45))
    if k <= 0: return
    c.save(); c.translate(W / 2, y - size * 0.35); c.scale(lerp(0.85, 1, k), lerp(0.85, 1, k)); c.translate(-W / 2, -(y - size * 0.35))
    c.saveLayerAlpha(None, int(255 * clamp(k)))
    text(c, s, W / 2 + 4, y + 5, size, hexc('#000000', 0.10), face, 'center')
    text(c, s, W / 2, y, size, hexc(col), face, 'center'); c.restore(); c.restore()

def write(c, segs, x, y, size, t0, t, face='nxb', dur=None):
    """handwriting-style reveal (left-to-right wipe). segs: [(text, colour)] or str"""
    if isinstance(segs, str): segs = [(segs, INK)]
    f = font(face, size); wtot = sum(f.measureText(s) for s, _ in segs)
    dur = dur or clamp(0.12 + wtot / 2600, 0.2, 0.6)
    k = eout(prog(t, t0, t0 + dur))
    if k <= 0: return wtot
    c.save(); c.clipRect(skia.Rect.MakeLTRB(x - 10, y - size * 1.2, x + wtot * k + 6, y + size * 0.5))
    xx = x
    for s, col in segs: c.drawString(s, xx, y, f, paint(hexc(col))); xx += f.measureText(s)
    c.restore(); return wtot

def underline(c, x0, x1, y, col, t0, t, w=8):
    k = eout(prog(t, t0, t0 + 0.35))
    if k <= 0: return
    p = skia.Path(); p.moveTo(x0, y); p.cubicTo(x0 + (x1 - x0) * 0.3, y + 6, x0 + (x1 - x0) * 0.7, y - 6, x1, y + 2)
    pm = skia.PathMeasure(p, False); out = skia.Path(); pm.getSegment(0, pm.getLength() * k, out, True)
    c.drawPath(out, paint(hexc(col, 0.85), 'stroke', w))

def hand_arrow(c, pts, t0, t, col=INK, w=6):
    """curved hand-drawn arrow drawn progressively. pts = (x0,y0, cx1,cy1, cx2,cy2, x1,y1)"""
    k = eout(prog(t, t0, t0 + 0.45))
    if k <= 0: return
    p = skia.Path(); p.moveTo(pts[0], pts[1]); p.cubicTo(*pts[2:])
    pm = skia.PathMeasure(p, False); L = pm.getLength(); out = skia.Path(); pm.getSegment(0, L * k, out, True)
    c.drawPath(out, paint(hexc(col), 'stroke', w))
    if k > 0.9:
        pos, tan = pm.getPosTan(L)
        a = math.atan2(tan.y(), tan.x()); s = 26
        for da in (2.6, -2.6):
            c.drawLine(pos.x(), pos.y(), pos.x() + s * math.cos(a + da), pos.y() + s * math.sin(a + da), paint(hexc(col), 'stroke', w))

def beaker(c, x, y, liquid, s=1.0, k=1.0):
    if k <= 0: return
    c.save(); c.translate(x, y); c.scale(s * k, s * k)
    c.saveLayerAlpha(None, int(255 * clamp(k)))
    c.drawRoundRect(skia.Rect.MakeLTRB(-34, -36, 34, 44), 10, 10, paint(hexc('#FFFFFF', 0.85)))
    c.drawRoundRect(skia.Rect.MakeLTRB(-30, 0, 30, 40), 8, 8, paint(hexc(liquid)))
    c.drawRoundRect(skia.Rect.MakeLTRB(-34, -36, 34, 44), 10, 10, paint(hexc('#8A96A8'), 'stroke', 4))
    c.drawLine(-38, -36, 38, -36, paint(hexc('#8A96A8'), 'stroke', 5))
    c.drawLine(-20, -26, -20, 30, paint(hexc('#FFFFFF', 0.7), 'stroke', 5))
    c.restore(); c.restore()

DARK_URINE, PALE_URINE = '#E3A21A', '#F6EBA6'

def fact(c, x, y, segs, t0, t, col, cup=None):
    k = eout(prog(t, t0, t0 + 0.25))
    if k <= 0: return
    c.drawCircle(x + 12, y - 16, 10 * k, paint(hexc(col)))
    write(c, segs, x + 40, y, 46, t0, t)
    if cup: beaker(c, cup[0], y - 22, cup[1], 0.85, back(prog(t, t0 + 0.1, t0 + 0.45)))

LT, LB, LW, LS = 600, 1130, 560, 0.76     # visible slice of the lane (local coords), width, scale
def mini_lane(c, idx, col, t, x, ytop, s=LS, open_amt=1.0, adh='on', tapped=False):
    c.save(); c.translate(x, ytop - LT * s); c.scale(s, s)
    rr = skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(0, LT, LW, LB), 26, 26)
    c.drawRRect(rr, paint(hexc('#14213A', 0.12), blur=14))
    c.save(); c.clipRRect(rr, True)
    cx = V.lane(c, 0, LW, col, t, t, open_amt, idx, False, label=False)
    c.restore(); c.drawRRect(rr, paint(hexc(col), 'stroke', 4))
    c.save(); c.clipRRect(rr, True)
    bx, by = LW - 42, (R.CEL1 + R.VES1) / 2
    if adh == 'on': adh_badge(c, bx, by, col, glow=0.6 + 0.4 * math.sin(t * 6), s=0.9)
    elif adh == 'off': adh_badge(c, bx, by, col, off=1.0, s=0.9)
    elif adh == 'grey':
        c.saveLayerAlpha(None, 110); adh_badge(c, bx, by, '#9AA5B8', s=0.9); c.restore()
    if tapped: V.tap(c, 150, 930, 1.6)
    gate(c, cx, open_amt, 1.25)
    c.restore(); c.restore()

def heading(c, num, name, col, t0, t, y=330, size=118):
    k = back(prog(t, t0, t0 + 0.45))
    if k <= 0: return
    f = font('anton', size); s = f'{num}- {name}' if num else name
    w = f.measureText(s)
    c.save(); c.translate(W / 2, y - size * 0.35); c.scale(lerp(0.85, 1, k), lerp(0.85, 1, k)); c.translate(-W / 2, -(y - size * 0.35))
    c.saveLayerAlpha(None, int(255 * clamp(k)))
    c.drawString(s, W / 2 - w / 2 + 4, y + 5, f, paint(hexc('#000000', 0.1)))
    c.drawString(s, W / 2 - w / 2, y, f, paint(hexc(col))); c.restore(); c.restore()

def stamp(c, x, y, k, l1, l2, col=CORAL, rot=-9):
    if k <= 0: return
    c.save(); c.translate(x, y); c.scale(k, k); c.rotate(rot); c.saveLayerAlpha(None, int(255 * clamp(k)))
    c.drawRoundRect(skia.Rect.MakeLTRB(-160, -80, 160, 80), 22, 22, paint(hexc(col)))
    c.drawRoundRect(skia.Rect.MakeLTRB(-148, -68, 148, 68), 16, 16, paint(hexc('#FFFFFF', 0.9), 'stroke', 4))
    text(c, l1, 0, -16, 32, hexc('#FFFFFF'), 'nbl', 'center', spacing=6)
    text(c, l2, 0, 48, 72, hexc('#FFFFFF'), 'anton', 'center')
    c.restore(); c.restore()

# ------------------------------------------------------------------ pages
def p1(c, t):
    title(c, 'SIADH', 450, 190, TEAL, cue('01', 'SIADH'), t)
    title(c, 'vs  DI', 640, 150, CORAL, cue('01', 'DI'), t)
    title(c, 'vs PRIMARY POLYDIPSIA', 790, 104, PP, cue('01', 'primary'), t)
    tm = cue('01', 'mix up')
    write(c, 'Easy to', 130, 960, 56, tm - 0.5, t); write(c, [('mix up!', RED)], 130, 1030, 64, tm, t, 'nbl')
    underline(c, 130, 360, 1050, RED, tm + 0.3, t)
    hand_arrow(c, (380, 1000, 470, 930, 540, 940, 600, 990), tm + 0.2, t)
    k = back(prog(t, 0.2, 0.7))
    if k > 0:
        c.save(); c.translate(790, 1080); c.scale(0.5 * k, 0.5 * k); c.translate(-560, -900)
        V.draw_kidney(c, t, 1.0); c.restore()
    stamp(c, 330, 1235, back(prog(t, cue('01', '60 seconds'), cue('01', '60 seconds') + 0.45)), 'UNDER', '60 SEC')

def p2(c, t):
    title(c, 'THE COLLECTING DUCT', 360, 104, NAVY, S0('02') - 0.1, t)
    t1 = cue('02', 'ADH adds')
    write(c, 'ADH adds', 130, 620, 56, t1, t)
    write(c, [('water channels', NAVY)], 130, 690, 56, cue('02', 'water channels'), t)
    write(c, '(aquaporin-2)', 130, 750, 42, cue('02', 'water channels') + 0.4, t, 'nb')
    hand_arrow(c, (548, 668, 600, 690, 700, 640, 790, 592), cue('02', 'water channels') + 0.3, t)
    open_amt = ease(prog(t, M.T_GATE, M.T_GATE + 0.5))
    kl = eout(prog(t, S0('02') - 0.1, S0('02') + 0.4))
    if kl > 0:
        c.saveLayerAlpha(None, int(255 * kl)); mini_lane(c, 3, NAVY, t, 610, 470, open_amt=open_amt, adh='on'); c.restore()
    tp = cue('02', 'pulled back')
    write(c, [('Water goes ', INK), ('back into the blood', RED)], 130, 1060, 52, tp, t)
    underline(c, 395, 900, 1080, RED, tp + 0.5, t, 6)
    if eout(prog(t, tp, tp + 0.3)) > 0:
        for i in range(3): drop(c, 975 + i * 30, 1040 + 10 * math.sin(t * 4 + i), eout(prog(t, tp + 0.1 * i, tp + 0.3 + 0.1 * i)), 13)

def condition_page(c, t, sec, num, name, col, lane_idx, open_amt, adh, tapped, notes, facts, arrow_t, size=118, title_lines=None, arrow_note=-1, fact_y=None):
    if title_lines:
        for i, (s_, sz) in enumerate(title_lines): heading(c, num if i == 0 else '', s_, col, S0(sec) - 0.1 + 0.15 * i, t, 330 + i * 120, sz)
    else: heading(c, num, name, col, S0(sec) - 0.1, t, 340, size)
    ly = 430 if not title_lines else 530
    kl = eout(prog(t, S0(sec), S0(sec) + 0.4))
    if kl > 0:
        c.saveLayerAlpha(None, int(255 * kl)); mini_lane(c, lane_idx, col, t, 620, ly, open_amt=open_amt, adh=adh, tapped=tapped); c.restore()
    y = ly + 110; ends = []
    for segs, tt, size_ in notes:
        w = write(c, segs, 110, y, size_, tt, t); ends.append((110 + w, y)); y += size_ + 30
    if arrow_t:
        ex, ey = ends[arrow_note]; gx, gy = 620 + 280 * LS - 70, ly + (R.GATE_Y - LT) * LS + 10
        hand_arrow(c, (ex + 14, ey - 16, ex + 70, ey - 40, gx - 90, gy + 30, gx, gy + 4), arrow_t, t)
    fy = fact_y or ly + 520
    for i, (segs, tt, cupcol) in enumerate(facts):
        fact(c, 110, fy + i * 76, segs, tt, t, col, (980, cupcol) if cupcol else None)

def p3(c, t):
    condition_page(c, t, '03', '1', 'SIADH', TEAL, 0, 1.0, 'on', False,
        [([('Too much ', INK), ('ADH', TEAL)], cue('03', 'too much ADH'), 54),
         ([('Gate stuck ', INK), ('OPEN', TEAL)], cue('03', 'stuck open'), 54)],
        [([('Serum Na: ', INK), ('LOW', TEAL)], cue('03', 'Sodium is low'), None),
         ([('Urine: ', INK), ('concentrated', TEAL)], cue('03', 'concentrated'), DARK_URINE),
         ([('Urine osm ', INK), ('> 100', TEAL), ('  ·  Urine Na ', INK), ('> 30', TEAL)], cue('03', 'above 100'), None),
         ([('Euvolemic', INK)], cue('03', 'euvolemic'), None)],
        cue('03', 'stuck open') + 0.2, arrow_note=1)
    # hide the 'Urine Na' half until it is said
    pass

def p4(c, t):
    condition_page(c, t, '04', '2', 'DI', CORAL, 1, 0.0, 'off', False,
        [([('Gate stuck ', INK), ('SHUT', CORAL)], cue('04', 'stuck shut'), 54)],
        [([('Central: ', CORAL), ('ADH missing', INK)], cue('04', 'missing'), None),
         ([('Nephrogenic: ', CORAL), ('ADH ignored', INK)], cue('04', 'ignored'), None),
         ([('Urine: ', INK), ('dilute', CORAL)], cue('04', 'urine is dilute'), PALE_URINE),
         ([('Urine osm ', INK), ('< 300', CORAL)], cue('04', 'under 300'), None),
         ([('Serum Na: ', INK), ('high-normal', CORAL)], cue('04', 'high-normal'), None)],
        cue('04', 'stuck shut') + 0.2)

def p5(c, t):
    condition_page(c, t, '05', '3', 'PRIMARY POLYDIPSIA', PP, 2, 0.0, 'grey', True,
        [([('Gate works ', INK), ('fine', PP)], cue('05', 'works fine'), 54),
         ([('Drinks ', INK), ('too much', PP)], cue('05', 'drinks too much'), 54)],
        [([('ADH: ', INK), ('switches off', PP)], cue('05', 'ADH shuts off'), None),
         ([('Urine: ', INK), ('dilute', PP)], cue('05', 'urine is dilute'), PALE_URINE),
         ([('Serum Na: ', INK), ('low-normal', PP)], cue('05', 'low-normal'), None)],
        cue('05', 'works fine') + 0.2, arrow_note=0, title_lines=[('PRIMARY', 118), ('POLYDIPSIA', 118)], fact_y=1150)
    td = cue('05', 'drinks too much')
    drinker(c, 230, 860, 0.85, t, td)

SKIN, SKIN_D, HAIR, OUT = '#F4C7A1', '#E3A982', '#3B2A20', '#2B2B33'
def drinker(c, x, y, s, t, t0):
    """cartoon person gulping glass after glass; glasses tallied beside them"""
    k = back(prog(t, t0, t0 + 0.45))
    if k <= 0: return
    el = max(0.0, t - t0); CYC = 1.6
    ph = (el % CYC) / CYC                                   # one glass per cycle
    tilt = 25 + 45 * ease(clamp(ph / 0.25)) if ph < 0.8 else 70 - 45 * ease(clamp((ph - 0.8) / 0.2))
    level = 1 - ease(clamp((ph - 0.2) / 0.55)) if ph < 0.85 else ease(clamp((ph - 0.85) / 0.15))
    gulp = math.sin(el * 14) * 3 * (0.2 < ph < 0.75)
    ol = paint(hexc(OUT), 'stroke', 5)
    c.save(); c.translate(x, y); c.scale(s * k, s * k); c.saveLayerAlpha(None, int(255 * clamp(k)))
    c.drawOval(skia.Rect.MakeLTRB(-120, 205, 120, 235), paint(hexc('#000000', 0.08)))
    # torso
    body = skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-78, 70, 78, 220), 58, 58)
    c.drawRRect(body, paint(hexc(PP))); c.drawRRect(body, ol)
    c.drawRect(skia.Rect.MakeLTRB(-18, 62, 18, 82), paint(hexc(SKIN)))
    # head (tilted back while drinking)
    c.save(); c.translate(0, 40); c.rotate(-0.22 * tilt + gulp * 0.3); c.translate(0, -40)
    c.drawCircle(0, 0, 64, paint(hexc(SKIN))); c.drawCircle(0, 0, 64, ol)
    hair = skia.Path(); hair.moveTo(-66, 4); hair.cubicTo(-70, -70, 60, -92, 66, -6); hair.cubicTo(40, -40, -10, -44, -40, -26); hair.cubicTo(-52, -16, -60, -6, -66, 4)
    c.drawPath(hair, paint(hexc(HAIR))); c.drawPath(hair, ol)
    for ex in (-22, 22):   # happy closed eyes
        p = skia.Path(); p.moveTo(ex - 11, 8); p.quadTo(ex, -2, ex + 11, 8); c.drawPath(p, paint(hexc(OUT), 'stroke', 5))
    for bx in (-36, 36): c.drawCircle(bx, 24, 10, paint(hexc('#F28C8C', 0.55)))
    c.drawCircle(30, 36, 8, paint(hexc('#8A3B3B')))               # mouth
    c.restore()
    # glass: rim at the mouth, base tipped up and away (to the right)
    th = 100 - tilt * 0.85; GS = 1.3; rx, ry = 50, 34
    c.save(); c.translate(rx, ry); c.rotate(th); c.scale(GS, GS)
    g = skia.Path(); g.moveTo(-26, 0); g.lineTo(26, 0); g.lineTo(20, -80); g.lineTo(-20, -80); g.close()
    c.save(); c.clipPath(g, doAntiAlias=True)
    c.drawRect(skia.Rect.MakeLTRB(-40, -80 * level, 40, 4), paint(hexc('#7CC4F2', 0.9)))
    c.drawLine(-12, -70, -14, -10, paint(hexc('#FFFFFF', 0.7), 'stroke', 5))
    c.restore()
    c.drawPath(g, paint(hexc('#FFFFFF', 0.25))); c.drawPath(g, ol)
    c.restore()
    # arm holding the glass
    a_ = math.radians(th); hx, hy = rx + 52 * GS * math.sin(a_), ry - 52 * GS * math.cos(a_)   # hand at the glass's middle
    hx += 18 * math.cos(a_); hy += 18 * math.sin(a_)
    arm = skia.Path(); arm.moveTo(52, 112); arm.cubicTo(130, 140, hx + 30, hy + 50, hx + 6, hy + 14)
    c.drawPath(arm, paint(hexc(OUT), 'stroke', 30)); c.drawPath(arm, paint(hexc(PP), 'stroke', 22))
    c.drawCircle(hx, hy, 17, paint(hexc(SKIN))); c.drawCircle(hx, hy, 17, ol)
    # 'gulp!' pop on each swallow
    gk = clamp(math.sin(clamp((ph - 0.3) / 0.35) * math.pi))
    if gk > 0.05:
        text(c, 'gulp!', -150, -60 - 20 * gk, 40, hexc(PP, gk), 'nbl', 'center')
    c.restore(); c.restore()
    # tally of glasses finished
    n = min(9, int(el / CYC) + 1)
    tx, ty = x + 180, y + 170
    c.saveLayerAlpha(None, int(255 * clamp(k)))
    text(c, 'glasses:', tx, ty - 40, 32, hexc(INK, 0.75), 'nb')
    for i in range(n):
        gx = tx + (i % 5) * 22 + (i // 5) * 140
        if i % 5 == 4: c.drawLine(gx - 92, ty + 14, gx + 6, ty - 34, paint(hexc(RED), 'stroke', 5))
        else: c.drawLine(gx, ty - 36, gx + 4, ty + 14, paint(hexc(INK), 'stroke', 5))
    c.restore()

def mini_gate(c, x, y, open_amt, s=0.9):
    c.save(); c.translate(x, y - R.GATE_Y * s); c.scale(s, s); gate(c, 0, open_amt, 1.0); c.restore()

def p6(c, t):
    title(c, 'THE SPLIT', 380, 150, NAVY, S0('06') - 0.1, t)
    rows = [('SIADH', TEAL, 1.0, [('stuck ', INK), ('OPEN', TEAL)], cue('06', 'gate is stuck open')),
            ('DI', CORAL, 0.0, [('stuck ', INK), ('SHUT', CORAL)], cue('06', 'stuck shut')),
            ('PRIMARY POLYDIPSIA', PP, 0.0, [('tap left ', INK), ('ON', PP)], cue('06', 'or the tap'))]
    for i, (nm, col, op, segs, tt) in enumerate(rows):
        y = 580 + i * 190; k = eout(prog(t, tt, tt + 0.3))
        if k <= 0: continue
        c.saveLayerAlpha(None, int(255 * k))
        R.pill(c, 270, y, nm, 40 if i < 2 else 26, col, '#FFFFFF', 'anton', h=78)
        mini_gate(c, 560, y + 30, op, 0.8)
        if i == 2: V.tap(c, 520, y - 30, 1.0)
        c.restore()
        write(c, segs, 660, y + 20, 54, tt + 0.1, t)
    tc = M.T_CHIME
    if t >= tc:
        k = back(prog(t, tc, tc + 0.35))
        c.save(); c.translate(W / 2, 1210); c.scale(k, k); c.rotate(-4)
        c.drawRoundRect(skia.Rect.MakeLTRB(-330, -70, 330, 70), 20, 20, paint(hexc(YEL)))
        text(c, "THAT'S THE SPLIT", 0, 30, 84, hexc(NAVY), 'anton', 'center', spacing=2)
        c.restore()

def arrow_glyph(c, x, y, up, col, s=46):
    R.arrow_up(c, x, y, s, hexc(col), not up)

def p7(c, t):
    title(c, 'THE MIRROR RULE', 360, 112, NAVY, T_MIRROR + 0.1, t)
    write(c, [('Read the urine, ', INK), ('predict the blood', RED)], 150, 450, 46, T_MIRROR + 0.4, t, 'nb')
    kh = eout(prog(t, T_MIRROR + 0.3, T_MIRROR + 0.6))
    if kh > 0:
        text(c, 'URINE', 640, 560, 38, hexc(NAVY, kh), 'anton', 'center', spacing=3)
        text(c, 'BLOOD', 900, 560, 38, hexc(NAVY, kh), 'anton', 'center', spacing=3)
    tp, tpp = cue('06', 'in SIADH and DI'), cue('06', 'In primary polydipsia')
    rows = [('SIADH', TEAL, True, 'conc.', False, 'dilute', tp), ('DI', CORAL, False, 'dilute', True, 'conc.', tp + 0.4),
            ('PRIMARY POLYDIPSIA', PP, False, 'dilute', False, 'dilute', tpp)]
    for i, (nm, col, uu, ut, bu, bt, tt) in enumerate(rows):
        y = 680 + i * 170; k = eout(prog(t, tt, tt + 0.3))
        if k <= 0: continue
        c.saveLayerAlpha(None, int(255 * k))
        R.pill(c, 280, y, nm, 40 if i < 2 else 26, col, '#FFFFFF', 'anton', h=78)
        arrow_glyph(c, 585, y, uu, col); text(c, ut, 620, y + 16, 44, hexc(INK), 'nxb')
        arrow_glyph(c, 845, y, bu, col); text(c, bt, 880, y + 16, 44, hexc(INK), 'nxb')
        c.restore()
    to = cue('06', 'opposite')
    ko = eout(prog(t, to, to + 0.4))
    if ko > 0:   # bracket joining SIADH + DI rows
        p = skia.Path(); p.moveTo(1035, 650); p.cubicTo(1060, 650, 1050, 760, 1062, 765); p.cubicTo(1050, 770, 1060, 880, 1035, 880)
        pm = skia.PathMeasure(p, False); out = skia.Path(); pm.getSegment(0, pm.getLength() * ko, out, True)
        c.drawPath(out, paint(hexc(RED), 'stroke', 6))
        write(c, [('opposite!', RED)], 640, 1210, 60, to + 0.1, t, 'nbl')
    tb = cue('06', 'both are dilute')
    kb = eout(prog(t, tb, tb + 0.45))
    if kb > 0:
        r = skia.Rect.MakeLTRB(560, 1020 - 60, 1050, 1020 + 50)
        p = skia.Path(); p.addOval(r)
        pm = skia.PathMeasure(p, False); out = skia.Path(); pm.getSegment(0, pm.getLength() * kb, out, True)
        c.drawPath(out, paint(hexc(RED), 'stroke', 6))
        write(c, [('both dilute!', RED)], 640, 1290, 60, tb + 0.15, t, 'nbl')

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
        text(c, 'about all 3', 0, 422, 54, hexc(INK), 'nbl', 'center')
        text(c, 'how to tell them apart + a practice question', 0, 472, 30, hexc(INK, 0.7), 'nb', 'center')
        c.restore()
    R.pop(c, W / 2, 800, k, card)

FN = {'p1': p1, 'p2': p2, 'p3': p3, 'p4': p4, 'p5': p5, 'p6': p6, 'p7': p7, 'end': end}

def frame(t):
    surf = skia.Surface(W, H); c = surf.getCanvas(); paper(c)
    for name, a, b in PAGES:
        if t < a - 1e-6 or t >= b + XF: continue
        kin = ease(prog(t, a, a + XF)) if a > 0 else 1.0; kout = ease(prog(t, b, b + XF))
        alpha = kin * (1 - kout)
        if alpha <= 0: continue
        dx = (1 - kin) * 140 - kout * 140
        c.save(); c.translate(dx, 0); c.saveLayerAlpha(None, int(255 * alpha)); FN[name](c, t); c.restore(); c.restore()
    chrome(c, t)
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
        for ts in sys.argv[2:]: skia.Image.fromarray(frame(float(ts)), colorType=skia.kRGBA_8888_ColorType).save(f'nb_{ts}.png')
    elif sys.argv[1] == 'part':
        k, n = int(sys.argv[2]), int(sys.argv[3]); N = int(DUR * FPS)
        render_range(N * k // n, N * (k + 1) // n, f'nb_part{k}.mp4')
