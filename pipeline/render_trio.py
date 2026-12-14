import skia, json, math, subprocess, sys
import render_light as R
from render_light import (hexc, clamp, prog, ease, eout, back, lerp, paint, font, tw, text, pop, arrow_up,
                          card, pill, box, vline, adh_badge, gate, drop, fork_mark, header)
import compare3

W, H, FPS = 1080, 1920, 30
PAPER, INK, BG, NEU, TEAL, CORAL, YEL, YEL_T = R.PAPER, R.INK, R.BG, R.NEU, R.TEAL, R.CORAL, R.YEL, R.YEL_T
PP = '#5B57D1'
ROWS = json.load(open('timing_trio.json')); P = {r['id']: r for r in ROWS}
def t0(k): return P[k]['t0']
def t1(k): return P[k]['t1']
END_Q = t1('q7')
T_SAVE = END_Q + 0.9
T_END = T_SAVE + 4.4
DUR = round(T_END + 3.4, 2)
T_LANES = t0('a1') - 0.05
T_FREEZE = t0('x1')
T_CHIME = t0('x2') + 0.35
T_SHUT_D = t0('d1') + 1.2
T_CLOSE_P = t0('p3') + 0.6
SCENES = [('lanes', 0.0, t0('m1') - 0.45), ('mirror', t0('m1') - 0.45, t0('w1') - 0.3),
          ('test', t0('w1') - 0.3, t0('t1') - 0.3), ('stems', t0('t1') - 0.3, t0('n1') - 0.3),
          ('next', t0('n1') - 0.3, t0('q1') - 0.3), ('q', t0('q1') - 0.3, T_SAVE), ('save', T_SAVE, T_END),
          ('end', T_END, DUR + 1)]
XF = 0.35

COLS = [dict(name='SIADH', col=TEAL, x0=30), dict(name='DI', col=CORAL, x0=380), dict(name='PRIMARY POLYDIPSIA', col=PP, x0=730)]
CW = 320
for c_ in COLS: c_['cx'] = c_['x0'] + CW / 2; c_['x1'] = c_['x0'] + CW
PY0, PY1, TUB0, TUB1, CEL1, VES1 = 470, 1330, 640, 750, 1000, 1100
GATE_Y = R.GATE_Y  # 750

def col_pill(c, i, y=534, k=1.0):
    col = COLS[i]
    if i == 2: pill(c, col['cx'], y, 'PRIMARY POLYDIPSIA', 21, col['col'], h=54, padx=16)
    else: pill(c, col['cx'], y, col['name'], 40, col['col'])

def tap(c, x, y, s=1.0, a=1.0):
    c.save(); c.translate(x, y); c.scale(s, s)
    body = paint(hexc('#8C96A8', a))
    c.drawRoundRect(skia.Rect.MakeLTRB(-60, -14, 10, 10), 8, 8, body)
    c.drawRoundRect(skia.Rect.MakeLTRB(-6, -14, 18, 34), 8, 8, body)
    c.drawRoundRect(skia.Rect.MakeLTRB(-40, -34, -20, -14), 4, 4, body)
    c.drawRoundRect(skia.Rect.MakeLTRB(-56, -42, -4, -32), 5, 5, body)
    c.restore()

SPEED, PERIOD = 230.0, 0.30
def drops3(c, col, t, start, close):
    x0, x1, cx = col['x0'], col['x1'], col['cx']
    tub_y, ves_y = (TUB0 + TUB1) / 2, (CEL1 + VES1) / 2
    to_gate = cx - (x0 - 10)
    for i in range(max(0, int((t - 4.0) / PERIOD)), int(t / PERIOD) + 1):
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

TAPX = lambda: COLS[2]['x0'] + 84
TAPY = 930
def tap_drops(c, t, start):
    if t < start: return
    for i in range(int((t - start) / 0.22) + 1):
        age = t - start - i * 0.22
        if age < 0 or age > 0.6: continue
        y = TAPY + 40 + age * 240
        drop(c, TAPX() + 6, y, 1.0, 9)

def readout(c, col, rows, t):
    y = 1178
    for i, (tt, s, colr, size, face) in enumerate(rows):
        k = eout(prog(t, tt, tt + 0.35))
        if k > 0: text(c, s, col['x0'] + 20 + (1 - k) * 16, y, size, hexc(colr, k), face)
        y += 46 if i == 0 else 38

