import skia, json, math, subprocess, sys

W, H, FPS = 1080, 1920, 30
F = 'fonts/'
TF = {k: skia.Typeface.MakeFromFile(F + v) for k, v in {
    'sg': 'SG-Bold.ttf', 'sgm': 'SG-Medium.ttf', 'in': 'Inter-Regular.ttf',
    'ins': 'Inter-SemiBold.ttf', 'inb': 'Inter-Bold.ttf', 'mono': 'Mono-SemiBold.ttf'}.items()}

INK, PAPER, TEAL, CORAL, YEL, NEU = '#FFFFFF', '#14213A', '#0F9488', '#E5533F', '#F5B400', '#66728A'
BG, YEL_T = '#FAF8F4', '#B07800'
CAP_BG, CAP_TXT, CAP_TEAL, CAP_CORAL, CAP_YEL = '#14213A', '#FFFFFF', '#3FD0C2', '#FF8A7A', '#FFC93C'
WATER, CELL, VESSEL, CARD = '#3A9BE8', '#F4F0E6', '#FBE3E3', '#FFFFFF'

ROWS = json.load(open('timing_full.json'))
P = {r['id']: r for r in ROWS}
def t0(k): return P[k]['t0']
def t1(k): return P[k]['t1']
END_Q = t1('q6')
DUR = round(END_Q + 3.6, 2)
T_CHIME = t0('x1') + 0.80
T_FREEZE = t0('x1')
T_LANES = t0('a1') - 0.05
T_SHUT = t0('d1') + 1.3          # DI gate slams shut
SCENES = [  # (name, start, end) visible windows, crossfades of 0.35 s at boundaries
    ('lanes', 0.0, t0('m1') - 0.45),
    ('mirror', t0('m1') - 0.45, t0('t1') - 0.3),
    ('stems', t0('t1') - 0.3, t0('p1') - 0.3),
    ('trap', t0('p1') - 0.3, t0('n1') - 0.3),
    ('next', t0('n1') - 0.3, t0('q1') - 0.3),
    ('q', t0('q1') - 0.3, DUR + 1),
]
XF = 0.35

def hexc(h, a=1.0):
    h = h.lstrip('#')
    return skia.Color(int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), int(max(0, min(1, a)) * 255))
def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def prog(t, a, b): return clamp((t - a) / (b - a)) if b > a else float(t >= a)
def ease(x): x = clamp(x); return x * x * (3 - 2 * x)
def eout(x): x = clamp(x); return 1 - (1 - x) ** 3
def back(x):
    x = clamp(x); c1 = 1.70158; c3 = c1 + 1
    return 1 + c3 * (x - 1) ** 3 + c1 * (x - 1) ** 2
def lerp(a, b, x): return a + (b - a) * x
def lerp_col(h1, h2, x):
    a = [int(h1[i:i + 2], 16) for i in (1, 3, 5)]; b = [int(h2[i:i + 2], 16) for i in (1, 3, 5)]
    return '#' + ''.join('%02X' % int(lerp(a[i], b[i], clamp(x))) for i in range(3))

def paint(col, style='fill', sw=0, blur=0, cap=True):
    p = skia.Paint(AntiAlias=True); p.setColor(col)
    if style == 'stroke':
        p.setStyle(skia.Paint.kStroke_Style); p.setStrokeWidth(sw)
        if cap: p.setStrokeCap(skia.Paint.kRound_Cap); p.setStrokeJoin(skia.Paint.kRound_Join)
    if blur: p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur))
    return p

def font(face, size): return skia.Font(TF[face], size)
def tw(s, size, face='ins'): return font(face, size).measureText(s)

def text(c, s, x, y, size, col, face='ins', align='left', spacing=0):
    f = font(face, size)
    if spacing:
        w = sum(f.measureText(ch) for ch in s) + spacing * (len(s) - 1)
        cx = x - (w / 2 if align == 'center' else (w if align == 'right' else 0))
        for ch in s:
            c.drawString(ch, cx, y, f, paint(col)); cx += f.measureText(ch) + spacing
        return w
    w = f.measureText(s)
    if align == 'center': x -= w / 2
    elif align == 'right': x -= w
    c.drawString(s, x, y, f, paint(col)); return w

def pop(c, x, y, k, fn):
    """draw fn() scaled by k (0..1+) around (x,y), with alpha k."""
    if k <= 0: return
    c.save(); c.translate(x, y); c.scale(k, k)
    c.saveLayerAlpha(None, int(255 * clamp(k))); fn(); c.restore(); c.restore()

def arrow_up(c, x, y, s, col, down=False):
    """vertical arrow glyph centred at x, baseline region around y."""
    d = 1 if down else -1
    c.drawLine(x, y - d * s * 0.5, x, y + d * s * 0.5, paint(col, 'stroke', s * 0.16))
    p = skia.Path(); p.moveTo(x - s * 0.32, y + d * s * 0.16); p.lineTo(x, y + d * s * 0.52); p.lineTo(x + s * 0.32, y + d * s * 0.16)
    c.drawPath(p, paint(col, 'stroke', s * 0.16))

def check(c, x, y, s, col):
    p = skia.Path(); p.moveTo(x - s * 0.5, y); p.lineTo(x - s * 0.15, y + s * 0.35); p.lineTo(x + s * 0.5, y - s * 0.4)
    c.drawPath(p, paint(col, 'stroke', s * 0.18))

def card(c, l, tp, r, b, col=None, fill=CARD, a=1.0, rr=26, sw=3):
    rect = skia.Rect.MakeLTRB(l, tp, r, b)
    if fill == CARD: c.drawRoundRect(rect, rr, rr, paint(hexc('#14213A', 0.10 * a), blur=14))
    c.drawRoundRect(rect, rr, rr, paint(hexc(fill, a)))
    if col: c.drawRoundRect(rect, rr, rr, paint(hexc(col, a), 'stroke', sw))

