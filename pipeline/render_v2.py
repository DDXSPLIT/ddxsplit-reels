import skia, json, math, subprocess, sys
import render_light as R
from render_light import (hexc, clamp, prog, ease, eout, back, lerp, paint, font, tw, text, pop, arrow_up,
                          card, pill, box, vline, adh_badge, gate, drop, fork_mark, header)

W, H, FPS = 1080, 1920, 30
PAPER, INK, BG, NEU, TEAL, CORAL, YEL, YEL_T = R.PAPER, R.INK, R.BG, R.NEU, R.TEAL, R.CORAL, R.YEL, R.YEL_T
PP = '#5B57D1'
ROWS = json.load(open('timing_v2.json')); P = {r['id']: r for r in ROWS}
def t0(k): return P[k]['t0']
def t1(k): return P[k]['t1']
END_Q = t1('q4')
T_END = END_Q + 1.6
DUR = round(T_END + 2.6, 2)
T_WIDE = t0('k2') + 1.55          # single wide lane appears
T_SPLIT3 = t0('l1') - 0.2         # wide lane splits into three
T_FREEZE = t0('x1')
T_CHIME = t0('x1') + 0.5
T_SHUT_D = t0('l3') + 0.8
T_TAP = t0('l4') + 2.2
T_CLOSE_P = t0('l4') + 2.8
SCENES = [('kidney', 0.0, T_WIDE - 0.1), ('lanes', T_WIDE - 0.55, t0('w1') - 0.35), ('test', t0('w1') - 0.35, t0('s1') - 0.3),
          ('cheat', t0('s1') - 0.3, t0('q1') - 0.3), ('q', t0('q1') - 0.3, T_END), ('end', T_END, DUR + 1)]
XF = 0.35
PY0, PY1, TUB0, TUB1, CEL1, VES1 = 470, 1330, 640, 750, 1000, 1100
GATE_Y = R.GATE_Y
WIDE = dict(x0=190, x1=890)
COLS = [dict(name='SIADH', col=TEAL, x0=30), dict(name='DI', col=CORAL, x0=380), dict(name='PRIMARY POLYDIPSIA', col=PP, x0=730)]
for c_ in COLS: c_['x1'] = c_['x0'] + 320

# ------------------------------------------------------------------ kidney + nephron
KID_RED, KID_EDGE, KID_IN = '#F28B82', '#C9554F', '#F9C2BB'
def kidney_path():
    p = skia.Path(); p.moveTo(560, 610)
    p.cubicTo(700, 600, 795, 760, 785, 900)
    p.cubicTo(795, 1060, 690, 1200, 550, 1190)
    p.cubicTo(400, 1182, 325, 1080, 358, 985)
    p.cubicTo(380, 935, 455, 940, 455, 900)
    p.cubicTo(455, 862, 380, 868, 358, 818)
    p.cubicTo(328, 718, 420, 616, 560, 610)
    p.close(); return p

def draw_kidney(c, t, a=1.0):
    c.saveLayerAlpha(None, int(255 * a))
    # vessels and ureter behind
    for col, pts, w in (('#E0483E', [(455, 880), (360, 860), (300, 830), (220, 830)], 26),
                        ('#4A7BD8', [(455, 912), (360, 930), (300, 950), (220, 950)], 26),
                        ('#F2C94C', [(450, 935), (420, 1010), (400, 1120), (395, 1290)], 22)):
        p = skia.Path(); p.moveTo(*pts[0]); p.cubicTo(*pts[1], *pts[2], *pts[3])
        c.drawPath(p, paint(hexc('#14213A', 0.25), 'stroke', w + 8)); c.drawPath(p, paint(hexc(col), 'stroke', w))
    kp = kidney_path()
    c.drawPath(kp, paint(hexc('#14213A', 0.18), blur=18))
    c.drawPath(kp, paint(hexc(KID_RED)))
    # inner medulla band
    c.save(); c.translate(580, 900); c.scale(0.7, 0.72); c.translate(-580, -900)
    c.drawPath(kp, paint(hexc(KID_IN, 0.9))); c.restore()
    # little pyramids
    for ang in (-60, -25, 10, 45):
        c.save(); c.translate(600, 900); c.rotate(ang)
        p = skia.Path(); p.moveTo(70, -32); p.lineTo(150, 0); p.lineTo(70, 32); p.close()
        c.drawPath(p, paint(hexc('#EC9A90'))); c.restore()
    c.drawPath(kp, paint(hexc(KID_EDGE), 'stroke', 7))
    # shine
    c.drawOval(skia.Rect.MakeLTRB(640, 650, 740, 720), paint(hexc('#FFFFFF', 0.45), blur=6))
    # face
    blink = 1.0
    for bt in (1.15, 3.0):
        bp = prog(t, bt, bt + 0.18)
        if 0 < bp < 1: blink = abs(1 - 2 * bp)
    for ex in (565, 665):
        c.save(); c.translate(ex, 862); c.scale(1, max(0.08, blink))
        c.drawOval(skia.Rect.MakeLTRB(-15, -21, 15, 21), paint(hexc('#14213A')))
        c.drawCircle(5, -8, 5.5, paint(hexc('#FFFFFF'))); c.restore()
    sm = skia.Path(); sm.moveTo(590, 918); sm.quadTo(615, 944, 640, 918)
    c.drawPath(sm, paint(hexc('#14213A'), 'stroke', 6))
    for bx in (530, 700): c.drawCircle(bx, 912, 20, paint(hexc('#FF6F8E', 0.35), blur=4))
    c.restore()

