import skia, math, sys
import render_light as R
from render_light import hexc, text, tw, font, paint, pill, card, gate, drop

W, H = 1080, 1920
PP = '#5B57D1'  # primary polydipsia accent (indigo)
COLS = [dict(key='S', name='SIADH', col=R.TEAL, x0=40), dict(key='D', name='DI', col=R.CORAL, x0=380),
        dict(key='P', name='PRIMARY POLYDIPSIA', col=PP, x0=720)]
CW = 320
for c_ in COLS: c_['cx'] = c_['x0'] + CW / 2

def wrap(s, size, face, maxw):
    words, lines, line = s.split(' '), [], []
    for w in words:
        test = ' '.join(line + [w])
        if tw(test, size, face) > maxw and line: lines.append(' '.join(line)); line = [w]
        else: line.append(w)
    lines.append(' '.join(line)); return lines

def cell(c, cx, y, s, col, size=27, face='ins', maxw=290, lh=33):
    parts = s.split(' | ')  # explicit sub-lines
    ys = y
    for p in parts:
        for ln in wrap(p, size, face, maxw):
            text(c, ln, cx, ys, size, hexc(col), face, 'center'); ys += lh
    return ys

def tap(c, x, y):
    """simple faucet pouring water (excess intake)"""
    body = paint(hexc('#8C96A8'))
    c.drawRoundRect(skia.Rect.MakeLTRB(x - 60, y - 14, x + 10, y + 10), 8, 8, body)
    c.drawRoundRect(skia.Rect.MakeLTRB(x - 6, y - 14, x + 18, y + 34), 8, 8, body)
    c.drawRoundRect(skia.Rect.MakeLTRB(x - 40, y - 34, x - 20, y - 14), 4, 4, body)
    c.drawRoundRect(skia.Rect.MakeLTRB(x - 56, y - 42, x - 4, y - 32), 5, 5, body)
    for i in range(2):
        drop(c, x + 6, y + 50 + i * 26, 1.0, 8)

def mini_lane(c, col, mode):
    x0, cx = col['x0'], col['cx']
    y0 = 440; tub0, tub1, cel1 = y0 + 52, y0 + 118, y0 + 182
    rect = skia.Rect.MakeLTRB(x0, y0, x0 + CW, y0 + 230)
    c.drawRoundRect(rect, 22, 22, paint(hexc('#14213A', 0.10), blur=12))
    c.drawRoundRect(rect, 22, 22, paint(hexc('#FFFFFF')))
    c.save(); c.clipRRect(skia.RRect.MakeRectXY(rect, 22, 22), True)
    c.drawRect(skia.Rect.MakeLTRB(x0, tub0, x0 + CW, tub1), paint(hexc('#DCEBFA')))
    c.drawRect(skia.Rect.MakeLTRB(x0, tub1, x0 + CW, cel1), paint(hexc(R.CELL)))
    c.drawRect(skia.Rect.MakeLTRB(x0, cel1, x0 + CW, y0 + 230), paint(hexc(R.VESSEL)))
    c.drawLine(x0, tub1, x0 + CW, tub1, paint(hexc('#14213A', 0.35), 'stroke', 2, cap=False))
    text(c, 'URINE', x0 + 14, tub0 - 14, 18, hexc(R.NEU), 'ins', spacing=2)
    text(c, 'BLOOD', x0 + 14, y0 + 222, 18, hexc('#B04A5A'), 'ins', spacing=2)
    # water in tubule
    for i, dx in enumerate((-110, -60, 60, 110)):
        drop(c, cx + dx, (tub0 + tub1) / 2 + (6 if i % 2 else -6), 1.0, 9)
    if mode == 'open':
        for yy in (tub1 + 38, cel1 - 6, cel1 + 30):
            drop(c, cx, yy, 1.0, 9)
    c.restore()
    c.save(); c.translate(0, tub1 - R.GATE_Y); c.translate(cx, R.GATE_Y); c.scale(0.62, 0.62); c.translate(-cx, -R.GATE_Y)
    gate(c, cx, 1.0 if mode == 'open' else 0.0)
    c.restore()
    c.drawRoundRect(rect, 22, 22, paint(hexc(col['col']), 'stroke', 3))

