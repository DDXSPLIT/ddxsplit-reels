import skia, json, math, subprocess, sys

W, H, FPS = 1080, 1920, 30
DUR = 10.5
F = 'fonts/'
TF = {k: skia.Typeface.MakeFromFile(F + v) for k, v in {
    'sg': 'SG-Bold.ttf', 'sgm': 'SG-Medium.ttf', 'in': 'Inter-Regular.ttf',
    'ins': 'Inter-SemiBold.ttf', 'inb': 'Inter-Bold.ttf', 'mono': 'Mono-SemiBold.ttf'}.items()}

def hexc(h, a=1.0):
    h = h.lstrip('#')
    return skia.Color(int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), int(max(0, min(1, a)) * 255))

INK, PAPER, TEAL, CORAL, YEL, NEU = '#0F1B2D', '#F5F1E8', '#1FB5A8', '#F2665E', '#FFC93C', '#9AA5B8'
WATER, CELL, VESSEL = '#5BB8F5', '#17263D', '#3A2033'

T = {d['k']: d for d in json.load(open('timing.json'))}
T_SIADH, T_DI, T_SPLIT = T['siadh']['t0'], T['di']['t0'], T['split']['t0']
T_FREEZE = T_SPLIT
T_CHIME = T_SPLIT + 0.91

def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def prog(t, t0, t1): return clamp((t - t0) / (t1 - t0)) if t1 > t0 else float(t >= t0)
def ease(x): x = clamp(x); return x * x * (3 - 2 * x)
def eout(x): x = clamp(x); return 1 - (1 - x) ** 3
def back(x):
    x = clamp(x); c1 = 1.70158; c3 = c1 + 1
    return 1 + c3 * (x - 1) ** 3 + c1 * (x - 1) ** 2
def lerp(a, b, x): return a + (b - a) * x

def paint(col, style='fill', sw=0, blur=0, cap=True):
    p = skia.Paint(AntiAlias=True)
    p.setColor(col)
    if style == 'stroke':
        p.setStyle(skia.Paint.kStroke_Style); p.setStrokeWidth(sw)
        if cap: p.setStrokeCap(skia.Paint.kRound_Cap); p.setStrokeJoin(skia.Paint.kRound_Join)
    if blur: p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur))
    return p

def text(c, s, x, y, size, col, face='ins', align='left', spacing=0):
    f = skia.Font(TF[face], size)
    if spacing:
        w = sum(f.measureText(ch) for ch in s) + spacing * (len(s) - 1)
        cx = x - (w / 2 if align == 'center' else (w if align == 'right' else 0))
        for ch in s:
            c.drawString(ch, cx, y, f, paint(col)); cx += f.measureText(ch) + spacing
        return w
    w = f.measureText(s)
    if align == 'center': x -= w / 2
    elif align == 'right': x -= w
    c.drawString(s, x, y, f, paint(col))
    return w

def runs(c, parts, cx, y, size, face='ins', alpha=1.0):
    f = skia.Font(TF[face], size)
    w = sum(f.measureText(s) for s, _ in parts)
    x = cx - w / 2
    for s, col in parts:
        c.drawString(s, x, y, f, paint(hexc(col, alpha))); x += f.measureText(s)

# ---------- layout ----------
LANES = {'L': dict(x0=40, x1=510, col=TEAL, name='SIADH'), 'R': dict(x0=570, x1=1040, col=CORAL, name='DI')}
for v in LANES.values(): v['cx'] = (v['x0'] + v['x1']) / 2
PY0, PY1 = 470, 1330
TUB0, TUB1 = 640, 750
CEL1 = 1000
VES1 = 1100
GATE_Y = TUB1  # apical membrane