def tubule(c, path, w=20, col='#F4C26B'):
    c.drawPath(path, paint(hexc('#B07A2A'), 'stroke', w + 7)); c.drawPath(path, paint(hexc(col), 'stroke', w))

def nephron(c, t, hl):
    """drawn in lens-local coordinates (0,0 = lens centre)"""
    # glomerulus + capsule
    c.drawCircle(-200, -190, 62, paint(hexc('#FDEBD2')))
    c.drawCircle(-200, -190, 62, paint(hexc('#B07A2A'), 'stroke', 6))
    for dx, dy in ((-18, -14), (14, -18), (-6, 14), (20, 10), (-24, 16), (2, -2)):
        c.drawCircle(-200 + dx, -190 + dy, 15, paint(hexc('#E0483E', 0.9)))
    # afferent/efferent vessel stubs
    c.drawLine(-262, -230, -320, -280, paint(hexc('#E0483E'), 'stroke', 12))
    pct = skia.Path(); pct.moveTo(-140, -190); pct.cubicTo(-100, -260, -80, -120, -50, -190); pct.cubicTo(-30, -240, -30, -170, -40, -140)
    tubule(c, pct)
    loop = skia.Path(); loop.moveTo(-40, -140); loop.lineTo(-40, 220); loop.cubicTo(-40, 270, 30, 270, 30, 220); loop.lineTo(30, -110)
    tubule(c, loop)
    dct = skia.Path(); dct.moveTo(30, -110); dct.cubicTo(50, -190, 90, -120, 110, -180); dct.lineTo(150, -180)
    tubule(c, dct)
    cd = skia.Path(); cd.moveTo(150, -300); cd.lineTo(150, 320)
    if hl > 0:
        c.drawPath(cd, paint(hexc(YEL, 0.6 * hl), 'stroke', 60, blur=14))
    tubule(c, cd, 30, '#9CCBF2' if t >= t0('k2') + 0.1 else '#F4C26B')
    text(c, 'Glomerulus', -200, -100, 24, hexc(PAPER), 'ins', 'center')
    text(c, 'Loop of Henle', -5, 310, 24, hexc(PAPER), 'ins', 'center')
    if hl > 0:
        text(c, 'Collecting', 255, 10, 30, hexc(YEL_T, hl), 'sg', 'center')
        text(c, 'duct', 255, 46, 30, hexc(YEL_T, hl), 'sg', 'center')

LENS_C, LENS_R = (540, 880), 380
def scene_kidney(c, t):
    kin = back(prog(t, 0.0, 0.45))
    lens = eout(prog(t, t0('k1') + 1.5, t0('k1') + 2.4))
    zoom = ease(prog(t, t0('k2') + 0.75, T_WIDE + 0.05))
    # kidney
    if kin > 0:
        c.save(); c.translate(560, 900); s = kin * lerp(1.0, 0.85, lens); c.scale(s, s); c.translate(-560, -900)
        draw_kidney(c, t, (1 - 0.65 * lens) * (1 - zoom))
        c.restore()
        ka = 1 - lens
        if ka > 0:
            c.saveLayerAlpha(None, int(255 * ka)); pill(c, 560, 520, 'KIDNEY', 36, CORAL); c.restore()
            nk = eout(prog(t, t0('k1') + 0.9, t0('k1') + 1.3)) * ka
            if nk > 0:
                c.drawRoundRect(skia.Rect.MakeLTRB(640, 1230, 1000, 1300), 35, 35, paint(hexc('#FFFFFF', nk)))
                c.drawRoundRect(skia.Rect.MakeLTRB(640, 1230, 1000, 1300), 35, 35, paint(hexc(CORAL, nk), 'stroke', 3))
                text(c, '~1 million nephrons', 820, 1276, 28, hexc(PAPER, nk), 'sg', 'center')
    if lens > 0:
        # lens grows out of the cortex
        cx = lerp(720, LENS_C[0], lens); cy = lerp(760, LENS_C[1], lens); r = lerp(20, LENS_R, lens)
        c.save(); c.clipRect(skia.Rect.MakeLTRB(0, 180, W, H))
        if zoom > 0:
            fx, fy = LENS_C[0] + 150, LENS_C[1] + 40
            z = lerp(1, 3.2, zoom)
            c.translate(fx, fy); c.scale(z, z); c.translate(-fx, -fy)
        c.saveLayerAlpha(None, int(255 * (1 - ease(prog(t, T_WIDE - 0.7, T_WIDE - 0.05)))))
        c.drawCircle(cx, cy, r + 10, paint(hexc('#14213A', 0.18), blur=14))
        c.drawCircle(cx, cy, r, paint(hexc('#FFFFFF')))
        c.save(); clip = skia.Path(); clip.addCircle(cx, cy, r); c.clipPath(clip, doAntiAlias=True)
        c.translate(cx, cy); s = r / LENS_R; c.scale(s, s)
        hl = ease(prog(t, t0('k2') + 0.1, t0('k2') + 0.5))
        nephron(c, t, hl * (1 - ease(prog(zoom, 0.0, 0.25))) if zoom > 0 else hl)
        c.restore()
        c.drawCircle(cx, cy, r, paint(hexc(PAPER), 'stroke', 8))
        c.restore(); c.restore()
        la = lens * (1 - zoom)
        if la > 0:
            c.saveLayerAlpha(None, int(255 * la)); pill(c, 540, 430, 'ONE NEPHRON', 32, YEL, PAPER); c.restore()

