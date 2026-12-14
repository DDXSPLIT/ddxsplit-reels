"""Carousel cheat sheet - PSGN vs IgA nephropathy (1080x1350)."""
import math, skia
import carousel_ep1 as C1
import render_ep3 as E3
from render_light import hexc, paint, text
N, R = C1.N, C1.R
W, H = C1.W, C1.H
NAVY, RED, INK, YEL = N.NAVY, N.RED, N.INK, N.YEL
PS, IG = E3.PS, E3.IG
font = N.font
TOT = 6

def two_head(c, y):
    for cx, nm, col in ((520, 'PSGN', PS), (850, 'IgA NEPHROPATHY', IG)):
        r = skia.Rect.MakeLTRB(cx - 155, y - 46, cx + 155, y + 30)
        c.drawRoundRect(r, 18, 18, paint(hexc(col)))
        text(c, nm, cx, y + 4, 40 if len(nm) < 6 else 32, hexc('#FFFFFF'), 'anton', 'center')

def two_table(c, rows, y0, rh=150):
    two_head(c, y0)
    y = y0 + 90
    for k, (lab, a, b) in enumerate(rows):
        if k % 2 == 0: c.drawRoundRect(skia.Rect.MakeLTRB(60, y - 8, W - 40, y + rh - 18), 14, 14, paint(hexc('#FFFFFF', 0.65)))
        for i, ln in enumerate(C1.wrap(lab, 34, 'anton', 260)): text(c, ln, 76, y + rh / 2 - 6 + (i - 0.5 * (len(C1.wrap(lab, 34, 'anton', 260)) - 1)) * 40, 34, hexc(NAVY), 'anton')
        for cx, (v, col) in ((520, a), (850, b)):
            lines = C1.wrap(v, 32, 'nbl', 300)
            for i, ln in enumerate(lines):
                text(c, ln, cx, y + rh / 2 - 6 + (i - (len(lines) - 1) / 2) * 38, 32, hexc(col), 'nbl', 'center')
        y += rh

def s1(c):
    C1.page(c, 1, TOT)
    R.pill(c, W / 2, 230, 'CHEAT SHEET', 40, RED, '#FFFFFF', 'anton', h=74)
    C1.title(c, 'PSGN', 450, 200, PS); C1.title(c, 'vs', 560, 70, INK); C1.title(c, 'IgA NEPHROPATHY', 700, 116, IG)
    for i in range(2): N.beaker(c, 700 + i * 170, 960, E3.BLOODY, 2.1)
    text(c, 'Red urine', 120, 930, 60, hexc(INK), 'nbl'); text(c, 'after an infection', 120, 1000, 50, hexc(RED), 'nbl')
    text(c, 'timing, labs, IF & EM', 120, 1070, 40, hexc(INK, 0.75), 'nb')
    C1.footer(c, 'Swipe  >>', NAVY)

def s2(c):
    C1.page(c, 2, TOT); C1.title(c, 'THE STORY', 260, 110)
    two_table(c, [('TIMING', ('1-3 WEEKS after strep throat or skin infection', PS), ('1-3 DAYS after an infection', IG)),
                  ('WHO', ('child', PS), ('young adult (often male)', IG)),
                  ('URINE', ('cola-colored', PS), ('red, again and again', IG)),
                  ('ALSO', ('puffy eyes / edema, high BP', PS), ('usually little else', IG)),
                  ('COURSE', ('most kids recover', PS), ('can slowly progress to CKD', IG))], 410, rh=140)
    C1.footer(c)

def s3(c):
    C1.page(c, 3, TOT); C1.title(c, 'THE LABS', 260, 110)
    two_table(c, [('C3', ('LOW (normal again in ~6-8 wks)', PS), ('NORMAL', IG)),
                  ('ASO / anti-DNase B', ('HIGH', PS), ('normal', IG)),
                  ('SERUM IgA', ('normal', PS), ('may be high', IG))], 430, rh=170)
    c.drawRoundRect(skia.Rect.MakeLTRB(110, 1000, W - 90, 1110), 24, 24, paint(hexc('#FFF7C8')))
    c.drawRoundRect(skia.Rect.MakeLTRB(110, 1000, W - 90, 1110), 24, 24, paint(hexc(YEL), 'stroke', 5))
    text(c, 'Low C3 + recent strep = think PSGN', W / 2, 1068, 40, hexc(INK), 'nbl', 'center')
    C1.footer(c)