def pill(c, cx, y, s, size, bg, fg=INK, face='sg', padx=26, h=None):
    w = tw(s, size, face) + padx * 2; h = h or size * 1.45
    c.drawRoundRect(skia.Rect.MakeLTRB(cx - w / 2, y - h / 2, cx + w / 2, y + h / 2), h / 2, h / 2, paint(hexc(bg)))
    text(c, s, cx, y + size * 0.36, size, hexc(fg), face, 'center')
    return w

def header(c, t, start, title, sub=None, col=YEL_T):
    k = eout(prog(t, start, start + 0.45))
    if k <= 0: return
    y = lerp(330, 312, k)
    text(c, title, W / 2, y, 58, hexc(col, k), 'sg', 'center', spacing=1)
    if sub: text(c, sub, W / 2, y + 62, 32, hexc(PAPER, 0.8 * k), 'ins', 'center')

# ---------------- shared lane schematic ----------------
LANES = {'L': dict(x0=40, x1=510, col=TEAL, name='SIADH'), 'R': dict(x0=570, x1=1040, col=CORAL, name='DI')}
for v in LANES.values(): v['cx'] = (v['x0'] + v['x1']) / 2
PY0, PY1 = 470, 1330
TUB0, TUB1 = 640, 750
CEL1, VES1 = 1000, 1100
GATE_Y = TUB1

def fork_mark(c, x, y, s=1.0, a=1.0):
    c.save(); c.translate(x, y); c.scale(s, s)
    c.drawLine(0, 22, 0, 2, paint(hexc(PAPER, a), 'stroke', 6))
    for sx, col in ((-1, TEAL), (1, CORAL)):
        p = skia.Path(); p.moveTo(0, 2); p.cubicTo(0, -8, 14 * sx, -10, 18 * sx, -22)
        c.drawPath(p, paint(hexc(col, a), 'stroke', 6))
    c.drawCircle(0, 2, 6, paint(hexc(YEL, a)))
    c.restore()

def adh_badge(c, x, y, ring, glow=0.0, off=0.0, s=1.0):
    c.save(); c.translate(x, y); c.scale(s, s)
    r = 40; hexp = skia.Path()
    for i in range(6):
        ang = math.pi / 6 + i * math.pi / 3
        px, py = r * math.cos(ang), r * math.sin(ang)
        hexp.moveTo(px, py) if i == 0 else hexp.lineTo(px, py)
    hexp.close()
    if glow > 0: c.drawPath(hexp, paint(hexc(ring, 0.55 * glow), blur=16))
    c.drawPath(hexp, paint(hexc(INK)))
    c.drawPath(hexp, paint(hexc(lerp_col(ring, NEU, off)), 'stroke', 4))
    text(c, 'ADH', 0, 10, 26, hexc(NEU if off > 0.5 else PAPER, 1 - 0.4 * off), 'sg', 'center')
    if off > 0:
        k = eout(off); c.drawLine(-34 * k, 34 * k, 34 * k, -34 * k, paint(hexc(CORAL), 'stroke', 6))
    c.restore()

def gate(c, cx, open_amt, scale=1.0, hl=0.0):
    c.save(); c.translate(cx, GATE_Y); c.scale(scale, scale)
    if hl > 0:
        r = skia.Rect.MakeLTRB(-70, -66, 70, 66)
        c.drawRoundRect(r, 24, 24, paint(hexc(YEL, 0.35 * hl), blur=18))
        c.drawRoundRect(r, 24, 24, paint(hexc(YEL, hl), 'stroke', 5))
    pl = paint(hexc(WATER))
    c.drawRoundRect(skia.Rect.MakeLTRB(-46, -48, -16, 48), 12, 12, pl)
    c.drawRoundRect(skia.Rect.MakeLTRB(16, -48, 46, 48), 12, 12, pl)
    dy = -lerp(0, 92, ease(open_amt))
    c.save(); c.clipRect(skia.Rect.MakeLTRB(-18, -48, 18, 48))
    c.drawRect(skia.Rect.MakeLTRB(-16, -46 + dy, 16, 46 + dy), paint(hexc('#5D6B82')))
    for i in range(4):
        yy = -30 + i * 20 + dy; c.drawLine(-12, yy, 12, yy, paint(hexc(INK, 0.6), 'stroke', 3))
    c.restore()
    if open_amt > 0.6:
        a = (open_amt - 0.6) / 0.4
        c.drawLine(0, -30, 0, 22, paint(hexc(PAPER, 0.85 * a), 'stroke', 5))
        p = skia.Path(); p.moveTo(-10, 12); p.lineTo(0, 26); p.lineTo(10, 12)
        c.drawPath(p, paint(hexc(PAPER, 0.85 * a), 'stroke', 5))
    c.restore()

def drop(c, x, y, a=1.0, r=11):
    p = skia.Path(); p.moveTo(x, y - r * 1.6)
    p.cubicTo(x + r * 0.9, y - r * 0.5, x + r, y + r * 0.2, x, y + r)
    p.cubicTo(x - r, y + r * 0.2, x - r * 0.9, y - r * 0.5, x, y - r * 1.6)
    c.drawPath(p, paint(hexc(WATER, a)))