# ------------------------------------------------------------------ lanes
def tap(c, x, y, s=1.0):
    c.save(); c.translate(x, y); c.scale(s, s)
    body = paint(hexc('#8C96A8'))
    c.drawRoundRect(skia.Rect.MakeLTRB(-60, -14, 10, 10), 8, 8, body)
    c.drawRoundRect(skia.Rect.MakeLTRB(-6, -14, 18, 34), 8, 8, body)
    c.drawRoundRect(skia.Rect.MakeLTRB(-40, -34, -20, -14), 4, 4, body)
    c.drawRoundRect(skia.Rect.MakeLTRB(-56, -42, -4, -32), 5, 5, body)
    c.restore()

SPEED, PERIOD = 230.0, 0.30
def drops(c, x0, x1, t, start, close):
    cx = (x0 + x1) / 2; tub_y, ves_y = (TUB0 + TUB1) / 2, (CEL1 + VES1) / 2; to_gate = cx - (x0 - 10)
    for i in range(max(0, int((t - 5.0) / PERIOD)), int(t / PERIOD) + 1):
        born = i * PERIOD; age = t - born
        if age < 0 or born < start: continue
        jit = ((i * 37) % 11 - 5) * 3.0; d = age * SPEED
        if born + to_gate / SPEED < close:
            if d < to_gate: x, y = x0 - 10 + d, tub_y + jit
            else:
                d2 = d - to_gate; down = ves_y - tub_y
                if d2 < down: x, y = cx + jit * 0.4, tub_y + jit * (1 - d2 / down) + d2
                else: x, y = cx + (d2 - down), ves_y + jit * 0.5
        else:
            x, y = x0 - 10 + d, tub_y + jit
            if abs(x - cx) < 40: y -= 8 * math.sin((x - cx + 40) / 80 * math.pi)
        if x > x1 + 30: continue
        drop(c, x, y)

def readout(c, x0, rows, t):
    y = 1178
    for i, (tt, s, colr, size, face) in enumerate(rows):
        k = eout(prog(t, tt, tt + 0.35))
        if k > 0: text(c, s, x0 + 20 + (1 - k) * 16, y, size, hexc(colr, k), face)
        y += 46 if i == 0 else 38