def lane3(c, i, t, tf, act, open_amt, frozen, gscale=1.0):
    col = COLS[i]; x0, x1, cx, cc = col['x0'], col['x1'], col['cx'], col['col']
    rect = skia.Rect.MakeLTRB(x0, PY0, x1, PY1)
    c.drawRoundRect(rect, 26, 26, paint(hexc('#14213A', 0.10), blur=14)); c.drawRoundRect(rect, 26, 26, paint(hexc('#FFFFFF')))
    c.drawRoundRect(rect, 26, 26, paint(hexc(cc, 0.35 + 0.65 * act), 'stroke', 3))
    col_pill(c, i)
    c.save(); c.clipRRect(skia.RRect.MakeRectXY(rect, 26, 26), True)
    c.drawRect(skia.Rect.MakeLTRB(x0, TUB0, x1, TUB1), paint(hexc('#DCEBFA')))
    text(c, 'URINE', x0 + 18, TUB0 - 14, 19, hexc(NEU), 'ins', spacing=2)
    c.drawRect(skia.Rect.MakeLTRB(x0, TUB1, x1, CEL1), paint(hexc(R.CELL)))
    c.drawLine(x0, TUB1, x1, TUB1, paint(hexc(PAPER, 0.35), 'stroke', 3, cap=False))
    c.drawLine(x0, CEL1, x1, CEL1, paint(hexc(PAPER, 0.15), 'stroke', 2, cap=False))
    text(c, 'CELL', x0 + 18, CEL1 - 18, 18, hexc(NEU), 'ins', spacing=2)
    c.drawRect(skia.Rect.MakeLTRB(x0, CEL1, x1, VES1), paint(hexc(R.VESSEL)))
    text(c, 'BLOOD', x0 + 18, VES1 - 16, 19, hexc('#B04A5A'), 'ins', spacing=2)
    start = t0('a2') - 0.9
    drops3(c, col, tf, start, (1e9, T_SHUT_D, T_CLOSE_P)[i])
    if i == 2: tap_drops(c, tf, t0('p2') + 0.4)
    c.restore()
    bx, by = x1 - 42, (CEL1 + VES1) / 2
    landed = t >= t0('a2') - 0.1
    if landed:
        if i == 0:
            on = ease(prog(t, t0('s1') + 0.2, t0('s1') + 0.6))
            adh_badge(c, bx, by, TEAL, glow=on * ((0.6 + 0.4 * math.sin(tf * 6)) if not frozen else 1), s=0.6)
            if on > 0: text(c, 'ADH stuck ON', x1 - 14, CEL1 - 18, 20, hexc(TEAL, on), 'ins', 'right')
        elif i == 1:
            off = ease(prog(t, t0('d1') + 0.3, t0('d1') + 0.7))
            adh_badge(c, bx, by, CORAL, off=off, s=0.6)
            if off > 0: text(c, 'no ADH effect', x1 - 14, CEL1 - 18, 20, hexc(CORAL, off), 'ins', 'right')
        else:
            off = ease(prog(t, t0('p3') + 0.2, t0('p3') + 0.7))
            c.saveLayerAlpha(None, int(255 * (1 - 0.55 * off)))
            adh_badge(c, bx, by, R.lerp_col(PP, '#9AA5B8', off), s=0.6); c.restore()
            if off > 0: text(c, 'ADH off, correctly', x1 - 14, CEL1 - 18, 19, hexc(PP, off), 'ins', 'right')
    if i == 2:
        tk = back(prog(t, t0('p2') + 0.1, t0('p2') + 0.45))
        if tk > 0: tap(c, TAPX(), TAPY, tk)
    gate(c, cx, open_amt, gscale)
    if i == 0:
        readout(c, col, [(t0('s1') + 0.6, 'Gate stuck OPEN', TEAL, 30, 'sg'), (t0('s3'), 'Urine: concentrated', PAPER, 25, 'ins'),
                         (t0('s3') + 1.0, 'Blood: diluted', PAPER, 25, 'ins'), (t0('s4'), 'Na low', TEAL, 25, 'ins')], t)
    elif i == 1:
        readout(c, col, [(t0('d1') + 0.6, 'Gate stuck SHUT', CORAL, 30, 'sg'), (t0('d3'), 'Urine: dilute, litres', PAPER, 25, 'ins'),
                         (t0('d4'), 'Na high if no water', CORAL, 25, 'ins')], t)
    else:
        readout(c, col, [(t0('p1') + 0.9, 'Gate works', PP, 30, 'sg'), (t0('p3') + 1.4, 'Urine: dilute, litres', PAPER, 25, 'ins'),
                         (t0('p4'), 'Na low-normal', PP, 25, 'ins')], t)

