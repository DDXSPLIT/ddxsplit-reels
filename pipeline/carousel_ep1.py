"""Instagram/TikTok carousel cheat sheet (1080x1350, 4:5) in the DDx Split notebook style - SIADH vs DI vs primary polydipsia."""
import os, math, skia
os.environ['DDX_SHORT'] = '1'
import render_notes as N
import render_v2 as V
from render_light import hexc, paint, text
R = N.R
W, H = 1080, 1350
NAVY, RED, INK, YEL, TEAL, CORAL, PP = N.NAVY, N.RED, N.INK, N.YEL, N.TEAL, N.CORAL, N.PP
font = N.font
COLS = [('SIADH', TEAL), ('DI', CORAL), ('PRIMARY\nPOLYDIPSIA', PP)]

def page(c, n, total):
    c.clear(hexc(N.PAPERC))
    for y in range(170, H, 62): c.drawLine(0, y, W, y, paint(hexc(N.LINE, 0.55), 'stroke', 2, cap=False))
    c.drawLine(80, 0, 80, H, paint(hexc(N.MARGIN, 0.7), 'stroke', 3, cap=False))
    sh = skia.GradientShader.MakeRadial(skia.Point(W / 2, H / 2), 950, [skia.Color(0, 0, 0, 0), skia.Color(90, 70, 30, 40)], [0.55, 1.0])
    c.drawRect(skia.Rect.MakeWH(W, H), skia.Paint(Shader=sh))
    c.drawImageRect(N.M.ICON, skia.Rect.MakeXYWH(40, 40, 64, 64), N.M.SAMP)
    text(c, 'DDx SPLIT', 118, 90, 42, hexc(NAVY), 'anton', spacing=2)
    R.pill(c, W - 110, 72, f'{n}/{total}', 30, NAVY, '#FFFFFF', 'anton', h=56)

def title(c, s, y, size=96, col=NAVY):
    text(c, s, W / 2 + 4, y + 4, size, hexc('#000000', 0.10), 'anton', 'center')
    text(c, s, W / 2, y, size, hexc(col), 'anton', 'center')

def wrap(s, size, face, maxw):
    out = []
    for para in s.split('\n'):
        line = ''
        for w in para.split(' '):
            t = (line + ' ' + w).strip()
            if font(face, size).measureText(t) > maxw and line: out.append(line); line = w
            else: line = t
        out.append(line)
    return out

def cell(c, x, y, w, s, col=INK, size=32, face='nbl'):
    lines = wrap(s, size, face, w - 20)
    for i, ln in enumerate(lines): text(c, ln, x + w / 2, y + i * (size + 6), size, hexc(col), face, 'center')
    return len(lines)

def header_row(c, y, x0=250, cw=270):
    for j, (nm, col) in enumerate(COLS):
        cx = x0 + j * cw + cw / 2
        lines = nm.split('\n')
        r = skia.Rect.MakeLTRB(cx - cw / 2 + 8, y - 46, cx + cw / 2 - 8, y + 30 + 34 * (len(lines) - 1))
        c.drawRoundRect(r, 18, 18, paint(hexc(col)))
        for i, ln in enumerate(lines): text(c, ln, cx, y + 4 + i * 34 + (0 if len(lines) == 1 else -14), 36 if len(lines) == 1 else 30, hexc('#FFFFFF'), 'anton', 'center')

def table(c, rows, y0, rh=118, x0=250, cw=270):
    header_row(c, y0, x0, cw)
    y = y0 + 90
    for k, (lab, vals) in enumerate(rows):
        if k % 2 == 0: c.drawRoundRect(skia.Rect.MakeLTRB(60, y - 8, W - 40, y + rh - 18), 14, 14, paint(hexc('#FFFFFF', 0.65)))
        text(c, lab, 76, y + rh / 2 - 6, 34, hexc(NAVY), 'anton')
        for j, (v, col) in enumerate(vals):
            n = len(wrap(v, 30, 'nbl', cw - 20))
            cell(c, x0 + j * cw, y + rh / 2 - 10 - (n - 1) * 18, cw, v, col, 30)
        y += rh