def lane(c, x0, x1, col, t, tf, open_amt, idx, frozen, gscale=1.0, hl=0.0, label=True):
    cx = (x0 + x1) / 2
    rect = skia.Rect.MakeLTRB(x0, PY0, x1, PY1)
    c.drawRoundRect(rect, 26, 26, paint(hexc('#14213A', 0.10), blur=14)); c.drawRoundRect(rect, 26, 26, paint(hexc('#FFFFFF')))
    if hl > 0: c.drawRoundRect(rect, 26, 26, paint(hexc(col, 0.35 * hl), 'stroke', 14, blur=6))
    c.drawRoundRect(rect, 26, 26, paint(hexc(col), 'stroke', 3))
    if label:
        if idx == 2: pill(c, cx, 534, 'PRIMARY POLYDIPSIA', 21, col, h=54, padx=16)
        elif idx in (0, 1): pill(c, cx, 534, COLS[idx]['name'], 40, col)
        else: pill(c, cx, 534, 'COLLECTING DUCT', 32, YEL, PAPER)
    c.save(); c.clipRRect(skia.RRect.MakeRectXY(rect, 26, 26), True)
    c.drawRect(skia.Rect.MakeLTRB(x0, TUB0, x1, TUB1), paint(hexc('#DCEBFA')))
    text(c, 'URINE SIDE', x0 + 18, TUB0 - 14, 19, hexc(NEU), 'ins', spacing=2)
    c.drawRect(skia.Rect.MakeLTRB(x0, TUB1, x1, CEL1), paint(hexc(R.CELL)))
    c.drawLine(x0, TUB1, x1, TUB1, paint(hexc(PAPER, 0.35), 'stroke', 3, cap=False))
    c.drawLine(x0, CEL1, x1, CEL1, paint(hexc(PAPER, 0.15), 'stroke', 2, cap=False))
    text(c, 'CELL', x0 + 18, CEL1 - 18, 18, hexc(NEU), 'ins', spacing=2)
    c.drawRect(skia.Rect.MakeLTRB(x0, CEL1, x1, VES1), paint(hexc(R.VESSEL)))
    text(c, 'BLOOD', x0 + 18, VES1 - 16, 19, hexc('#B04A5A'), 'ins', spacing=2)
    close = (1e9, T_SHUT_D, T_CLOSE_P, 1e9)[idx]
    drops(c, x0, x1, tf, t0('k3') + 0.4, close)
    if idx == 2 and tf >= T_TAP:
        for i in range(int((tf - T_TAP) / 0.22) + 1):
            age = tf - T_TAP - i * 0.22
            if 0 <= age <= 0.6: drop(c, x0 + 90, 970 + age * 240, 1.0, 9)
    c.restore()
    return cx