def scene_lanes(c, t):
    tf = min(t, T_FREEZE); frozen = t >= T_FREEZE
    lanes_in = ease(prog(t, T_LANES, T_LANES + 0.4)); move = ease(prog(t, T_LANES - 0.45, T_LANES))
    tint = 1 - lanes_in
    if tint > 0:
        a = ease(prog(t, 0, 0.4)) * tint
        for j, cc in enumerate((TEAL, CORAL, PP)):
            c.drawRect(skia.Rect.MakeLTRB(j * W / 3, 180, (j + 1) * W / 3, H), paint(hexc(cc, 0.07 * a)))
    l1 = back(prog(t, t0('h1'), t0('h1') + 0.35)); l2 = back(prog(t, t0('h2'), t0('h2') + 0.35))
    size = lerp(96, 56, move); y1 = lerp(720, 312, move); y2 = lerp(830, 382, move)
    if l1 > 0:
        c.save(); c.translate(W / 2, y1); c.scale(l1, l1)
        f = font('sg', size); parts = [('Three ', PAPER), ('patients.', PAPER)]
        text(c, 'Three patients.', 0, 0, size, hexc(PAPER), 'sg', 'center'); c.restore()
    if l2 > 0:
        c.save(); c.translate(W / 2, y2); c.scale(l2, l2)
        f = font('sg', size); segs = [('One ', TEAL), ('water ', CORAL), ('gate.', PP)]
        wsum = sum(f.measureText(s) for s, _ in segs); x = -wsum / 2
        for s, cc in segs: c.drawString(s, x, 0, f, paint(hexc(cc))); x += f.measureText(s)
        c.restore()
    el = back(prog(t, t0('h3'), t0('h3') + 0.35)) * (1 - move)
    if el > 0:
        pop(c, W / 2, 990, el, lambda: (pill(c, 0, 0, 'EXAM LENS', 34, YEL, PAPER),
                                        text(c, 'how the question tells them apart', 0, 74, 34, hexc(NEU), 'ins', 'center')))
    if lanes_in > 0:
        ob = ease(prog(t, t0('a2') - 0.2, t0('a2') + 0.3))
        opens = [ob, ob if t < T_SHUT_D else 1 - ease(prog(t, T_SHUT_D, T_SHUT_D + 0.25)),
                 ob if t < T_CLOSE_P else 1 - ease(prog(t, T_CLOSE_P, T_CLOSE_P + 0.8))]
        phase = 0 if t < t0('s1') - 0.1 else 1 if t < t0('d1') - 0.1 else 2 if t < t0('p1') - 0.1 else 3 if t < T_FREEZE else 4
        acts = [1.0] * 3 if phase in (0, 4) else [1.0 if j == phase - 1 else 0.35 for j in range(3)]
        pp_ = prog(t, T_SHUT_D, T_SHUT_D + 0.4)
        pulse = 1 + 0.18 * math.sin(pp_ * math.pi) if 0 < pp_ < 1 else 1.0
        for j in range(3):
            c.saveLayerAlpha(None, int(255 * clamp(lanes_in * (0.45 + 0.55 * acts[j]))))
            lane3(c, j, t, tf, acts[j], opens[j], frozen, pulse if j == 1 else 1.0)
            c.restore()
    if T_LANES <= t < t0('a2') + 0.2:
        ap = back(prog(t, t0('a1') + 0.1, t0('a1') + 0.45)); sp = ease(prog(t, t0('a1') + 1.4, t0('a2') - 0.1))
        by = (CEL1 + VES1) / 2
        if sp <= 0:
            adh_badge(c, W / 2, 1220, YEL, glow=0.6, s=1.2 * ap)
            text(c, 'ADH  >  V2 receptor  >  aquaporin-2', W / 2, 1305, 26, hexc(PAPER, ap), 'ins', 'center')
        elif sp < 1:
            for j, cc in enumerate((TEAL, CORAL, PP)):
                adh_badge(c, lerp(W / 2, COLS[j]['x1'] - 42, sp), lerp(1220, by, sp), cc, s=lerp(1.2, 0.6, sp))
    if frozen:
        k = ease(prog(t, T_FREEZE, T_FREEZE + 0.35))
        c.drawRect(skia.Rect.MakeLTRB(0, 450, W, 1350), paint(hexc(BG, 0.74 * k)))
        hls = [ease(prog(t, T_FREEZE + 0.1, T_FREEZE + 0.5)), ease(prog(t, T_FREEZE + 1.0, T_FREEZE + 1.4)),
               ease(prog(t, T_FREEZE + 1.9, T_FREEZE + 2.3))]
        for j, (st, lab) in enumerate(((1.0, 'OPEN'), (0.0, 'SHUT'), (0.0, 'WORKS'))):
            sc = lerp(1.0, 1.22, eout(hls[j]))
            if hls[j] > 0 or True:
                gate(c, COLS[j]['cx'], st, sc, hls[j])
                text(c, lab, COLS[j]['cx'], GATE_Y - 100, 32, hexc(COLS[j]['col'], hls[j]), 'sg', 'center')
        tk = ease(prog(t, T_FREEZE + 2.8, T_FREEZE + 3.2))
        tap(c, TAPX(), TAPY, 1.0)
        if tk > 0:
            r = skia.Rect.MakeLTRB(TAPX() - 80, TAPY - 60, TAPX() + 40, TAPY + 60)
            c.drawRoundRect(r, 20, 20, paint(hexc(YEL, 0.35 * tk), blur=16)); c.drawRoundRect(r, 20, 20, paint(hexc(YEL, tk), 'stroke', 5))
            text(c, 'TAP ON', TAPX() - 20, TAPY + 100, 28, hexc(PP, tk), 'sg', 'center')
        e = ease(prog(t, t0('x2') - 0.5, T_CHIME - 0.05))
        ys, yb, gy = 1290, 1010, GATE_Y + 64
        paths = []
        stem = skia.Path(); stem.moveTo(W / 2, ys); stem.lineTo(W / 2, yb); paths.append((stem, clamp(e / 0.4)))
        for j in range(3):
            cx = COLS[j]['cx']; p = skia.Path(); p.moveTo(W / 2, yb)
            if j == 1: p.lineTo(W / 2, gy + 10)
            else:
                ex = cx + (40 if j == 0 else -40)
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
            text(c, 'Gate open · Gate shut · Tap on', W / 2, 1530, 36, hexc(PAPER, ease(prog(t, T_CHIME + 0.2, T_CHIME + 0.6))), 'ins', 'center')
        if T_CHIME <= t < T_CHIME + 0.12:
            c.drawRect(skia.Rect.MakeLTRB(0, 0, W, H), paint(hexc(YEL, 0.10 * (1 - (t - T_CHIME) / 0.12))))