def fork_mark(c, x, y, s=1.0, a=1.0):
    c.save(); c.translate(x, y); c.scale(s, s)
    c.drawLine(0, 22, 0, 2, paint(hexc(PAPER, a), 'stroke', 6))
    pth = skia.Path(); pth.moveTo(0, 2); pth.cubicTo(0, -8, -14, -10, -18, -22)
    c.drawPath(pth, paint(hexc(TEAL, a), 'stroke', 6))
    pth = skia.Path(); pth.moveTo(0, 2); pth.cubicTo(0, -8, 14, -10, 18, -22)
    c.drawPath(pth, paint(hexc(CORAL, a), 'stroke', 6))
    c.drawCircle(0, 2, 6, paint(hexc(YEL, a)))
    c.restore()

def adh_badge(c, x, y, ring, a=1.0, glow=0.0, off=0.0, s=1.0):
    c.save(); c.translate(x, y); c.scale(s, s)
    r = 40
    hexp = skia.Path()
    for i in range(6):
        ang = math.pi / 6 + i * math.pi / 3
        px, py = r * math.cos(ang), r * math.sin(ang)
        hexp.moveTo(px, py) if i == 0 else hexp.lineTo(px, py)
    hexp.close()
    if glow > 0:
        c.drawPath(hexp, paint(hexc(ring, 0.55 * glow * a), blur=16))
    fillcol = NEU if off > 0.5 else PAPER
    c.drawPath(hexp, paint(hexc(INK, a)))
    c.drawPath(hexp, paint(hexc(lerp_col(ring, NEU, off), a), 'stroke', 4))
    text(c, 'ADH', 0, 10, 26, hexc(fillcol, a * (1 - 0.4 * off)), 'sg', 'center')
    if off > 0:
        k = eout(off)
        c.drawLine(-34 * k, 34 * k, 34 * k, -34 * k, paint(hexc(CORAL, a), 'stroke', 6))
    c.restore()

def lerp_col(h1, h2, x):
    a = [int(h1[i:i + 2], 16) for i in (1, 3, 5)]; b = [int(h2[i:i + 2], 16) for i in (1, 3, 5)]
    return '#' + ''.join('%02X' % int(lerp(a[i], b[i], clamp(x))) for i in range(3))

def gate(c, cx, open_amt, col, scale=1.0, hl=0.0):
    """Aquaporin 'gate' sitting on the apical membrane. open_amt 1=open, 0=shut."""
    c.save(); c.translate(cx, GATE_Y); c.scale(scale, scale)
    if hl > 0:
        c.drawRoundRect(skia.Rect.MakeLTRB(-70, -66, 70, 66), 24, 24, paint(hexc(YEL, 0.35 * hl), blur=18))
        c.drawRoundRect(skia.Rect.MakeLTRB(-70, -66, 70, 66), 24, 24, paint(hexc(YEL, hl), 'stroke', 5))
    pill = paint(hexc(WATER))
    c.drawRoundRect(skia.Rect.MakeLTRB(-46, -48, -16, 48), 12, 12, pill)
    c.drawRoundRect(skia.Rect.MakeLTRB(16, -48, 46, 48), 12, 12, pill)
    # door: slides up out of the channel when open
    dy = -lerp(0, 92, ease(open_amt))
    c.save(); c.clipRect(skia.Rect.MakeLTRB(-18, -48, 18, 48))
    c.drawRect(skia.Rect.MakeLTRB(-16, -46 + dy, 16, 46 + dy), paint(hexc('#5D6B82')))
    for i in range(4):
        yy = -30 + i * 20 + dy
        c.drawLine(-12, yy, 12, yy, paint(hexc(INK, 0.6), 'stroke', 3))
    c.restore()
    if open_amt > 0.6:
        a = (open_amt - 0.6) / 0.4
        p = skia.Path(); p.moveTo(0, -30); p.lineTo(0, 22)
        c.drawPath(p, paint(hexc(PAPER, 0.85 * a), 'stroke', 5))
        p = skia.Path(); p.moveTo(-10, 12); p.lineTo(0, 26); p.lineTo(10, 12)
        c.drawPath(p, paint(hexc(PAPER, 0.85 * a), 'stroke', 5))
    c.restore()