def scene_lanes(c, t):
    tf = min(t, T_FREEZE); frozen = t >= T_FREEZE
    sp = ease(prog(t, T_SPLIT3, T_SPLIT3 + 0.9))
    gate_open = ease(prog(t, t0('k3') + 1.2, t0('k3') + 1.7))
    adh_in = ease(prog(t, t0('k3') + 0.4, t0('k3') + 1.1))
    if sp <= 0:
        x0, x1 = WIDE['x0'], WIDE['x1']
        cx = lane(c, x0, x1, YEL_T, t, tf, gate_open, 3, False)
        # ADH arrives through the blood
        bx = lerp(x1 + 80, x1 - 60, adh_in); by = (CEL1 + VES1) / 2
        if adh_in > 0: adh_badge(c, bx, by, YEL, glow=0.5, s=0.75)
        gate(c, cx, gate_open)
        k = eout(prog(t, t0('k3') + 1.6, t0('k3') + 2.0))
        if k > 0:
            text(c, 'ADH opens the water gate (aquaporin-2)', 540, 1190, 30, hexc(PAPER, k), 'sg', 'center')
            text(c, 'water returns to the blood', 540, 1240, 28, hexc(NEU, k), 'ins', 'center')
        return
    hls = [ease(prog(t, t0('l2'), t0('l2') + 0.3)) * (1 - ease(prog(t, t0('l3'), t0('l3') + 0.3))),
           ease(prog(t, t0('l3'), t0('l3') + 0.3)) * (1 - ease(prog(t, t0('l4'), t0('l4') + 0.3))),
           ease(prog(t, t0('l4'), t0('l4') + 0.3)) * (1 - ease(prog(t, t0('r1') - 0.2, t0('r1') + 0.1)))]
    opens = [gate_open, gate_open if t < T_SHUT_D else 1 - ease(prog(t, T_SHUT_D, T_SHUT_D + 0.25)),
             gate_open if t < T_CLOSE_P else 1 - ease(prog(t, T_CLOSE_P, T_CLOSE_P + 0.8))]
    pp_ = prog(t, T_SHUT_D, T_SHUT_D + 0.4); pulse = 1 + 0.18 * math.sin(pp_ * math.pi) if 0 < pp_ < 1 else 1.0
    order = (1, 0, 2)  # draw middle first so side copies slide out from under it
    for j in order:
        col = COLS[j]
        x0 = lerp(WIDE['x0'], col['x0'], sp); x1 = lerp(WIDE['x1'], col['x1'], sp)
        a = 1.0 if j == 1 else ease(prog(t, T_SPLIT3, T_SPLIT3 + 0.4))
        c.saveLayerAlpha(None, int(255 * a))
        cx = lane(c, x0, x1, col['col'] if sp > 0.5 else YEL_T, t, tf, opens[j], j, frozen, hl=hls[j] if not frozen else 0, label=sp > 0.6)
        # ADH badges
        bx, by = x1 - 42, (CEL1 + VES1) / 2
        if j == 0:
            on = ease(prog(t, t0('l2') + 0.3, t0('l2') + 0.7))
            adh_badge(c, bx, by, TEAL, glow=on * ((0.6 + 0.4 * math.sin(tf * 6)) if not frozen else 1), s=0.6)
            if on > 0: text(c, 'ADH stuck ON', x1 - 14, CEL1 - 18, 20, hexc(TEAL, on), 'ins', 'right')
        elif j == 1:
            off = ease(prog(t, t0('l3') + 0.3, t0('l3') + 0.7))
            adh_badge(c, bx, by, CORAL, off=off, s=0.6)
            if off > 0: text(c, 'no ADH effect', x1 - 14, CEL1 - 18, 20, hexc(CORAL, off), 'ins', 'right')
        else:
            off = ease(prog(t, T_TAP + 0.4, T_TAP + 0.9))
            c.saveLayerAlpha(None, int(255 * (1 - 0.55 * off)))
            adh_badge(c, bx, by, R.lerp_col(PP, '#9AA5B8', off), s=0.6); c.restore()
            if off > 0: text(c, 'ADH off, correctly', x1 - 14, CEL1 - 18, 19, hexc(PP, off), 'ins', 'right')
            tk = back(prog(t, T_TAP - 0.3, T_TAP))
            if tk > 0: tap(c, x0 + 84, 930, tk)
        if not frozen: gate(c, cx, opens[j], pulse if j == 1 else 1.0)
        if j == 0:
            readout(c, x0, [(t0('l2') + 0.5, 'Gate stuck OPEN', TEAL, 30, 'sg'), (t0('r1') + 0.9, 'Urine: concentrated', PAPER, 25, 'ins'),
                            (t0('r1') + 2.4, 'Na LOW', TEAL, 27, 'sg')], t)
        elif j == 1:
            readout(c, x0, [(t0('l3') + 0.5, 'Gate stuck SHUT', CORAL, 30, 'sg'), (t0('r2') + 1.4, 'Urine: dilute', PAPER, 25, 'ins'),
                            (t0('r3') + 1.3, 'Na HIGH', CORAL, 27, 'sg')], t)
        else:
            readout(c, x0, [(t0('l4') + 1.0, 'Gate works', PP, 30, 'sg'), (t0('r2') + 1.4, 'Urine: dilute', PAPER, 25, 'ins'),
                            (t0('r3') + 2.4, 'Na low-normal', PP, 27, 'sg')], t)
        c.restore()
    if frozen:
        k = ease(prog(t, T_FREEZE, T_FREEZE + 0.3))
        c.drawRect(skia.Rect.MakeLTRB(0, 450, W, 1350), paint(hexc(BG, 0.74 * k)))
        hl = ease(prog(t, T_FREEZE + 0.05, T_FREEZE + 0.35)); sc = lerp(1.0, 1.22, eout(hl))
        for j, (st, lab) in enumerate(((1.0, 'OPEN'), (0.0, 'SHUT'), (0.0, 'WORKS'))):
            cxj = COLS[j]['x0'] + 160
            gate(c, cxj, st, sc, hl)
            text(c, lab, cxj, GATE_Y - 100, 32, hexc(COLS[j]['col'], hl), 'sg', 'center')
        tap(c, COLS[2]['x0'] + 84, 930, 1.0)
        r = skia.Rect.MakeLTRB(COLS[2]['x0'] + 4, 870, COLS[2]['x0'] + 124, 990)
        c.drawRoundRect(r, 20, 20, paint(hexc(YEL, 0.35 * hl), blur=16)); c.drawRoundRect(r, 20, 20, paint(hexc(YEL, hl), 'stroke', 5))
        text(c, 'TAP ON', COLS[2]['x0'] + 64, 1030, 28, hexc(PP, hl), 'sg', 'center')
        e = ease(prog(t, T_FREEZE + 0.05, T_CHIME - 0.03))
        ys, yb, gy = 1290, 1010, GATE_Y + 64
        paths = []
        stem = skia.Path(); stem.moveTo(W / 2, ys); stem.lineTo(W / 2, yb); paths.append((stem, clamp(e / 0.4)))
        for j in range(3):
            cxj = COLS[j]['x0'] + 160; p = skia.Path(); p.moveTo(W / 2, yb)
            if j == 1: p.lineTo(W / 2, gy + 10)
            else:
                ex = cxj + (40 if j == 0 else -40)
                p.cubicTo(W / 2, yb - 60, ex + (60 if j == 0 else -60), gy + 70, ex, gy)
            paths.append((p, clamp((e - 0.4) / 0.6)))
        for pth, frac in paths:
            if frac <= 0: continue
            pm = skia.PathMeasure(pth, False); out = skia.Path(); pm.getSegment(0, pm.getLength() * frac, out, True)
            c.drawPath(out, paint(hexc(YEL, 0.5), 'stroke', 18, blur=10)); c.drawPath(out, paint(hexc(YEL), 'stroke', 9))
        if e > 0.4: c.drawCircle(W / 2, yb, 15, paint(hexc(YEL)))
        tp = back(prog(t, T_CHIME, T_CHIME + 0.3))
        if tp > 0:
            c.save(); c.translate(W / 2, 1462); c.scale(tp, tp)
            text(c, 'THE SPLITPOINT', 0, 0, 80, hexc(YEL_T), 'sg', 'center', spacing=2); c.restore()
            text(c, 'Gate open · Gate shut · Tap on', W / 2, 1530, 36, hexc(PAPER, ease(prog(t, T_CHIME + 0.2, T_CHIME + 0.5))), 'ins', 'center')
        if T_CHIME <= t < T_CHIME + 0.12:
            c.drawRect(skia.Rect.MakeLTRB(0, 0, W, H), paint(hexc(YEL, 0.10 * (1 - (t - T_CHIME) / 0.12))))