def three_cards(c, k, y0=470, y1=1290, acts=(1, 1, 1)):
    for j, col in enumerate(COLS):
        card(c, col['x0'], y0, col['x1'], y1, col['col'], a=k * (0.45 + 0.55 * acts[j]))
        if k > 0:
            c.saveLayerAlpha(None, int(255 * k * (0.5 + 0.5 * acts[j]))); col_pill(c, j, y0 + 64); c.restore()

def scene_mirror(c, t):
    s = t0('m1') - 0.45
    header(c, t, s, 'THE MIRROR RULE', 'Read the urine, predict the blood')
    k = eout(prog(t, s + 0.1, s + 0.5))
    pp_act = ease(prog(t, t0('m3') - 0.2, t0('m3') + 0.2))
    three_cards(c, k, acts=(1, 1, 0.4 + 0.6 * pp_act))
    data = [  # (col, urine(word, down), blood(word, sub, down), appear time)
        (0, ('concentrated', False), ('diluted', 'Na low', True), t0('m2')),
        (1, ('dilute', True), ('concentrated', 'Na high', False), t0('m2') + 0.8),
        (2, ('dilute', True), ('diluted', 'Na low-normal', True), t0('m3') + 0.6)]
    for j, (uw, ud), (bw, bs, bd), tt in data:
        col = COLS[j]; cc = col['col']
        for (label, y, word, sub, down, delay) in (('URINE', 720, uw, None, ud, 0), ('BLOOD', 1000, bw, bs, bd, 0.5)):
            kk = back(prog(t, tt + delay, tt + delay + 0.4))
            def draw(label=label, word=word, sub=sub, down=down, cc=cc):
                text(c, label, 0, -70, 24, hexc(NEU), 'ins', 'center', spacing=3)
                arrow_up(c, 0, 20, 84, hexc(cc), down)
                text(c, word, 0, 126, 32, hexc(PAPER), 'sg', 'center')
                if sub: text(c, sub, 0, 166, 27, hexc(cc), 'ins', 'center')
            pop(c, col['cx'], y, kk, draw)
    # mirror line between SIADH and DI
    ml = ease(prog(t, t0('m2') + 0.2, t0('m2') + 0.8))
    if ml > 0: c.drawLine(365, 520, 365, 520 + 740 * ml, paint(hexc(YEL), 'stroke', 5))
    # broken mirror between DI and PP
    bk = ease(prog(t, t0('m3') + 0.2, t0('m3') + 0.8))
    if bk > 0:
        p = skia.Path(); p.moveTo(715, 520)
        pts = [(715, 700), (703, 760), (727, 820), (705, 880), (725, 940), (715, 1000), (715, 1260)]
        for x, y in pts: p.lineTo(x, y)
        pm = skia.PathMeasure(p, False); out = skia.Path(); pm.getSegment(0, pm.getLength() * bk, out, True)
        pnt = paint(hexc(YEL), 'stroke', 5); pnt.setPathEffect(skia.DashPathEffect.Make([18, 12], 0))
        c.drawPath(out, pnt)
    fk = back(prog(t, t0('m4') + 0.2, t0('m4') + 0.6))
    if fk > 0:
        pop(c, COLS[2]['cx'], 1232, fk, lambda: pill(c, 0, 0, 'BOTH DILUTE', 28, PP))
    if ml > 0.9:
        a = ease(prog(t, t0('m2') + 0.9, t0('m2') + 1.3))
        c.drawRoundRect(skia.Rect.MakeLTRB(130, 1206, 600, 1258), 26, 26, paint(hexc(YEL, a)))
        text(c, 'mirror images', 365, 1242, 28, hexc(PAPER, a), 'sg', 'center')