SPEED, PERIOD = 230.0, 0.30
def drops(c, L, t, start, through_until):
    """drops born after `start`; a drop is absorbed through the gate if it reaches the gate before `through_until`."""
    x0, x1, cx = L['x0'], L['x1'], L['cx']
    tub_y, ves_y = (TUB0 + TUB1) / 2, (CEL1 + VES1) / 2
    to_gate = cx - (x0 - 10)
    for i in range(max(0, int((t - 4.5) / PERIOD)), int(t / PERIOD) + 1):
        born = i * PERIOD; age = t - born
        if age < 0 or born < start: continue
        jit = ((i * 37) % 11 - 5) * 3.0; d = age * SPEED
        absorbed = born + to_gate / SPEED < through_until
        if absorbed:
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

def readout(c, L, rows, t):
    """rows: list of (time, text, color, size, face)"""
    y = 1180
    for i, (tt, s, col, size, face) in enumerate(rows):
        k = eout(prog(t, tt, tt + 0.35))
        if k > 0:
            text(c, s, L['x0'] + 26 + (1 - k) * 20, y, size, hexc(col, k), face)
        y += 46 if i == 0 else 40

def lane(c, key, t, tf, act, open_amt, adh_on, adh_off, frozen, gscale=1.0):
    L = LANES[key]; x0, x1, cx, col = L['x0'], L['x1'], L['cx'], L['col']
    rect = skia.Rect.MakeLTRB(x0, PY0, x1, PY1)
    c.drawRoundRect(rect, 28, 28, paint(hexc('#14213A', 0.10), blur=14)); c.drawRoundRect(rect, 28, 28, paint(hexc('#FFFFFF')))
    c.drawRoundRect(rect, 28, 28, paint(hexc(col, 0.35 + 0.65 * act), 'stroke', 3))
    pw = 200 if key == 'L' else 130
    c.drawRoundRect(skia.Rect.MakeLTRB(cx - pw / 2, 498, cx + pw / 2, 570), 36, 36, paint(hexc(col)))
    text(c, L['name'], cx, 552, 48, hexc(INK), 'sg', 'center')
    c.save(); c.clipRRect(skia.RRect.MakeRectXY(rect, 28, 28), True)
    c.drawRect(skia.Rect.MakeLTRB(x0, TUB0, x1, TUB1), paint(hexc('#DCEBFA')))
    text(c, 'URINE SIDE', x0 + 20, TUB0 - 14, 20, hexc(NEU), 'ins', spacing=2)
    c.drawRect(skia.Rect.MakeLTRB(x0, TUB1, x1, CEL1), paint(hexc(CELL)))
    c.drawLine(x0, TUB1, x1, TUB1, paint(hexc(PAPER, 0.5), 'stroke', 3, cap=False))
    c.drawLine(x0, CEL1, x1, CEL1, paint(hexc(PAPER, 0.25), 'stroke', 2, cap=False))
    text(c, 'Collecting duct cell', x0 + 20, CEL1 - 20, 22, hexc(NEU), 'in')
    c.drawRect(skia.Rect.MakeLTRB(x0, CEL1, x1, VES1), paint(hexc(VESSEL)))
    text(c, 'BLOOD', x0 + 20, VES1 - 18, 20, hexc('#B04A5A'), 'ins', spacing=2)
    flow_start = t0('a2') - 0.9
    if key == 'L': drops(c, L, tf, flow_start, 1e9)
    else: drops(c, L, tf, flow_start, T_SHUT)
    c.restore()
    # ADH badge sits in the blood band (it arrives from the circulation)
    bx, by = x1 - 52, (CEL1 + VES1) / 2
    if adh_on >= 0:
        gl = adh_on * ((0.6 + 0.4 * math.sin(tf * 6)) if not frozen else 1)
        adh_badge(c, bx, by, col, glow=gl, off=adh_off, s=0.72)
    if key == 'L' and adh_on > 0: text(c, 'ADH stuck ON', x1 - 20, CEL1 - 20, 24, hexc(TEAL, adh_on), 'ins', 'right')
    if key == 'R' and adh_off > 0: text(c, 'no ADH effect', x1 - 20, CEL1 - 20, 24, hexc(CORAL, adh_off), 'ins', 'right')
    gate(c, cx, open_amt, gscale)
    if key == 'L':
        readout(c, L, [(t0('s1') + 0.6, 'Gate stuck OPEN', TEAL, 36, 'sg'),
                       (t0('s3'), 'Urine: concentrated', PAPER, 27, 'ins'),
                       (t0('s4'), 'Blood: diluted', PAPER, 27, 'ins'),
                       (t0('s5'), 'Na low · euvolemic', TEAL, 27, 'ins')], t)
    else:
        readout(c, L, [(t0('d1') + 0.6, 'Gate stuck SHUT', CORAL, 36, 'sg'),
                       (t0('d3'), 'Urine: dilute, litres', PAPER, 27, 'ins'),
                       (t0('d4'), 'Na high if no water', CORAL, 27, 'ins')], t)