# ------------------------------------------------------------------ deprivation test
def scene_test(c, t):
    s = t0('w1') - 0.35
    header(c, t, s, 'TELL THEM APART', 'What the exam does next')
    b = lambda tt: back(prog(t, tt, tt + 0.4))
    box(c, W / 2, 540, 560, 100, 'Water deprivation', None, YEL_T, b(t0('w1') + 0.1), fill='#FFF4D6')
    lk = ease(prog(t, t0('w1') + 1.2, t0('w1') + 1.5))
    if lk > 0:
        p = skia.Path(); p.moveTo(W / 2, 590); p.lineTo(W / 2, 620); p.lineTo(270, 620); p.lineTo(270, 680)
        c.drawPath(p, paint(hexc(PP, lk), 'stroke', 4))
    box(c, 270, 740, 420, 110, 'Concentrates', 'urine osm rises', PP, b(t0('w1') + 1.3))
    vline(c, 270, 795, 850, PP, ease(prog(t, t0('w1') + 1.7, t0('w1') + 1.9)))
    box(c, 270, 915, 420, 120, 'PRIMARY', 'polydipsia', PP, b(t0('w1') + 1.8), fill='#ECEBFB', tcol=PP)
    rk = ease(prog(t, t0('w1') + 2.6, t0('w1') + 2.9))
    if rk > 0:
        p = skia.Path(); p.moveTo(W / 2, 620); p.lineTo(810, 620); p.lineTo(810, 680)
        c.drawPath(p, paint(hexc(CORAL, rk), 'stroke', 4))
    box(c, 810, 740, 420, 110, 'Stays dilute', 'no concentration', CORAL, b(t0('w1') + 2.7))
    vline(c, 810, 795, 850, CORAL, ease(prog(t, t0('w1') + 3.0, t0('w1') + 3.2)))
    box(c, 810, 915, 420, 120, 'DI', 'now give desmopressin', CORAL, b(t0('w1') + 3.0), fill='#FDECEA', tcol=CORAL)
    bk = ease(prog(t, t0('w2') + 0.8, t0('w2') + 1.1))
    if bk > 0:
        p = skia.Path(); p.moveTo(810, 975); p.lineTo(810, 1010); p.lineTo(690, 1010); p.lineTo(690, 1060)
        c.drawPath(p, paint(hexc(TEAL, bk), 'stroke', 4))
    if t >= t0('w2') + 1.9:
        q = skia.Path(); q.moveTo(810, 1010); q.lineTo(930, 1010); q.lineTo(930, 1060)
        c.drawPath(q, paint(hexc(CORAL, ease(prog(t, t0('w2') + 1.9, t0('w2') + 2.2))), 'stroke', 4))
    for cx, tt, l1, l2, cc in ((690, t0('w2') + 1.0, 'Concentrates', 'CENTRAL', TEAL), (930, t0('w2') + 2.0, 'No change', 'NEPHROGENIC', CORAL)):
        kk = b(tt)
        if kk > 0:
            c.saveLayerAlpha(None, int(255 * clamp(kk)))
            card(c, cx - 114, 1060, cx + 114, 1200, cc, fill='#FFFFFF', rr=18, sw=3)
            text(c, l1, cx, 1112, 25, hexc(PAPER), 'ins', 'center')
            text(c, l2, cx, 1164, 27 if l2 == 'CENTRAL' else 24, hexc(cc), 'sg', 'center'); c.restore()

# ------------------------------------------------------------------ cheat sheet
def wrap(s, size, face, maxw):
    words, lines, line = s.split(' '), [], []
    for w in words:
        tst = ' '.join(line + [w])
        if tw(tst, size, face) > maxw and line: lines.append(' '.join(line)); line = [w]
        else: line.append(w)
    lines.append(' '.join(line)); return lines