def footer(c, s='Save this for exam day', col=RED):
    c.drawRoundRect(skia.Rect.MakeLTRB(200, H - 120, W - 200, H - 50), 35, 35, paint(hexc('#FFFFFF', 0.85)))
    text(c, s, W / 2, H - 72, 36, hexc(col), 'nbl', 'center')

# ---------------------------------------------------------------- slides
def s1(c):
    page(c, 1, 6)
    R.pill(c, W / 2, 230, 'CHEAT SHEET', 40, RED, '#FFFFFF', 'anton', h=74)
    title(c, 'SIADH', 420, 170, TEAL); title(c, 'vs  DI', 580, 140, CORAL); title(c, 'vs PRIMARY POLYDIPSIA', 720, 96, PP)
    c.save(); c.translate(W / 2 + 180, 1000); c.scale(0.5, 0.5); c.translate(-560, -900); V.draw_kidney(c, 0.0, 1.0); c.restore()
    text(c, 'Labs, stem clues,', 120, 960, 50, hexc(INK), 'nbl'); text(c, 'next steps', 120, 1022, 50, hexc(INK), 'nbl')
    text(c, 'all on one page', 120, 1084, 50, hexc(RED), 'nbl')
    footer(c, 'Swipe  >>', NAVY)

def s2(c):
    page(c, 2, 6)
    title(c, 'THE LABS', 260, 110)
    table(c, [('ADH', [('TOO MUCH', TEAL), ('missing / ignored', CORAL), ('switched OFF (normal)', PP)]),
              ('GATE', [('stuck OPEN', TEAL), ('stuck SHUT', CORAL), ('works, tap ON', PP)]),
              ('URINE OSM', [('> 100 (conc.)', TEAL), ('< 300 (dilute)', CORAL), ('< 100 (dilute)', PP)]),
              ('SERUM Na', [('LOW', TEAL), ('high-normal', CORAL), ('low-normal', PP)]),
              ('URINE Na', [('> 30', TEAL), ('-', CORAL), ('-', PP)]),
              ('VOLUME', [('euvolemic', TEAL), ('dry if no water', CORAL), ('euvolemic', PP)])], 410, rh=126)
    footer(c)

def s3(c):
    page(c, 3, 6)
    title(c, 'STEM CLUES', 260, 110)
    blocks = [('SIADH', TEAL, ['Smoker + small cell lung cancer', 'New SSRI or carbamazepine', 'Head injury, pneumonia', '+ LOW sodium']),
              ('DI', CORAL, ['Long-term lithium, high calcium (nephro)', 'Pituitary surgery, head trauma (central)', '+ litres of dilute urine']),
              ('PRIMARY POLYDIPSIA', PP, ['Psychiatric history (e.g. schizophrenia)', "Can't stop drinking water", '+ sodium low-normal'])]
    y = 380
    for nm, col, items in blocks:
        R.pill(c, 120 + font('anton', 40).measureText(nm) / 2 + 26, y, nm, 40, col, '#FFFFFF', 'anton', h=70)
        y += 70
        for it in items:
            c.drawCircle(130, y - 12, 9, paint(hexc(col)))
            text(c, it, 158, y, 38, hexc(INK), 'nbl'); y += 58
        y += 40
    footer(c)

def box(c, cx, cy, w, h, s, col, fill='#FFFFFF', fc=INK, size=34, face='nbl'):
    r = skia.Rect.MakeLTRB(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2)
    c.drawRoundRect(r, 18, 18, paint(hexc(fill))); c.drawRoundRect(r, 18, 18, paint(hexc(col), 'stroke', 5))
    lines = s.split('\n')
    for i, ln in enumerate(lines): text(c, ln, cx, cy + size * 0.36 + (i - (len(lines) - 1) / 2) * (size + 6), size, hexc(fc), face, 'center')

def arrow(c, x0, y0, x1, y1, col=INK):
    c.drawLine(x0, y0, x1, y1, paint(hexc(col), 'stroke', 6))
    a = math.atan2(y1 - y0, x1 - x0)
    for da in (2.6, -2.6): c.drawLine(x1, y1, x1 + 24 * math.cos(a + da), y1 + 24 * math.sin(a + da), paint(hexc(col), 'stroke', 6))