def scene_lanes(c, t):
    tf = min(t, T_FREEZE); frozen = t >= T_FREEZE
    lanes_in = ease(prog(t, T_LANES, T_LANES + 0.4))
    move = ease(prog(t, T_LANES - 0.45, T_LANES))
    tint = 1 - lanes_in
    if tint > 0:
        a = ease(prog(t, 0.0, 0.4)) * tint
        c.drawRect(skia.Rect.MakeLTRB(0, 180, W / 2, H), paint(hexc(TEAL, 0.07 * a)))
        c.drawRect(skia.Rect.MakeLTRB(W / 2, 180, W, H), paint(hexc(CORAL, 0.07 * a)))
        ln = ease(prog(t, 0.0, 0.45))
        c.drawLine(W / 2, 180, W / 2, 180 + (H - 180) * ln, paint(hexc(PAPER, 0.25 * tint), 'stroke', 2, cap=False))
    # hook title
    l1 = back(prog(t, t0('h1'), t0('h1') + 0.35)); l2 = back(prog(t, t0('h2'), t0('h2') + 0.35))
    size = lerp(96, 56, move); y1 = lerp(740, 312, move); y2 = lerp(850, 382, move)
    if l1 > 0:
        c.save(); c.translate(W / 2, y1); c.scale(l1, l1)
        text(c, 'Same hormone.', 0, 0, size, hexc(PAPER), 'sg', 'center'); c.restore()
    if l2 > 0:
        c.save(); c.translate(W / 2, y2); c.scale(l2, l2)
        f = font('sg', size); w1 = f.measureText('Opposite '); w2 = f.measureText('failure.')
        c.drawString('Opposite ', -(w1 + w2) / 2, 0, f, paint(hexc(TEAL)))
        c.drawString('failure.', -(w1 + w2) / 2 + w1, 0, f, paint(hexc(CORAL))); c.restore()
    # exam lens tag during h3
    el = back(prog(t, t0('h3'), t0('h3') + 0.35)) * (1 - move)
    if el > 0:
        pop(c, W / 2, 990, el, lambda: (pill(c, 0, 0, 'EXAM LENS', 34, YEL, PAPER),
                                        text(c, 'how the question tests it', 0, 74, 34, hexc(PAPER, 0.85), 'ins', 'center')))
    # ADH: one badge appears (a1) and splits into both lanes' blood
    if T_LANES <= t < t0('a2') + 0.2:
        ap = back(prog(t, t0('a1') + 0.1, t0('a1') + 0.45))
        sp = ease(prog(t, t0('a1') + 1.4, t0('a2') - 0.1))
        bxL, bxR, by = LANES['L']['x1'] - 52, LANES['R']['x1'] - 52, (CEL1 + VES1) / 2
        if sp <= 0:
            adh_badge(c, W / 2, 1210, YEL, glow=0.6, s=1.2 * ap)
            text(c, 'ADH  >  V2 receptor  >  aquaporin-2', W / 2, 1300, 26, hexc(PAPER, ap), 'ins', 'center')
        elif sp < 1:
            adh_badge(c, lerp(W / 2, bxL, sp), lerp(1210, by, sp), TEAL, s=lerp(1.2, 0.72, sp))
            adh_badge(c, lerp(W / 2, bxR, sp), lerp(1210, by, sp), CORAL, s=lerp(1.2, 0.72, sp))
    if lanes_in > 0:
        landed = t >= t0('a2') - 0.1
        open_both = ease(prog(t, t0('a2') - 0.2, t0('a2') + 0.3))
        openL = open_both
        openR = open_both if t < T_SHUT else 1 - ease(prog(t, T_SHUT, T_SHUT + 0.25))
        in_siadh = t >= t0('s1') - 0.1; in_di = t >= t0('d1') - 0.1; in_split = t >= T_FREEZE
        actL = 1.0 if (in_siadh and not in_di) or in_split or not in_siadh else 0.35
        actR = 1.0 if in_di or not in_siadh else 0.35
        onL = ease(prog(t, t0('s1') + 0.2, t0('s1') + 0.6))
        offR = ease(prog(t, t0('d1') + 0.3, t0('d1') + 0.7))
        pulse = 1.0
        pp = prog(t, T_SHUT, T_SHUT + 0.4)
        if 0 < pp < 1: pulse = 1 + 0.18 * math.sin(pp * math.pi)
        for key, act, op, on, off, gs in (('L', actL, openL, onL if landed else -1, 0.0, 1.0),
                                          ('R', actR, openR, 0.0 if landed else -1, offR, pulse)):
            c.saveLayerAlpha(None, int(255 * clamp(lanes_in * (0.45 + 0.55 * act))))
            lane(c, key, t, tf, act, op, on, off, frozen, gs)
            c.restore()
    if frozen:
        k = ease(prog(t, T_FREEZE, T_FREEZE + 0.35))
        c.drawRect(skia.Rect.MakeLTRB(0, 450, W, 1350), paint(hexc(BG, 0.72 * k)))
        sc = lerp(1.0, 1.3, eout(prog(t, T_FREEZE, T_FREEZE + 0.5)))
        hl = ease(prog(t, T_FREEZE + 0.2, T_FREEZE + 0.6))
        gate(c, LANES['L']['cx'], 1.0, sc, hl); gate(c, LANES['R']['cx'], 0.0, sc, hl)
        text(c, 'OPEN', LANES['L']['cx'], GATE_Y - 104, 34, hexc(TEAL, hl), 'sg', 'center')
        text(c, 'SHUT', LANES['R']['cx'], GATE_Y - 100, 34, hexc(CORAL, hl), 'sg', 'center')
        e = ease(prog(t, T_FREEZE + 0.25, T_CHIME - 0.05))
        ys, yb, gy = 1290, 1010, GATE_Y + 70
        stem = skia.Path(); stem.moveTo(W / 2, ys); stem.lineTo(W / 2, yb)
        brL = skia.Path(); brL.moveTo(W / 2, yb); brL.cubicTo(W / 2, yb - 60, LANES['L']['cx'] + 80, gy + 60, LANES['L']['cx'] + 36, gy)
        brR = skia.Path(); brR.moveTo(W / 2, yb); brR.cubicTo(W / 2, yb - 60, LANES['R']['cx'] - 80, gy + 60, LANES['R']['cx'] - 36, gy)
        for pth, frac in ((stem, clamp(e / 0.4)), (brL, clamp((e - 0.4) / 0.6)), (brR, clamp((e - 0.4) / 0.6))):
            if frac <= 0: continue
            pm = skia.PathMeasure(pth, False); out = skia.Path(); pm.getSegment(0, pm.getLength() * frac, out, True)
            c.drawPath(out, paint(hexc(YEL, 0.5), 'stroke', 18, blur=10)); c.drawPath(out, paint(hexc(YEL), 'stroke', 9))
        if e > 0.4: c.drawCircle(W / 2, yb, 15 * back(prog(t, T_FREEZE + 0.5, T_FREEZE + 0.75)), paint(hexc(YEL)))
        tp = back(prog(t, T_CHIME, T_CHIME + 0.3))
        if tp > 0:
            c.save(); c.translate(W / 2, 1462); c.scale(tp, tp)
            text(c, 'THE SPLITPOINT', 0, 0, 80, hexc(YEL_T), 'sg', 'center', spacing=2); c.restore()
            text(c, 'Same gate. Open vs shut.', W / 2, 1530, 36, hexc(PAPER, ease(prog(t, T_CHIME + 0.2, T_CHIME + 0.6))), 'ins', 'center')
        if T_CHIME <= t < T_CHIME + 0.12:
            c.drawRect(skia.Rect.MakeLTRB(0, 0, W, H), paint(hexc(YEL, 0.10 * (1 - (t - T_CHIME) / 0.12))))