def frame():
    surf = skia.Surface(W, H); c = surf.getCanvas()
    c.clear(hexc(R.BG))
    gp = paint(hexc('#14213A', 0.045), 'stroke', 1, cap=False)
    for x in range(0, W, 40): c.drawLine(x, 0, x, H, gp)
    for y in range(0, H, 40): c.drawLine(0, y, W, y, gp)
    R.fork_mark(c, 76, 112, 1.0)
    text(c, 'SPLITPOINT', 112, 124, 30, hexc(R.PAPER), 'sg', spacing=4)
    text(c, 'LAB LINEUP', W - 60, 122, 22, hexc(R.NEU), 'ins', 'right', spacing=2)
    text(c, 'Three causes, one water gate', W / 2, 232, 52, hexc(R.PAPER), 'sg', 'center')
    text(c, 'SIADH  ·  DI  ·  primary polydipsia, side by side', W / 2, 280, 26, hexc(R.NEU), 'ins', 'center')
    # column headers
    for col in COLS:
        if col['key'] == 'P':
            pill(c, col['cx'], 375, 'PRIMARY POLYDIPSIA', 23, col['col'], h=55, padx=16)
        else:
            pill(c, col['cx'], 375, col['name'], 38, col['col'])
    mini_lane(c, COLS[0], 'open'); mini_lane(c, COLS[1], 'shut'); mini_lane(c, COLS[2], 'shut')
    tap(c, COLS[2]['cx'] + 112, 572)
    for col, s in zip(COLS, ('Gate stuck OPEN', 'Gate stuck SHUT', 'Gate shut, correctly')):
        cell(c, col['cx'], 714, s, col['col'], 26, 'sg')
    text(c, 'too much water in', COLS[2]['cx'], 746, 22, hexc(PP), 'ins', 'center')

    rows = [
        ('ADH', ('Too much', R.TEAL), ('Missing (central) | or ignored (nephrogenic)', R.CORAL), ('Suppressed, normally', PP)),
        ('URINE', ('Concentrated', R.PAPER), ('Dilute, litres', R.PAPER), ('Dilute, litres', R.PAPER)),
        ('SERUM SODIUM', ('Low', R.TEAL), ('High-normal or high', R.CORAL), ('Low-normal | (can be low)', PP)),
        ('WATER DEPRIVATION TEST', ('Not the test', R.NEU), ('Urine stays dilute', R.CORAL), ('Urine concentrates', PP)),
        ('THEN DESMOPRESSIN', ('—', R.NEU), ('Central: concentrates | Nephrogenic: no change', R.CORAL), ('Not needed', R.NEU)),
        ('CLASSIC STEM CLUES', ('Lung cancer (SCLC), SSRI, carbamazepine, head injury', R.PAPER),
                               ('Lithium, high calcium, pituitary surgery', R.PAPER),
                               ('Psychiatric illness, compulsive water drinking', R.PAPER)),
        ('FIRST STEP', ('Fluid restriction', R.TEAL), ('Central: desmopressin | Nephrogenic: thiazide, treat cause', R.CORAL),
                       ('Cut water intake, treat cause', PP)),
    ]
    y = 806
    for i, (label, *cells) in enumerate(rows):
        c.drawLine(40, y - 6, W - 40, y - 6, paint(hexc('#14213A', 0.12), 'stroke', 2, cap=False))
        text(c, label, 40, y + 22, 19, hexc(R.NEU), 'ins', spacing=3)
        ys = []
        for col, (s, colr) in zip(COLS, cells):
            face = 'sg' if label in ('SERUM SODIUM', 'URINE') else 'ins'
            ys.append(cell(c, col['cx'], y + 56, s, colr, 24, face, 300, 29))
        y = max(ys) + 6
    # anchor box
    by = y + 6
    c.drawRoundRect(skia.Rect.MakeLTRB(40, by, W - 40, by + 140), 24, 24, paint(hexc('#FFF4D6')))
    c.drawRoundRect(skia.Rect.MakeLTRB(40, by, W - 40, by + 140), 24, 24, paint(hexc(R.YEL), 'stroke', 3))
    text(c, 'The Mirror Rule breaks only here:', W / 2, by + 46, 30, hexc(R.YEL_T), 'sg', 'center')
    text(c, 'in primary polydipsia urine AND blood are both dilute.', W / 2, by + 86, 27, hexc(R.PAPER), 'ins', 'center')
    text(c, 'The gate works. The tap is the problem.', W / 2, by + 120, 27, hexc(PP), 'ins', 'center')
    print('bottom', by + 140)
    return surf

if __name__ == '__main__':
    surf = frame()
    surf.makeImageSnapshot().save('splitpoint_lineup_siadh_di_pp.png')