def drop(c, x, y, a=1.0, r=11):
    p = skia.Path()
    p.moveTo(x, y - r * 1.6)
    p.cubicTo(x + r * 0.9, y - r * 0.5, x + r, y + r * 0.2, x, y + r)
    p.cubicTo(x - r, y + r * 0.2, x - r * 0.9, y - r * 0.5, x, y - r * 1.6)
    c.drawPath(p, paint(hexc(WATER, a)))

def drops(c, L, t, mode, start=0.0):
    """Deterministic water drops. mode 'in' = diverted through gate into blood; 'out' = stay in urine."""
    x0, x1, cx = L['x0'], L['x1'], L['cx']
    speed = 230.0
    tub_y = (TUB0 + TUB1) / 2
    ves_y = (CEL1 + VES1) / 2
    period = 0.30
    n0 = int((t - 4.0) / period) - 1
    for i in range(max(0, n0), int(t / period) + 1):
        born = i * period
        age = t - born
        jit = ((i * 37) % 11 - 5) * 3.0
        if age < 0 or born < start: continue
        d = age * speed
        to_gate = cx - (x0 - 10)
        if mode == 'in':
            if d < to_gate:
                x, y = x0 - 10 + d, tub_y + jit
            else:
                d2 = d - to_gate
                down = ves_y - tub_y
                if d2 < down:
                    x, y = cx + jit * 0.4, tub_y + jit * (1 - d2 / down) + d2
                else:
                    x, y = cx + (d2 - down), ves_y + jit * 0.5
        else:
            x, y = x0 - 10 + d, tub_y + jit
            if abs(x - cx) < 40:  # bump off closed gate
                y -= 8 * math.sin((x - cx + 40) / 80 * math.pi)
        if x > x1 + 30: continue
        drop(c, x, y)

def lane(c, key, t, active, open_amt, adh_on, adh_off, show_out, frozen, gscale=1.0):
    L = LANES[key]; x0, x1, cx, col = L['x0'], L['x1'], L['cx'], L['col']
    rect = skia.Rect.MakeLTRB(x0, PY0, x1, PY1)
    c.drawRoundRect(rect, 28, 28, paint(hexc('#FFFFFF', 0.035)))
    c.drawRoundRect(rect, 28, 28, paint(hexc(col, 0.35 + 0.65 * active), 'stroke', 3))
    # header pill
    pw = 200 if key == 'L' else 130
    c.drawRoundRect(skia.Rect.MakeLTRB(cx - pw / 2, 498, cx + pw / 2, 570), 36, 36, paint(hexc(col)))
    text(c, L['name'], cx, 552, 48, hexc(INK), 'sg', 'center')
    c.save(); c.clipRRect(skia.RRect.MakeRectXY(rect, 28, 28), True)
    # tubule (urine side)
    c.drawRect(skia.Rect.MakeLTRB(x0, TUB0, x1, TUB1), paint(hexc('#22344F')))
    text(c, 'URINE SIDE', x0 + 20, TUB0 - 14, 20, hexc(NEU), 'ins', spacing=2)
    # cell
    c.drawRect(skia.Rect.MakeLTRB(x0, TUB1, x1, CEL1), paint(hexc(CELL)))
    c.drawLine(x0, TUB1, x1, TUB1, paint(hexc(PAPER, 0.5), 'stroke', 3, cap=False))
    c.drawLine(x0, CEL1, x1, CEL1, paint(hexc(PAPER, 0.25), 'stroke', 2, cap=False))
    text(c, 'Collecting duct cell', x0 + 20, CEL1 - 20, 22, hexc(NEU), 'in')
    # blood vessel
    c.drawRect(skia.Rect.MakeLTRB(x0, CEL1, x1, VES1), paint(hexc(VESSEL)))
    text(c, 'BLOOD', x0 + 20, VES1 - 18, 20, hexc('#C9A3B4'), 'ins', spacing=2)
    drops(c, L, t, 'in' if key == 'L' else 'out', T_SIADH + 0.75 if key == 'L' else 2.3)
    c.restore()
    # ADH badge in the blood
    bx, by = x1 - 70, VES1 + 68
    gl = (0.6 + 0.4 * math.sin(t * 6)) * adh_on if not frozen else adh_on
    adh_badge(c, bx, by, col, 1.0, glow=gl, off=adh_off, s=0.85)
    if adh_on > 0 and key == 'L':
        text(c, 'stuck ON', bx, by + 66, 24, hexc(TEAL, adh_on), 'ins', 'center')
    if adh_off > 0 and key == 'R':
        text(c, 'no signal', bx, by + 66, 24, hexc(CORAL, adh_off), 'ins', 'center')
    gate(c, cx, open_amt, col, gscale)
    if show_out > 0:
        a = show_out
        big = 'Gate stuck OPEN' if key == 'L' else 'Gate stuck SHUT'
        sub = ['Water floods back', 'into the blood'] if key == 'L' else ['Water pours out', 'in the urine']
        text(c, big, x0 + 26, 1222, 38, hexc(col, a), 'sg')
        text(c, sub[0], x0 + 26, 1266, 27, hexc(PAPER, 0.85 * a), 'in')
        text(c, sub[1], x0 + 26, 1300, 27, hexc(PAPER, 0.85 * a), 'in')