# ---------------- mirror rule ----------------
def scene_mirror(c, t):
    s = t0('m1') - 0.45
    header(c, t, s, 'THE MIRROR RULE', 'Urine and blood move in opposite directions')
    k = eout(prog(t, s + 0.1, s + 0.5))
    for key, x0, x1 in (('L', 70, 510), ('R', 570, 1010)):
        col = TEAL if key == 'L' else CORAL
        card(c, x0, 480, x1, 1290, col, a=k)
        cx = (x0 + x1) / 2
        if k > 0: pill(c, cx, 548, 'SIADH' if key == 'L' else 'DI', 44, col)
    ml = ease(prog(t, s + 0.3, s + 0.8))
    if ml > 0:
        c.drawLine(W / 2, 500, W / 2, 500 + 780 * ml, paint(hexc(YEL, 0.9), 'stroke', 4))
    rows = [('URINE', 700, t0('m1') - 0.1, ('concentrated', False), ('dilute', True)),
            ('BLOOD', 1010, t0('m2') - 0.1, ('diluted · Na low', True), ('concentrated · Na high', False))]
    for label, y, tt, l, r in rows:
        kk = back(prog(t, tt, tt + 0.4))
        if kk <= 0: continue
        for (word, down), cx, col in ((l, 290, TEAL), (r, 790, CORAL)):
            def draw(word=word, down=down, col=col):
                text(c, label, 0, -70, 26, hexc(NEU), 'ins', 'center', spacing=3)
                arrow_up(c, 0, 20, 90, hexc(col), down)
                for i, part in enumerate(word.split(' · ')):
                    text(c, part, 0, 130 + i * 44, 34 if i == 0 else 30, hexc(PAPER if i == 0 else col), 'sg' if i == 0 else 'ins', 'center')
            pop(c, cx, y, kk, draw)
    fr = ease(prog(t, t0('m2') + 0.3, t0('m2') + 0.7))
    if fr > 0:
        c.drawRoundRect(skia.Rect.MakeLTRB(150, 1205, 930, 1270), 32, 32, paint(hexc(YEL, fr)))
        text(c, 'Read the urine, predict the blood', W / 2, 1249, 34, hexc(PAPER, fr), 'sg', 'center')

# ---------------- stem clues ----------------
def scene_stems(c, t):
    s = t0('t1') - 0.3
    header(c, t, s, 'HOW THE QUESTION HIDES IT', 'Classic clues in the stem')
    k = eout(prog(t, s + 0.1, s + 0.5))
    items = {'L': [('t3', 'Small cell lung cancer', 'ectopic ADH'), ('t4', 'SSRI', 'drug'), ('t5', 'Carbamazepine', 'drug'),
                   ('t6', 'Head injury', 'CNS')],
             'R': [('t8', 'Lithium', 'nephrogenic'), ('t9', 'High calcium', 'nephrogenic'), ('t10', 'Pituitary surgery', 'central')]}
    for key, x0, x1, hk in (('L', 50, 530, 't2'), ('R', 550, 1030, 't7')):
        col = TEAL if key == 'L' else CORAL
        act = 1.0 if (key == 'L' and t < t0('t7')) or (key == 'R' and t >= t0('t7') - 0.1) else 0.55
        if key == 'R' and t < t0('t7') - 0.1: act = 0.55
        card(c, x0, 470, x1, 1300, col, a=k * (0.5 + 0.5 * act))
        cx = (x0 + x1) / 2
        if k > 0:
            c.saveLayerAlpha(None, int(255 * k * (0.55 + 0.45 * act)))
            pill(c, cx, 540, 'SIADH' if key == 'L' else 'DI', 40, col)
            text(c, 'stem says...', cx, 618, 26, hexc(NEU), 'ins', 'center')
            c.restore()
        y = 700
        for pid, name, tag in items[key]:
            kk = eout(prog(t, t0(pid) - 0.05, t0(pid) + 0.3))
            if kk > 0:
                c.saveLayerAlpha(None, int(255 * kk * (0.6 + 0.4 * act)))
                xo = (1 - kk) * 30
                card(c, x0 + 22 + xo, y - 52, x1 - 22 + xo, y + 78, None, fill='#EEF2F8', rr=20)
                c.drawCircle(x0 + 52 + xo, y - 2, 9, paint(hexc(col)))
                size = 34 if tw(name, 34, 'sg') < (x1 - x0 - 110) else 30
                text(c, name, x0 + 76 + xo, y + 10, size, hexc(PAPER), 'sg')
                text(c, tag, x0 + 76 + xo, y + 50, 24, hexc(col), 'ins')
                c.restore()
            y += 148