def scene_cheat(c, t):
    s = t0('s1') - 0.3
    header(c, t, s, 'EXAM CHEAT SHEET', 'Stem clue + first step')
    k = eout(prog(t, s + 0.1, s + 0.5))
    stems = [(t0('s1') + 1.0, 'Small cell lung cancer, SSRIs, carbamazepine'), (t0('s1') + 2.6, 'Lithium, high calcium, pituitary surgery'),
             (t0('s1') + 3.2, 'Schizophrenia, compulsive water drinking')]
    steps = [(t0('n1') + 0.9, 'Fluid restriction', 'hypertonic saline if seizing'), (t0('n1') + 2.0, 'Central: desmopressin', 'Nephrogenic: thiazide'),
             (t0('n1') + 3.9, 'Less water', 'avoid desmopressin')]
    for j, col in enumerate(COLS):
        x0, x1 = col['x0'], col['x1']; cx = (x0 + x1) / 2
        card(c, x0, 470, x1, 1290, col['col'], a=k)
        if k > 0:
            c.saveLayerAlpha(None, int(255 * k))
            if j == 2: pill(c, cx, 534, 'PRIMARY POLYDIPSIA', 21, col['col'], h=54, padx=16)
            else: pill(c, cx, 534, col['name'], 40, col['col'])
            text(c, 'STEM CLUE', x0 + 24, 628, 20, hexc(NEU), 'ins', spacing=3)
            text(c, 'FIRST STEP', x0 + 24, 948, 20, hexc(NEU), 'ins', spacing=3)
            c.drawLine(x0 + 24, 910, x1 - 24, 910, paint(hexc(PAPER, 0.1), 'stroke', 2, cap=False))
            c.restore()
        tt, s_ = stems[j]; kk = eout(prog(t, tt, tt + 0.35))
        if kk > 0:
            for li, ln in enumerate(wrap(s_, 30, 'sg', 270)):
                text(c, ln, x0 + 24 + (1 - kk) * 16, 680 + li * 40, 30, hexc(PAPER, kk), 'sg')
        tt, a, bb = steps[j]; kk = eout(prog(t, tt, tt + 0.35))
        if kk > 0:
            for li, ln in enumerate(wrap(a, 30, 'sg', 270)):
                text(c, ln, x0 + 24 + (1 - kk) * 16, 1000 + li * 40, 30, hexc(col['col'], kk), 'sg')
            n = len(wrap(a, 30, 'sg', 270))
            for li, ln in enumerate(wrap(bb, 25, 'ins', 270)):
                text(c, ln, x0 + 24, 1000 + n * 40 + 8 + li * 32, 25, hexc(PAPER, 0.8 * kk), 'ins')

# ------------------------------------------------------------------ question + end
def scene_q(c, t):
    s = t0('q1') - 0.3
    k = eout(prog(t, s, s + 0.45))
    if k > 0:
        c.saveLayerAlpha(None, int(255 * k))
        pill(c, W / 2, 300, 'YOUR TURN', 40, YEL, PAPER)
        card(c, 90, 390, 990, 900, PAPER, fill='#FFFFFF', sw=2)
        text(c, 'CASE', 140, 455, 26, hexc(NEU), 'ins', spacing=4); c.restore()
    rows = [(t0('q2'), 'History', 'schizophrenia', PAPER), (t0('q2') + 1.1, 'Urine output', '6 L/day', R.WATER),
            (t0('q3'), 'Urine osm', '90 mOsm/kg', R.WATER), (t0('q3') + 1.7, 'Serum Na', '133 mEq/L', PP)]
    y = 545
    for tt, a, bb, cc in rows:
        rk = eout(prog(t, tt - 0.05, tt + 0.3))
        if rk > 0:
            c.saveLayerAlpha(None, int(255 * rk))
            text(c, a, 140 + (1 - rk) * 20, y, 36, hexc(PAPER), 'ins')
            text(c, bb, 940, y, 38 if a != 'History' else 32, hexc(cc), 'mono' if a != 'History' else 'ins', 'right')
            c.drawLine(140, y + 34, 940, y + 34, paint(hexc(PAPER, 0.1), 'stroke', 2, cap=False)); c.restore()
        y += 100
    qk = back(prog(t, t0('q4'), t0('q4') + 0.4))
    if qk > 0:
        def qq():
            for j, (s_, cc) in enumerate((('SIADH', TEAL), ('DI', CORAL), ('POLYDIPSIA', PP))):
                x = -320 + j * 320; w = 140 if j < 2 else 150
                c.drawRoundRect(skia.Rect.MakeLTRB(x - w, -46, x + w, 46), 46, 46, paint(hexc(cc), 'stroke', 4))
                text(c, s_, x, 14, 36 if j < 2 else 30, hexc(cc), 'sg', 'center')
        pop(c, W / 2, 1010, qk, qq)
    ak = eout(prog(t, t0('q4') + 0.6, t0('q4') + 0.9))
    if ak > 0:
        text(c, 'Comment your answer', W / 2, 1160, 40, hexc(YEL_T, ak), 'sg', 'center')
        text(c, 'explanation pinned in the comments', W / 2, 1210, 28, hexc(NEU, ak), 'ins', 'center')
        arrow_up(c, W / 2, 1290, 44, hexc(YEL_T, ak), True)