def scene_test(c, t):
    s = t0('w1') - 0.3
    header(c, t, s, 'DI OR POLYDIPSIA?', 'The water deprivation test')
    b = lambda tt: back(prog(t, tt, tt + 0.4))
    box(c, W / 2, 520, 520, 92, 'Polyuria, dilute urine', None, PAPER, b(t0('w1') + 0.2))
    vline(c, W / 2, 566, 620, PAPER, ease(prog(t, t0('w1') + 2.4, t0('w1') + 2.7)))
    box(c, W / 2, 668, 520, 92, 'Water deprivation', None, YEL_T, b(t0('w1') + 2.6), fill='#FFF4D6')
    lk = ease(prog(t, t0('w2') - 0.1, t0('w2') + 0.3))
    if lk > 0:
        p = skia.Path(); p.moveTo(W / 2, 714); p.lineTo(W / 2, 740); p.lineTo(260, 740); p.lineTo(260, 800)
        c.drawPath(p, paint(hexc(PP, lk), 'stroke', 4))
    box(c, 260, 850, 400, 92, 'Urine concentrates', None, PP, b(t0('w2')))
    vline(c, 260, 896, 950, PP, ease(prog(t, t0('w2') + 0.5, t0('w2') + 0.8)))
    box(c, 260, 1010, 400, 110, 'PRIMARY', 'polydipsia', PP, b(t0('w2') + 0.7), fill='#ECEBFB', tcol=PP)
    rk = ease(prog(t, t0('w3') - 0.1, t0('w3') + 0.3))
    if rk > 0:
        p = skia.Path(); p.moveTo(W / 2, 740); p.lineTo(800, 740); p.lineTo(800, 800)
        c.drawPath(p, paint(hexc(CORAL, rk), 'stroke', 4))
    box(c, 800, 850, 400, 92, 'Urine stays dilute: DI', None, CORAL, b(t0('w3')))
    vline(c, 800, 896, 950, CORAL, ease(prog(t, t0('w4') - 0.1, t0('w4') + 0.2)))
    box(c, 800, 1000, 400, 92, 'Then desmopressin', None, YEL_T, b(t0('w4')), fill='#FFF4D6')
    bk = ease(prog(t, t0('w5') - 0.1, t0('w5') + 0.3))
    if bk > 0:
        p = skia.Path(); p.moveTo(800, 1046); p.lineTo(800, 1070); p.lineTo(680, 1070); p.lineTo(680, 1110)
        c.drawPath(p, paint(hexc(TEAL, bk), 'stroke', 4))
    if t >= t0('w6') - 0.1:
        q = skia.Path(); q.moveTo(800, 1070); q.lineTo(920, 1070); q.lineTo(920, 1110)
        c.drawPath(q, paint(hexc(CORAL, ease(prog(t, t0('w6') - 0.1, t0('w6') + 0.2))), 'stroke', 4))
    for cx, tt, l1, l2, cc in ((680, t0('w5') + 0.1, 'Concentrates', 'CENTRAL', TEAL), (920, t0('w6') + 0.1, 'No change', 'NEPHROGENIC', CORAL)):
        kk = b(tt)
        if kk > 0:
            c.saveLayerAlpha(None, int(255 * clamp(kk)))
            card(c, cx - 114, 1110, cx + 114, 1250, cc, fill='#FFFFFF', rr=18, sw=3)
            text(c, l1, cx, 1162, 25, hexc(PAPER), 'ins', 'center')
            text(c, l2, cx, 1214, 27 if l2 == 'CENTRAL' else 24, hexc(cc), 'sg', 'center'); c.restore()
    fk = eout(prog(t, t0('w6') + 0.7, t0('w6') + 1.1))
    if fk > 0: text(c, 'Deprivation separates polydipsia. Desmopressin localizes DI.', W / 2, 1300, 25, hexc(NEU, fk), 'ins', 'center')