# ---------------- the trap ----------------
def scene_trap(c, t):
    s = t0('p1') - 0.3
    k = eout(prog(t, s, s + 0.45))
    # warning triangle + title
    if k > 0:
        c.save(); c.translate(W / 2 - 230, 296)
        p = skia.Path(); p.moveTo(0, -30); p.lineTo(30, 24); p.lineTo(-30, 24); p.close()
        c.drawPath(p, paint(hexc(YEL_T, k), 'stroke', 6)); c.drawLine(0, -10, 0, 6, paint(hexc(YEL_T, k), 'stroke', 6))
        c.drawCircle(0, 15, 3.5, paint(hexc(YEL_T, k))); c.restore()
        text(c, 'THE TRAP', W / 2 + 30, 318, 64, hexc(YEL_T, k), 'sg', 'center', spacing=2)
    kk = back(prog(t, t0('p2'), t0('p2') + 0.4))
    pop(c, W / 2, 420, kk, lambda: (text(c, 'Primary polydipsia', 0, 0, 52, hexc(PAPER), 'sg', 'center'),
                                    text(c, 'drinking far too much water', 0, 50, 30, hexc(NEU), 'ins', 'center')))
    # comparison grid
    gx0, gx1, c1, c2 = 50, 1030, 470, 750   # column centres c1 (DI), c2 (PP)
    gk = eout(prog(t, t0('p2') + 0.3, t0('p2') + 0.7))
    if gk > 0:
        c.saveLayerAlpha(None, int(255 * gk))
        card(c, gx0, 540, gx1, 1310, None, fill=CARD)
        pill(c, c1 + 30, 610, 'DI', 38, CORAL)
        pill(c, c2 + 80, 610, 'Primary polydipsia', 30, YEL, PAPER)
        c.restore()
    rows = [('p3', 'Urine', ('dilute', NEU), ('dilute', NEU), False),
            ('p4', 'Serum Na', ('high-normal', CORAL), ('low-normal', YEL_T), True),
            ('p5', 'After water\ndeprivation', ('stays dilute', CORAL), ('concentrates', YEL_T), True)]
    y = 760
    for pid, label, a, b, diff in rows:
        rk = eout(prog(t, t0(pid) - 0.05, t0(pid) + 0.35))
        if rk > 0:
            c.saveLayerAlpha(None, int(255 * rk))
            c.drawLine(gx0 + 30, y - 80, gx1 - 30, y - 80, paint(hexc(PAPER, 0.12), 'stroke', 2, cap=False))
            ls = label.split('\n')
            for i, l in enumerate(ls):
                text(c, l, gx0 + 40, y + 10 - (len(ls) - 1) * 20 + i * 40, 30, hexc(NEU), 'ins')
            text(c, a[0], c1 + 30, y + 12, 34, hexc(a[1] if diff else PAPER), 'sg', 'center')
            text(c, b[0], c2 + 80, y + 12, 34, hexc(b[1] if diff else PAPER), 'sg', 'center')
            if diff:
                hl = ease(prog(t, t0(pid) + 0.4, t0(pid) + 0.8))
                c.drawRoundRect(skia.Rect.MakeLTRB(gx0 + 18, y - 64, gx1 - 18, y + 62), 20, 20, paint(hexc(YEL, 0.8 * hl), 'stroke', 3))
            else:
                text(c, 'same', gx1 - 40, y - 40, 24, hexc(NEU), 'ins', 'right')
            c.restore()
        y += 170
    fk = eout(prog(t, t0('p5') + 1.0, t0('p5') + 1.4))
    if fk > 0:
        text(c, 'Deprive water: polydipsia concentrates, DI does not.', W / 2, 1268, 28, hexc(PAPER, fk), 'ins', 'center')

# ---------------- next best step ----------------
def box(c, cx, y, w, h, title, sub, col, k, fill='#EEF2F8', tcol=PAPER):
    if k <= 0: return
    c.saveLayerAlpha(None, int(255 * k))
    card(c, cx - w / 2, y - h / 2, cx + w / 2, y + h / 2, col, fill=fill, rr=18, sw=3)
    if sub:
        text(c, title, cx, y - 4, 30, hexc(tcol), 'sg', 'center')
        text(c, sub, cx, y + 32, 23, hexc(NEU), 'ins', 'center')
    else:
        text(c, title, cx, y + 11, 30, hexc(tcol), 'sg', 'center')
    c.restore()

def vline(c, x, y0, y1, col, k):
    if k <= 0: return
    ye = lerp(y0, y1, k)
    c.drawLine(x, y0, x, ye, paint(hexc(col), 'stroke', 4))
    if k > 0.95:
        p = skia.Path(); p.moveTo(x - 10, y1 - 12); p.lineTo(x, y1); p.lineTo(x + 10, y1 - 12)
        c.drawPath(p, paint(hexc(col), 'stroke', 4))