def scene_end(c, t):
    k = back(prog(t, T_END, T_END + 0.45))
    def endcard():
        fork_mark(c, 0, -80, 5.0)
        text(c, 'SPLITPOINT', 0, 110, 72, hexc(PAPER), 'sg', 'center', spacing=6)
        text(c, 'Where look-alike diagnoses part ways.', 0, 170, 32, hexc(NEU), 'ins', 'center')
        c.drawRoundRect(skia.Rect.MakeLTRB(-330, 240, 330, 340), 30, 30, paint(hexc('#EEF2F8')))
        text(c, 'NEXT', 0, 280, 24, hexc(YEL_T), 'ins', 'center', spacing=3)
        text(c, 'Central vs nephrogenic DI', 0, 322, 34, hexc(PAPER), 'sg', 'center')
    pop(c, W / 2, 760, k, endcard)

FN = {'kidney': scene_kidney, 'lanes': scene_lanes, 'test': scene_test, 'cheat': scene_cheat, 'q': scene_q, 'end': scene_end}
PPL = '#A9A6FF'
CAP_COL = {'SIADH': R.CAP_TEAL, 'DI': R.CAP_CORAL, 'splitpoint': R.CAP_YEL, 'central': R.CAP_TEAL, 'nephrogenic': R.CAP_CORAL,
           'polydipsia': PPL, 'Primary': PPL, 'ADH': R.CAP_YEL}
def caption(c, t):
    if T_CHIME - 0.05 <= t < t0('w1') - 0.1: return
    if t >= T_END: return
    cur = None
    for r in ROWS:
        if r['t0'] - 0.08 <= t < r['t1'] + 0.25: cur = r
    if not cur: return
    size = 44; lines = wrap(cur['cap'], size, 'ins', 860)
    k = eout(prog(t, cur['t0'] - 0.08, cur['t0'] + 0.1))
    y0 = 1385
    c.drawRoundRect(skia.Rect.MakeLTRB(70, y0, 1010, y0 + 62 * len(lines) + 40), 26, 26, paint(hexc(R.CAP_BG, 0.92 * k)))
    f = font('ins', size); sp = f.measureText(' ')
    for i, ln in enumerate(lines):
        ws = ln.split(' '); wsum = sum(f.measureText(x) for x in ws) + sp * (len(ws) - 1)
        x = W / 2 - wsum / 2; y = y0 + 59 + i * 62
        for w_ in ws:
            colr = CAP_COL.get(w_.strip(',.?:'), R.CAP_TXT)
            c.drawString(w_, x, y, f, paint(hexc(colr, k))); x += f.measureText(w_) + sp

def frame(t):
    surf = skia.Surface(W, H); c = surf.getCanvas(); c.clear(hexc(BG))
    gp = paint(hexc('#14213A', 0.045), 'stroke', 1, cap=False)
    for x in range(0, W, 40): c.drawLine(x, 0, x, H, gp)
    for y in range(0, H, 40): c.drawLine(0, y, W, y, gp)
    fork_mark(c, 76, 112, 1.0)
    text(c, 'SPLITPOINT', 112, 124, 30, hexc(PAPER), 'sg', spacing=4)
    text(c, 'SIADH · DI · POLYDIPSIA', W - 60, 122, 22, hexc(NEU), 'ins', 'right', spacing=1)
    c.drawRect(skia.Rect.MakeLTRB(60, 160, 60 + 960 * clamp(t / DUR), 164), paint(hexc(YEL, 0.8)))
    c.drawRect(skia.Rect.MakeLTRB(60 + 960 * clamp(t / DUR), 160, 1020, 164), paint(hexc(PAPER, 0.10)))
    for name, a, b in SCENES:
        if t < a - 1e-6 or t >= b + XF: continue
        alpha = (ease(prog(t, a, a + XF)) if a > 0 else 1.0) * (1 - ease(prog(t, b, b + XF)))
        if alpha <= 0: continue
        c.saveLayerAlpha(None, int(255 * alpha)); FN[name](c, t); c.restore()
    caption(c, t)
    return surf.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType)

if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'stills':
        for ts in sys.argv[2:]:
            skia.Image.fromarray(frame(float(ts)), colorType=skia.kRGBA_8888_ColorType).save(f'v2_{ts}.png')
        sys.exit()
    n = int(DUR * FPS)
    ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', f'{W}x{H}', '-r', str(FPS),
                           '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', 'v2_silent.mp4'],
                          stdin=subprocess.PIPE)
    for i in range(n): ff.stdin.write(frame(i / FPS).tobytes())
    ff.stdin.close(); ff.wait(); print('done', n, DUR)