def s4(c):
    C1.page(c, 4, TOT); C1.title(c, 'IMMUNOFLUORESCENCE', 260, 96)
    E3.if_field(c, 285, 620, 215, 'psgn', 1.0, 0.4); E3.if_field(c, 795, 620, 215, 'iga', 1.0, 0.4)
    R.pill(c, 285, 890, 'PSGN', 40, PS, '#FFFFFF', 'anton', h=70); R.pill(c, 795, 890, 'IgA', 40, IG, '#FFFFFF', 'anton', h=70)
    for i, (s_, col) in enumerate((('granular IgG + C3', PS), ('"lumpy-bumpy"', INK), ('starry sky', INK))):
        text(c, s_, 285, 980 + i * 52, 36 if i == 0 else 34, hexc(col), 'nbl' if i == 0 else 'nb', 'center')
    for i, (s_, col) in enumerate((('mesangial IgA', IG), ('lights up the', INK), ('mesangial stalks', INK))):
        text(c, s_, 795, 980 + i * 52, 36 if i == 0 else 34, hexc(col), 'nbl' if i == 0 else 'nb', 'center')
    C1.footer(c)

def s5(c):
    C1.page(c, 5, TOT); C1.title(c, 'ELECTRON MICROSCOPY', 260, 92)
    for cx, base, dep, col in ((280, 'p0', 'p1', PS), (800, 'i0', 'i1', IG)):
        c.save(); c.translate(0, -60); E3.em_panel(c, cx, 700, base, dep, col, 1.0, 1.0); c.restore()
    c.save(); c.translate(280, 640)
    E3.tag(c, 'GBM', -168, -48, size=22); E3.tag(c, 'foot processes', 120, 30, size=20)
    c.drawLine(-120, 150, -62, 46, paint(hexc(YEL), 'stroke', 7)); E3.tag(c, 'HUMP', -128, 196, '#FFFFFF', PS, 40); c.restore()
    c.save(); c.translate(800, 640)
    E3.tag(c, 'mesangial cell', 0, 40, size=22)
    c.drawLine(40, 175, 90, 95, paint(hexc(YEL), 'stroke', 7)); c.drawLine(-40, 175, -100, 20, paint(hexc(YEL), 'stroke', 7))
    E3.tag(c, 'DEPOSITS', 0, 205, '#FFFFFF', IG, 36); c.restore()
    text(c, 'Subepithelial humps', 280, 1010, 38, hexc(PS), 'nbl', 'center')
    text(c, 'Mesangial deposits', 800, 1010, 38, hexc(IG), 'nbl', 'center')
    text(c, 'TEM illustrations', W / 2, 1080, 26, hexc(INK, 0.5), 'nb', 'center')
    C1.footer(c)

def s6(c):
    C1.page(c, 6, TOT); C1.title(c, 'THE TRICK', 260, 110)
    text(c, 'Count the days', W / 2, 400, 70, hexc(INK), 'nbl', 'center')
    y = 600
    c.drawLine(120, y, 980, y, paint(hexc('#2B2B33'), 'stroke', 7))
    c.save(); c.translate(130, y); c.scale(0.55, 0.55); E3.ic_virus(c); c.restore()
    text(c, 'infection', 130, y + 80, 30, hexc(INK), 'nb', 'center')
    for x, lab, col, c3, nm in ((370, '1-3 DAYS', IG, 'C3 NORMAL', 'IgA'), (850, '1-3 WEEKS', PS, 'C3 LOW', 'PSGN')):
        c.drawLine(x, y, x, y - 90, paint(hexc(col), 'stroke', 6)); c.drawCircle(x, y, 12, paint(hexc(col)))
        R.pill(c, x, y - 124, lab, 36, col, '#FFFFFF', 'anton', h=64)
        r = skia.Rect.MakeLTRB(x - 135, 740, x + 135, 816); c.drawRoundRect(r, 38, 38, paint(hexc('#FFFFFF'))); c.drawRoundRect(r, 38, 38, paint(hexc(col), 'stroke', 5))
        text(c, c3, x, 792, 40, hexc(col), 'anton', 'center')
        R.pill(c, x, 920, nm, 64, col, '#FFFFFF', 'anton', h=110)
    text(c, 'Days + normal C3 = IgA', W / 2, 1090, 44, hexc(IG), 'nbl', 'center')
    text(c, 'Weeks + low C3 = PSGN', W / 2, 1150, 44, hexc(PS), 'nbl', 'center')
    c.drawRoundRect(skia.Rect.MakeLTRB(170, H - 120, W - 170, H - 50), 35, 35, paint(hexc(NAVY)))
    text(c, 'Follow for a new split every day', W / 2, H - 72, 36, hexc('#FFFFFF'), 'nbl', 'center')

if __name__ == '__main__':
    for i, f in enumerate((s1, s2, s3, s4, s5, s6), 1):
        s = skia.Surface(W, H); f(s.getCanvas()); s.makeImageSnapshot().save(f'ddxsplit_carousel_psgn_iga_{i}.png')
    print('ok')