def scene_next(c, t):
    s = t0('n1') - 0.3
    header(c, t, s, 'NEXT BEST STEP', 'What the answer choices want')
    k = eout(prog(t, s + 0.1, s + 0.5))
    # SIADH card
    card(c, 50, 470, 530, 1310, TEAL, a=k)
    card(c, 550, 470, 1030, 1310, CORAL, a=k)
    if k > 0:
        c.saveLayerAlpha(None, int(255 * k)); pill(c, 290, 540, 'SIADH', 40, TEAL); pill(c, 790, 540, 'DI', 40, CORAL); c.restore()
    box(c, 290, 680, 420, 110, 'Fluid restriction', 'first line', TEAL, back(prog(t, t0('n2') + 0.4, t0('n2') + 0.8)))
    vline(c, 290, 740, 830, TEAL, ease(prog(t, t0('n3') - 0.1, t0('n3') + 0.3)))
    box(c, 290, 900, 420, 120, 'Seizing / severe?', 'hypertonic saline', TEAL, back(prog(t, t0('n3') + 0.1, t0('n3') + 0.5)))
    wk = back(prog(t, t0('n3') + 1.9, t0('n3') + 2.3))
    if wk > 0:
        def warn():
            card(c, -200, -60, 200, 60, YEL, fill='#FFF6DC', rr=18)
            text(c, 'Correct Na slowly', 0, -6, 30, hexc(YEL_T), 'sg', 'center')
            text(c, 'osmotic demyelination risk', 0, 30, 22, hexc(PAPER, 0.8), 'ins', 'center')
        pop(c, 290, 1060, wk, warn)
    # DI flowchart
    box(c, 790, 680, 420, 100, 'Water deprivation', None, CORAL, back(prog(t, t0('n4') + 0.4, t0('n4') + 0.8)))
    vline(c, 790, 732, 800, CORAL, ease(prog(t, t0('n4') + 1.6, t0('n4') + 1.9)))
    box(c, 790, 852, 420, 100, 'then desmopressin', None, CORAL, back(prog(t, t0('n4') + 1.8, t0('n4') + 2.2)))
    bk = ease(prog(t, t0('n5') - 0.1, t0('n5') + 0.3))
    if bk > 0:
        p = skia.Path(); p.moveTo(790, 904); p.lineTo(790, 930); p.lineTo(675, 930); p.lineTo(675, 980)
        q = skia.Path(); q.moveTo(790, 930); q.lineTo(905, 930); q.lineTo(905, 980)
        c.drawPath(p, paint(hexc(CORAL, bk), 'stroke', 4))
        if t >= t0('n6') - 0.1: c.drawPath(q, paint(hexc(CORAL, ease(prog(t, t0('n6') - 0.1, t0('n6') + 0.2))), 'stroke', 4))
    box(c, 675, 1070, 210, 160, '', None, TEAL, back(prog(t, t0('n5') + 0.1, t0('n5') + 0.5)))
    ck = back(prog(t, t0('n5') + 0.1, t0('n5') + 0.5))
    if ck > 0:
        c.saveLayerAlpha(None, int(255 * clamp(ck)))
        text(c, 'Urine', 675, 1030, 24, hexc(NEU), 'ins', 'center'); text(c, 'concentrates', 675, 1062, 26, hexc(PAPER), 'ins', 'center')
        text(c, 'CENTRAL', 675, 1122, 32, hexc(TEAL), 'sg', 'center'); c.restore()
    box(c, 905, 1070, 210, 160, '', None, CORAL, back(prog(t, t0('n6') + 0.1, t0('n6') + 0.5)))
    nk = back(prog(t, t0('n6') + 0.1, t0('n6') + 0.5))
    if nk > 0:
        c.saveLayerAlpha(None, int(255 * clamp(nk)))
        text(c, 'Urine', 905, 1030, 24, hexc(NEU), 'ins', 'center'); text(c, 'stays dilute', 905, 1062, 26, hexc(PAPER), 'ins', 'center')
        text(c, 'NEPHRO-', 905, 1110, 28, hexc(CORAL), 'sg', 'center'); text(c, 'GENIC', 905, 1140, 28, hexc(CORAL), 'sg', 'center'); c.restore()
    fk = eout(prog(t, t0('n6') + 0.6, t0('n6') + 1.0))
    if fk > 0: text(c, 'desmopressin response localizes DI', 790, 1250, 22, hexc(NEU, fk), 'ins', 'center')

# ---------------- question + end card ----------------
def scene_q(c, t):
    s = t0('q1') - 0.3
    k = eout(prog(t, s, s + 0.45))
    end = ease(prog(t, END_Q + 0.6, END_Q + 1.1))
    if k > 0:
        c.saveLayerAlpha(None, int(255 * k * (1 - end)))
        pill(c, W / 2, 300, 'YOUR TURN', 40, YEL, PAPER)
        card(c, 90, 400, 990, 1060, PAPER, fill=CARD, sw=2)
        text(c, 'CASE', 140, 470, 26, hexc(NEU), 'ins', spacing=4)
        c.restore()
    rows = [('q1', 'Lithium', 'for years'), ('q2', 'Urine output', '8 L/day'), ('q3', 'Urine osm', '110 mOsm/kg'), ('q4', 'Serum Na', '147 mEq/L')]
    y = 570
    for pid, a, b in rows:
        rk = eout(prog(t, t0(pid) - 0.05, t0(pid) + 0.3)) * (1 - end)
        if rk > 0:
            c.saveLayerAlpha(None, int(255 * rk))
            text(c, a, 140 + (1 - rk) * 20, y, 40, hexc(PAPER), 'ins')
            text(c, b, 940, y, 44, hexc(WATER if pid != 'q4' else CORAL), 'mono', 'right')
            c.drawLine(140, y + 36, 940, y + 36, paint(hexc(PAPER, 0.1), 'stroke', 2, cap=False))
            c.restore()
        y += 118
    qk = back(prog(t, t0('q5'), t0('q5') + 0.4)) * (1 - end)
    if qk > 0:
        def qq():
            for i, (s_, col) in enumerate((('SIADH', TEAL), ('DI', CORAL))):
                x = -170 + i * 340
                c.drawRoundRect(skia.Rect.MakeLTRB(x - 140, -50, x + 140, 50), 50, 50, paint(hexc(col), 'stroke', 4))
                text(c, s_, x, 16, 44, hexc(col), 'sg', 'center')
            text(c, '...and which drug helps?', 0, 120, 38, hexc(PAPER), 'ins', 'center')
        pop(c, W / 2, 1140, qk, qq)
    ak = eout(prog(t, t0('q6'), t0('q6') + 0.35)) * (1 - end)
    if ak > 0:
        text(c, 'Answer in the comments', W / 2, 1345, 36, hexc(YEL_T, ak), 'sg', 'center')
        arrow_up(c, W / 2, 1400, 40, hexc(YEL_T, ak), True)
    if end > 0:
        def endcard():
            fork_mark(c, 0, -80, 5.0)
            text(c, 'SPLITPOINT', 0, 110, 72, hexc(PAPER), 'sg', 'center', spacing=6)
            text(c, 'Where look-alike diagnoses part ways.', 0, 170, 32, hexc(NEU), 'ins', 'center')
            c.drawRoundRect(skia.Rect.MakeLTRB(-330, 240, 330, 340), 30, 30, paint(hexc('#EEF2F8')))
            text(c, 'NEXT: PART 2', 0, 280, 24, hexc(YEL_T), 'ins', 'center', spacing=3)
            text(c, 'Central vs nephrogenic DI', 0, 322, 34, hexc(PAPER), 'sg', 'center')
        pop(c, W / 2, 760, back(end), endcard)