def wrap(s, size, face, maxw):
    words, lines, line = s.split(' '), [], []
    for w in words:
        tst = ' '.join(line + [w])
        if tw(tst, size, face) > maxw and line: lines.append(' '.join(line)); line = [w]
        else: line.append(w)
    lines.append(' '.join(line)); return lines

def scene_stems(c, t):
    s = t0('t1') - 0.3
    header(c, t, s, 'HOW THE QUESTION HIDES IT', 'Classic clues in the stem')
    k = eout(prog(t, s + 0.1, s + 0.5))
    act = [1.0 if t < t0('t4') - 0.1 else 0.45, 1.0 if t0('t4') - 0.1 <= t < t0('t6') - 0.1 else 0.45, 1.0 if t >= t0('t6') - 0.1 else 0.45]
    if t < t0('t2') - 0.1: act = [1.0, 1.0, 1.0]
    three_cards(c, k, acts=act)
    items = [[(t0('t3'), 'Small cell lung cancer', 'ectopic ADH'), (t0('t3') + 1.7, 'SSRIs', 'drug'), (t0('t3') + 2.6, 'Carbamazepine', 'drug'),
              (t0('t3') + 3.8, 'Head injury', 'CNS')],
             [(t0('t5'), 'Lithium', 'nephrogenic'), (t0('t5') + 0.7, 'High calcium', 'nephrogenic'), (t0('t5') + 1.6, 'Pituitary surgery', 'central')],
             [(t0('t7'), 'Psychiatric illness', 'e.g. schizophrenia'), (t0('t7') + 1.2, 'Compulsive water drinking', 'psychogenic')]]
    for j, col in enumerate(COLS):
        y = 590
        for tt, name, tag in items[j]:
            kk = eout(prog(t, tt - 0.05, tt + 0.3))
            lines = wrap(name, 27, 'sg', 260)
            hgt = 50 + 31 * len(lines)
            if kk > 0:
                c.saveLayerAlpha(None, int(255 * kk * (0.55 + 0.45 * act[j])))
                card(c, col['x0'] + 16, y, col['x1'] - 16, y + hgt, None, fill='#EEF2F8', rr=18)
                for li, ln in enumerate(lines): text(c, ln, col['x0'] + 34, y + 38 + li * 31, 27, hexc(PAPER), 'sg')
                text(c, tag, col['x0'] + 34, y + 38 + len(lines) * 31, 22, hexc(col['col']), 'ins')
                c.restore()
            y += hgt + 16