def frame(t):
    surf = skia.Surface(W, H); c = surf.getCanvas()
    c.clear(hexc(INK))
    # faint grid
    gp = paint(hexc('#FFFFFF', 0.035), 'stroke', 1, cap=False)
    for x in range(0, W, 40): c.drawLine(x, 0, x, H, gp)
    for y in range(0, H, 40): c.drawLine(0, y, W, y, gp)
    tf = min(t, T_FREEZE)  # motion time (frozen at the splitpoint)
    frozen = t >= T_FREEZE

    # top brand bar
    fork_mark(c, 76, 112, 1.0)
    text(c, 'SPLITPOINT', 112, 124, 30, hexc(PAPER), 'sg', spacing=4)
    text(c, 'USMLE STEP 1 · STEP 2 CK', W - 60, 122, 22, hexc(NEU), 'ins', 'right', spacing=1)

    # hook phase: split tint + centre line
    lanes_in = ease(prog(t, 2.4, 2.8))
    move = ease(prog(t, 2.0, 2.45))
    tint = 1 - lanes_in
    if tint > 0:
        a = ease(prog(t, 0.0, 0.4)) * tint
        c.drawRect(skia.Rect.MakeLTRB(0, 180, W / 2, H), paint(hexc(TEAL, 0.10 * a)))
        c.drawRect(skia.Rect.MakeLTRB(W / 2, 180, W, H), paint(hexc(CORAL, 0.10 * a)))
        ln = ease(prog(t, 0.0, 0.45))
        c.drawLine(W / 2, 180, W / 2, 180 + (H - 180) * ln, paint(hexc(PAPER, 0.25 * tint), 'stroke', 2, cap=False))

    # hook text: big centred, then moves up to the title row
    hk = T['hook']['t0']
    l1 = back(prog(t, hk, hk + 0.35)); l2 = back(prog(t, hk + 1.0, hk + 1.35))
    m = move
    size = lerp(96, 56, m)
    y1 = lerp(740, 312, m); y2 = lerp(850, 382, m)
    if l1 > 0:
        c.save(); c.translate(W / 2, y1); c.scale(l1, l1)
        text(c, 'Same hormone.', 0, 0, size, hexc(PAPER), 'sg', 'center'); c.restore()
    if l2 > 0:
        c.save(); c.translate(W / 2, y2); c.scale(l2, l2)
        f = skia.Font(TF['sg'], size)
        w1 = f.measureText('Opposite '); w2 = f.measureText('failure.')
        x = -(w1 + w2) / 2
        c.drawString('Opposite ', x, 0, f, paint(hexc(TEAL)))
        c.drawString('failure.', x + w1, 0, f, paint(hexc(CORAL)))
        c.restore()

    # ADH badge: appears, splits, travels into each lane's blood
    if t < 2.9:
        ap = back(prog(t, 0.55, 0.9))
        sp = ease(prog(t, 1.45, 2.75))
        if ap > 0:
            bxL, byL = LANES['L']['x1'] - 70, VES1 + 68
            bxR, byR = LANES['R']['x1'] - 70, VES1 + 68
            if sp <= 0:
                adh_badge(c, W / 2, 1100, YEL, 1.0, glow=0.6, s=1.3 * ap)
                text(c, 'one hormone', W / 2, 1200, 30, hexc(NEU, ap), 'ins', 'center')
            else:
                adh_badge(c, lerp(W / 2 - 60 * min(1, sp * 4), bxL, sp), lerp(1100, byL, sp), TEAL, 1.0, s=lerp(1.3, 0.85, sp))
                adh_badge(c, lerp(W / 2 + 60 * min(1, sp * 4), bxR, sp), lerp(1100, byR, sp), CORAL, 1.0, s=lerp(1.3, 0.85, sp))

    # lanes
    if lanes_in > 0 and t >= 2.6:
        actL = 1.0 if t < T_DI else (0.35 if t < T_SPLIT else 1.0)
        actR = 0.35 if t < T_DI else 1.0
        actL = lerp(0.35, actL, 1) if t >= T_SIADH else 0.35
        openL = ease(prog(t, T_SIADH + 0.45, T_SIADH + 0.95))
        openR = 0.0
        for key, act, op, on, off, out in (
                ('L', actL, openL, ease(prog(t, T_SIADH + 0.2, T_SIADH + 0.6)), 0.0, ease(prog(t, T_SIADH + 1.2, T_SIADH + 1.6))),
                ('R', actR, openR, 0.0, ease(prog(t, T_DI + 0.2, T_DI + 0.6)), ease(prog(t, T_DI + 0.8, T_DI + 1.2)))):
            c.saveLayerAlpha(None, int(255 * clamp(lanes_in * (0.45 + 0.55 * act))))
            pulse = 1.0
            if key == 'R':
                pp = prog(t, T_DI + 0.45, T_DI + 0.85)
                pulse = 1 + 0.18 * math.sin(pp * math.pi) if 0 < pp < 1 else 1.0
            lane(c, key, tf, act, op, on, off, out, frozen, pulse)
            c.restore()
    elif lanes_in > 0:
        a = lanes_in
        for key in 'LR':
            c.saveLayerAlpha(None, int(255 * a * 0.45))
            lane(c, key, tf, 0.35, 0.0, 0, 0, 0, False)
            c.restore()

    # splitpoint freeze
    if frozen:
        k = ease(prog(t, T_FREEZE, T_FREEZE + 0.35))
        c.drawRect(skia.Rect.MakeLTRB(0, 450, W, 1350), paint(hexc(INK, 0.66 * k)))
        sc = lerp(1.0, 1.3, eout(prog(t, T_FREEZE, T_FREEZE + 0.5)))
        hl = ease(prog(t, T_FREEZE + 0.2, T_FREEZE + 0.6))
        gate(c, LANES['L']['cx'], 1.0, TEAL, sc, hl)
        gate(c, LANES['R']['cx'], 0.0, CORAL, sc, hl)
        text(c, 'OPEN', LANES['L']['cx'], GATE_Y - 100, 34, hexc(TEAL, hl), 'sg', 'center')
        text(c, 'SHUT', LANES['R']['cx'], GATE_Y - 100, 34, hexc(CORAL, hl), 'sg', 'center')
        # yellow fork: stem from below, branching to both gates
        fk = prog(t, T_FREEZE + 0.3, T_CHIME - 0.05)
        ys, yb = 1290, 1010
        gy = GATE_Y + 70
        stem = skia.Path(); stem.moveTo(W / 2, ys); stem.lineTo(W / 2, yb)
        brL = skia.Path(); brL.moveTo(W / 2, yb)
        brL.cubicTo(W / 2, yb - 60, LANES['L']['cx'] + 80, gy + 60, LANES['L']['cx'] + 36, gy)
        brR = skia.Path(); brR.moveTo(W / 2, yb)
        brR.cubicTo(W / 2, yb - 60, LANES['R']['cx'] - 80, gy + 60, LANES['R']['cx'] - 36, gy)
        e = ease(fk)
        stem_frac = clamp(e / 0.4); br_frac = clamp((e - 0.4) / 0.6)
        for pth, frac in ((stem, stem_frac), (brL, br_frac), (brR, br_frac)):
            if frac <= 0: continue
            pm = skia.PathMeasure(pth, False)
            out = skia.Path(); pm.getSegment(0, pm.getLength() * frac, out, True)
            c.drawPath(out, paint(hexc(YEL, 0.5), 'stroke', 18, blur=10))
            c.drawPath(out, paint(hexc(YEL), 'stroke', 9))
        if e > 0.4:
            c.drawCircle(W / 2, yb, 15 * back(prog(t, T_FREEZE + 0.55, T_FREEZE + 0.8)), paint(hexc(YEL)))
        tp = back(prog(t, T_CHIME, T_CHIME + 0.3))
        if tp > 0:
            c.save(); c.translate(W / 2, 1462); c.scale(tp, tp)
            text(c, 'THE SPLITPOINT', 0, 0, 80, hexc(YEL), 'sg', 'center', spacing=2)
            c.restore()
            text(c, 'Same gate. Open vs shut.', W / 2, 1530, 36, hexc(PAPER, ease(prog(t, T_CHIME + 0.2, T_CHIME + 0.6))), 'ins', 'center')
        if t >= T_CHIME and t < T_CHIME + 0.12:
            c.drawRect(skia.Rect.MakeLTRB(0, 0, W, H), paint(hexc(YEL, 0.10 * (1 - (t - T_CHIME) / 0.12))))

    # captions (safe zone, above platform UI)
    cap = None
    if T['siadh']['t0'] - 0.1 <= t < T['di']['t0'] - 0.05:
        cap = [[('In ', PAPER), ('SIADH', TEAL), (', the water gate', PAPER)], [('is stuck ', PAPER), ('open.', TEAL)]]
    elif T['di']['t0'] - 0.05 <= t < T['split']['t0'] - 0.05:
        cap = [[('In ', PAPER), ('DI', CORAL), (", it's stuck ", PAPER), ('shut.', CORAL)]]
    elif T['split']['t0'] - 0.05 <= t < T_CHIME:
        cap = [[('That gate is the ', PAPER), ('splitpoint.', YEL)]]
    if cap:
        c.drawRoundRect(skia.Rect.MakeLTRB(80, 1380, 1000, 1380 + 70 * len(cap) + 40), 26, 26, paint(hexc('#000000', 0.35)))
        for i, ln in enumerate(cap):
            runs(c, ln, W / 2, 1442 + i * 70, 48)

    # end tag
    ea = ease(prog(t, 9.75, 10.2))
    if ea > 0:
        text(c, 'Full episode: the Mirror Rule + exam traps', W / 2, 1600, 30, hexc(NEU, ea), 'ins', 'center')

    img = surf.makeImageSnapshot()
    return img.toarray(colorType=skia.kRGBA_8888_ColorType)

if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'stills':
        import numpy as np
        for ts in sys.argv[2:]:
            arr = frame(float(ts))
            skia.Image.fromarray(arr, colorType=skia.kRGBA_8888_ColorType).save(f'still_{ts}.png')
        sys.exit()
    n = int(DUR * FPS)
    ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', f'{W}x{H}',
                           '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '18',
                           '-pix_fmt', 'yuv420p', 'video_silent.mp4'], stdin=subprocess.PIPE)
    for i in range(n):
        ff.stdin.write(frame(i / FPS).tobytes())
    ff.stdin.close(); ff.wait()
    print('done', n)