SCENE_FN = {'lanes': scene_lanes, 'mirror': scene_mirror, 'stems': scene_stems, 'trap': scene_trap, 'next': scene_next, 'q': scene_q}

# ---------------- captions ----------------
CAP_COL = {'SIADH': CAP_TEAL, 'DI': CAP_CORAL, 'DI:': CAP_CORAL, 'splitpoint.': CAP_YEL, 'Central.': CAP_TEAL, 'Nephrogenic.': CAP_CORAL, 'trap:': CAP_YEL}
def caption(c, t):
    if T_CHIME - 0.05 <= t < t0('m1') - 0.1: return
    if t < t0('h3') - 0.1 or t >= END_Q + 0.5: return
    cur = None
    for r in ROWS:
        if r['t0'] - 0.08 <= t < r['t1'] + 0.25: cur = r
    if not cur or cur['id'] in ('h1', 'h2'): return
    words = cur['cap'].split(' ')
    size, maxw = 46, 860
    lines, line = [], []
    for w_ in words:
        test = ' '.join(line + [w_])
        if tw(test, size) > maxw and line: lines.append(line); line = [w_]
        else: line.append(w_)
    lines.append(line)
    k = eout(prog(t, cur['t0'] - 0.08, cur['t0'] + 0.1))
    hgt = 66 * len(lines) + 40
    c.drawRoundRect(skia.Rect.MakeLTRB(70, 1385, 1010, 1385 + hgt), 26, 26, paint(hexc(CAP_BG, 0.92 * k)))
    f = font('ins', size); sp = f.measureText(' ')
    for i, ln in enumerate(lines):
        wsum = sum(f.measureText(x) for x in ln) + sp * (len(ln) - 1)
        x = W / 2 - wsum / 2; y = 1447 + i * 66
        for w_ in ln:
            col = CAP_COL.get(w_, CAP_COL.get(w_.strip(',.?:'), CAP_TXT))
            c.drawString(w_, x, y, f, paint(hexc(col, k))); x += f.measureText(w_) + sp

def frame(t):
    surf = skia.Surface(W, H); c = surf.getCanvas()
    c.clear(hexc(BG))
    gp = paint(hexc('#14213A', 0.045), 'stroke', 1, cap=False)
    for x in range(0, W, 40): c.drawLine(x, 0, x, H, gp)
    for y in range(0, H, 40): c.drawLine(0, y, W, y, gp)
    fork_mark(c, 76, 112, 1.0)
    text(c, 'SPLITPOINT', 112, 124, 30, hexc(PAPER), 'sg', spacing=4)
    text(c, 'USMLE STEP 1 · STEP 2 CK', W - 60, 122, 22, hexc(NEU), 'ins', 'right', spacing=1)
    # progress bar
    c.drawRect(skia.Rect.MakeLTRB(60, 160, 60 + 960 * clamp(t / DUR), 164), paint(hexc(YEL, 0.7)))
    c.drawRect(skia.Rect.MakeLTRB(60 + 960 * clamp(t / DUR), 160, 1020, 164), paint(hexc(PAPER, 0.10)))
    for name, a, b in SCENES:
        if t < a - 1e-6 or t >= b + XF: continue
        alpha = ease(prog(t, a, a + XF)) if a > 0 else 1.0
        alpha *= 1 - ease(prog(t, b, b + XF))
        if alpha <= 0: continue
        c.saveLayerAlpha(None, int(255 * alpha)); SCENE_FN[name](c, t); c.restore()
    caption(c, t)
    return surf.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType)

if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'stills':
        for ts in sys.argv[2:]:
            skia.Image.fromarray(frame(float(ts)), colorType=skia.kRGBA_8888_ColorType).save(f'light_{ts}.png')
        sys.exit()
    n = int(DUR * FPS)
    ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', f'{W}x{H}',
                           '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '18',
                           '-pix_fmt', 'yuv420p', 'light_silent.mp4'], stdin=subprocess.PIPE)
    for i in range(n): ff.stdin.write(frame(i / FPS).tobytes())
    ff.stdin.close(); ff.wait(); print('done', n, DUR)