def scene_next(c, t):
    s = t0('n1') - 0.3
    header(c, t, s, 'NEXT BEST STEP', 'What the answer choices want')
    k = eout(prog(t, s + 0.1, s + 0.5))
    three_cards(c, k)
    b = lambda tt: back(prog(t, tt, tt + 0.4))
    cx0, cx1, cx2 = COLS[0]['cx'], COLS[1]['cx'], COLS[2]['cx']
    box(c, cx0, 680, 286, 110, 'Fluid', 'restriction · first line', TEAL, b(t0('n2') + 0.4))
    vline(c, cx0, 740, 820, TEAL, ease(prog(t, t0('n3') - 0.1, t0('n3') + 0.3)))
    box(c, cx0, 890, 286, 120, 'Seizing?', 'hypertonic saline', TEAL, b(t0('n3') + 0.1))
    wk = back(prog(t, t0('n3') + 2.0, t0('n3') + 2.4))
    if wk > 0:
        def warn():
            card(c, -143, -66, 143, 66, YEL_T, fill='#FFF4D6', rr=18)
            text(c, 'Correct Na', 0, -14, 28, hexc(YEL_T), 'sg', 'center'); text(c, 'slowly', 0, 18, 28, hexc(YEL_T), 'sg', 'center')
            text(c, 'demyelination risk', 0, 50, 20, hexc(PAPER, 0.8), 'ins', 'center')
        pop(c, cx0, 1080, wk, warn)
    box(c, cx1, 680, 286, 110, 'Central', 'desmopressin', CORAL, b(t0('n4')))
    box(c, cx1, 830, 286, 130, 'Nephrogenic', 'thiazide + treat cause', CORAL, b(t0('n5') + 0.1))
    box(c, cx2, 680, 286, 110, 'Cut water', 'intake · treat cause', PP, b(t0('n6') + 0.2))
    nk = back(prog(t, t0('n6') + 1.2, t0('n6') + 1.6))
    if nk > 0:
        def avoid():
            card(c, -143, -60, 143, 60, CORAL, fill='#FDECEA', rr=18)
            text(c, 'Avoid', 0, -14, 26, hexc(CORAL), 'sg', 'center'); text(c, 'desmopressin', 0, 16, 26, hexc(CORAL), 'sg', 'center')
            text(c, 'hyponatremia risk', 0, 44, 20, hexc(PAPER, 0.8), 'ins', 'center')
        pop(c, cx2, 840, nk, avoid)

def scene_q(c, t):
    s = t0('q1') - 0.3
    k = eout(prog(t, s, s + 0.45))
    if k > 0:
        c.saveLayerAlpha(None, int(255 * k))
        pill(c, W / 2, 300, 'YOUR TURN', 40, YEL, PAPER)
        card(c, 90, 390, 990, 1080, PAPER, fill='#FFFFFF', sw=2)
        text(c, 'CASE', 140, 455, 26, hexc(NEU), 'ins', spacing=4); c.restore()
    rows = [('q2', 'History', 'schizophrenia', PAPER), ('q3', 'Urine output', '6 L/day', R.WATER), ('q4', 'Urine osm', '90 mOsm/kg', R.WATER),
            ('q5', 'Serum Na', '133 mEq/L', PP), ('q6', 'After deprivation', 'Uosm 600', YEL_T)]
    y = 545
    for pid, a, bb, cc in rows:
        rk = eout(prog(t, t0(pid) - 0.05, t0(pid) + 0.3))
        if rk > 0:
            c.saveLayerAlpha(None, int(255 * rk))
            text(c, a, 140 + (1 - rk) * 20, y, 36, hexc(PAPER), 'ins')
            text(c, bb, 940, y, 38 if pid != 'q2' else 32, hexc(cc), 'mono' if pid != 'q2' else 'ins', 'right')
            c.drawLine(140, y + 34, 940, y + 34, paint(hexc(PAPER, 0.1), 'stroke', 2, cap=False)); c.restore()
        y += 108
    qk = back(prog(t, t0('q7'), t0('q7') + 0.4))
    if qk > 0:
        def qq():
            for j, (s_, cc) in enumerate((('SIADH', TEAL), ('DI', CORAL), ('POLYDIPSIA', PP))):
                x = -320 + j * 320; w = 140 if j < 2 else 150
                c.drawRoundRect(skia.Rect.MakeLTRB(x - w, -46, x + w, 46), 46, 46, paint(hexc(cc), 'stroke', 4))
                text(c, s_, x, 14, 36 if j < 2 else 30, hexc(cc), 'sg', 'center')
        pop(c, W / 2, 1180, qk, qq)
    ak = eout(prog(t, t0('q7') + 0.8, t0('q7') + 1.1))
    if ak > 0:
        text(c, 'Answer in the comments', W / 2, 1320, 36, hexc(YEL_T, ak), 'sg', 'center')
        arrow_up(c, W / 2, 1375, 40, hexc(YEL_T, ak), True)