def s4(c):
    page(c, 4, 6)
    title(c, 'DI OR POLYDIPSIA?', 260, 100)
    box(c, W / 2, 400, 640, 100, 'Water deprivation test', NAVY, fc=NAVY, size=44)
    arrow(c, 430, 452, 280, 560); arrow(c, 650, 452, 800, 560)
    box(c, 280, 620, 420, 100, 'Urine concentrates', PP, size=36)
    box(c, 800, 620, 400, 100, 'Stays dilute', CORAL, size=36)
    arrow(c, 280, 672, 280, 760); box(c, 280, 820, 420, 96, 'PRIMARY POLYDIPSIA', PP, fill=PP, fc='#FFFFFF', size=40, face='anton')
    arrow(c, 800, 672, 800, 760); box(c, 800, 820, 400, 110, 'DI: now give\ndesmopressin', CORAL, size=34)
    arrow(c, 720, 870, 560, 980); arrow(c, 880, 870, 920, 980)
    box(c, 480, 1050, 440, 110, 'Urine concentrates\n= CENTRAL DI', TEAL, size=34)
    box(c, 900, 1050, 300, 110, 'No change\n= NEPHRO DI', CORAL, size=34)
    footer(c)

def s5(c):
    page(c, 5, 6)
    title(c, 'NEXT STEP', 260, 110)
    blocks = [('SIADH', TEAL, ['Fluid restriction first', 'Severe symptoms: hypertonic saline', 'Correct Na SLOWLY (risk of ODS)']),
              ('CENTRAL DI', TEAL, ['Desmopressin']),
              ('NEPHROGENIC DI', CORAL, ['Thiazide + low-salt diet', 'Lithium-induced: add amiloride']),
              ('PRIMARY POLYDIPSIA', PP, ['Restrict water, treat the cause', 'Avoid desmopressin (Na can crash)'])]
    y = 370
    for nm, col, items in blocks:
        R.pill(c, 120 + font('anton', 38).measureText(nm) / 2 + 26, y, nm, 38, col, '#FFFFFF', 'anton', h=66)
        y += 66
        for it in items:
            c.drawCircle(130, y - 12, 9, paint(hexc(col)))
            text(c, it, 158, y, 38, hexc(INK), 'nbl'); y += 56
        y += 30
    footer(c)

def s6(c):
    page(c, 6, 6)
    title(c, 'THE TRICK', 260, 110)
    text(c, 'Read the urine,', W / 2, 400, 64, hexc(INK), 'nbl', 'center')
    text(c, 'predict the blood', W / 2, 476, 64, hexc(RED), 'nbl', 'center')
    rows = [('SIADH', TEAL, True, 'conc.', False, 'dilute'), ('DI', CORAL, False, 'dilute', True, 'conc.'), ('PRIMARY POLYDIPSIA', PP, False, 'dilute', False, 'dilute')]
    text(c, 'URINE', 650, 590, 40, hexc(NAVY), 'anton', 'center', spacing=3); text(c, 'BLOOD', 900, 590, 40, hexc(NAVY), 'anton', 'center', spacing=3)
    y = 690
    for nm, col, uu, ut, bu, bt in rows:
        R.pill(c, 270, y, nm, 40 if len(nm) < 6 else 28, col, '#FFFFFF', 'anton', h=78)
        R.arrow_up(c, 590, y - 6, 48, hexc(col), not uu); text(c, ut, 625, y + 12, 40, hexc(INK), 'nbl')
        R.arrow_up(c, 840, y - 6, 48, hexc(col), not bu); text(c, bt, 875, y + 12, 40, hexc(INK), 'nbl')
        y += 130
    text(c, 'SIADH & DI: opposite directions', W / 2, 1100, 42, hexc(RED), 'nbl', 'center')
    text(c, 'Primary polydipsia: BOTH dilute', W / 2, 1160, 42, hexc(PP), 'nbl', 'center')
    c.drawRoundRect(skia.Rect.MakeLTRB(170, H - 120, W - 170, H - 50), 35, 35, paint(hexc(NAVY)))
    text(c, 'Follow for a new split every day', W / 2, H - 72, 36, hexc('#FFFFFF'), 'nbl', 'center')

if __name__ == '__main__':
    for i, f in enumerate((s1, s2, s3, s4, s5, s6), 1):
        s = skia.Surface(W, H); f(s.getCanvas()); s.makeImageSnapshot().save(f'carousel_ep1_{i}.png')
    print('ok')