LINEUP = None
def scene_save(c, t):
    global LINEUP
    if LINEUP is None: LINEUP = compare3.frame().makeImageSnapshot()
    c.drawImage(LINEUP, 0, 0)
    k = back(prog(t, T_SAVE + 0.6, T_SAVE + 1.0))
    if k > 0: pop(c, W / 2, 1850, k, lambda: pill(c, 0, 0, 'SAVE THIS FOR REVISION', 32, YEL, PAPER))

def scene_end(c, t):
    k = back(prog(t, T_END, T_END + 0.5))
    def endcard():
        fork_mark(c, 0, -80, 5.0)
        text(c, 'SPLITPOINT', 0, 110, 72, hexc(PAPER), 'sg', 'center', spacing=6)
        text(c, 'Where look-alike diagnoses part ways.', 0, 170, 32, hexc(NEU), 'ins', 'center')
        c.drawRoundRect(skia.Rect.MakeLTRB(-330, 240, 330, 340), 30, 30, paint(hexc('#EEF2F8')))
        text(c, 'NEXT: PART 2', 0, 280, 24, hexc(YEL_T), 'ins', 'center', spacing=3)
        text(c, 'Central vs nephrogenic DI', 0, 322, 34, hexc(PAPER), 'sg', 'center')
    pop(c, W / 2, 760, k, endcard)

FN = {'lanes': scene_lanes, 'mirror': scene_mirror, 'test': scene_test, 'stems': scene_stems, 'next': scene_next,
      'q': scene_q, 'save': scene_save, 'end': scene_end}

CAP_COL = {'SIADH': R.CAP_TEAL, 'DI': R.CAP_CORAL, 'splitpoint': R.CAP_YEL, 'Central': R.CAP_TEAL, 'Nephrogenic': R.CAP_CORAL,
           'polydipsia': '#A9A6FF', 'Polydipsia': '#A9A6FF', 'primary': '#A9A6FF', 'Primary': '#A9A6FF'}
def caption(c, t):
    if T_CHIME - 0.05 <= t < t0('m1') - 0.1: return
    if t < t0('h3') - 0.1 or t >= T_SAVE: return
    cur = None
    for r in ROWS:
        if r['t0'] - 0.08 <= t < r['t1'] + 0.25: cur = r
    if not cur or cur['id'] in ('h1', 'h2'): return
    size, maxw = 44, 860
    lines = wrap(cur['cap'], size, 'ins', maxw)
    k = eout(prog(t, cur['t0'] - 0.08, cur['t0'] + 0.1))
    hgt = 62 * len(lines) + 40
    c.drawRoundRect(skia.Rect.MakeLTRB(70, 1385, 1010, 1385 + hgt), 26, 26, paint(hexc(R.CAP_BG, 0.92 * k)))
    f = font('ins', size); sp = f.measureText(' ')
    for i, ln in enumerate(lines):
        ws = ln.split(' '); wsum = sum(f.measureText(x) for x in ws) + sp * (len(ws) - 1)
        x = W / 2 - wsum / 2; y = 1444 + i * 62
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
    text(c, 'USMLE STEP 1 · STEP 2 CK', W - 60, 122, 22, hexc(NEU), 'ins', 'right', spacing=1)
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
            skia.Image.fromarray(frame(float(ts)), colorType=skia.kRGBA_8888_ColorType).save(f'trio_{ts}.png')
        sys.exit()
    n = int(DUR * FPS)
    ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', f'{W}x{H}', '-r', str(FPS),
                           '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', 'trio_silent.mp4'],
                          stdin=subprocess.PIPE)
    for i in range(n): ff.stdin.write(frame(i / FPS).tobytes())
    ff.stdin.close(); ff.wait(); print('done', n, DUR)
