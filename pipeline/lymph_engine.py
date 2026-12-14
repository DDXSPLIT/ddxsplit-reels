"""Shared renderer for the lymphoma series (ep15-24).
Each episode is a spec in lymph_specs.py: a hook page that is fully on screen at frame one,
then three teaching pages built from rows that pop in on their spoken cue.
render_epN.py just calls run(N); sfx_epN.py calls sfx(N)."""
import os, sys, json, math, random, subprocess, skia
import render_ep7 as E7
E6, E5, E3, E2, N, M, R = E7.E6, E7.E5, E7.E3, E7.E2, E7.N, E7.M, E7.R
from render_light import hexc, clamp, prog, ease, eout, back, lerp, paint, text
import outro as O

W, H, FPS = 1080, 1920, 30
NAVY, RED, INK, YEL = N.NAVY, N.RED, N.INK, N.YEL
OUT = '#2B2B33'; OL = E2.OL; GREY = '#9AA0AA'; OKG = '#2E8B57'
XF = 0.35
Y0, BANNER_Y, YMAX = 440, 1300, 1225
NOW = [0.0]

# ================================================================== drawing kit
def font_fit(s, face, size, maxw):
    f = N.font(face, size)
    w = f.measureText(s)
    return size if w <= maxw else size * maxw / w

def lymph(c, x, y, r=22, nuc='#4B2C83', cyto='#BFD3F2'):
    c.drawCircle(x, y, r, paint(hexc(cyto))); c.drawCircle(x, y, r, OL(2.5))
    c.drawCircle(x + r * 0.08, y - r * 0.05, r * 0.78, paint(hexc(nuc)))
    c.drawCircle(x - r * 0.2, y - r * 0.25, r * 0.16, paint(hexc('#FFFFFF', 0.25)))

def blob(c, pts, fill, stroke=True, w=5):
    p = skia.Path(); n = len(pts)
    p.moveTo(*pts[0])
    for i in range(n):
        x0, y0 = pts[i]; x1, y1 = pts[(i + 1) % n]
        p.quadTo(x0, y0, (x0 + x1) / 2, (y0 + y1) / 2)
    p.close(); c.drawPath(p, paint(hexc(fill)))
    if stroke: c.drawPath(p, OL(w))
    return p

def bean(c, w=120, h=80, fill='#F2C6CF'):
    p = skia.Path(); p.moveTo(-w, 0); p.cubicTo(-w, -h * 1.3, w, -h * 1.3, w, 0); p.cubicTo(w, h * 1.3, w * 0.1, h * 0.9, 0, h * 0.45)
    p.cubicTo(-w * 0.1, h * 0.9, -w, h * 1.3, -w, 0); p.close()
    c.drawPath(p, paint(hexc(fill))); c.drawPath(p, OL()); return p

def ic_node(kind):
    def f(c, u=9.0):
        p = bean(c)
        c.save(); c.clipPath(p)
        rnd = random.Random(4)
        if kind in ('normal', 'mantle', 'crowded', 'marginal'):
            spots = [(-60, -20), (0, -38), (58, -16), (-20, 22), (40, 26)] if kind != 'crowded' else \
                    [(-80, -10), (-40, -40), (0, -20), (40, -42), (80, -8), (-50, 26), (-6, 22), (40, 18), (78, 34), (-90, 30)]
            r = 26 if kind != 'crowded' else 22
            for x, y in spots:
                if kind == 'mantle': c.drawCircle(x, y, r + 9, paint(hexc('#6A3D9A')))
                if kind == 'marginal': c.drawCircle(x, y, r + 9, paint(hexc('#1F8A8A', 0.8)))
                c.drawCircle(x, y, r, paint(hexc('#F8E6EA' if kind != 'crowded' else '#E8C9F0'))); c.drawCircle(x, y, r, paint(hexc('#8E4A7A'), 'stroke', 3))
        elif kind == 'sheets':
            for i in range(90): c.drawCircle(rnd.uniform(-125, 125), rnd.uniform(-90, 90), rnd.uniform(6, 9), paint(hexc('#5B2C83', 0.85)))
        elif kind == 'nodular':
            for x, y in ((-55, -10), (20, -30), (55, 25), (-15, 30)):
                c.drawCircle(x, y, 34, paint(hexc('#E9B9C6')))
                for j in range(5): c.drawCircle(x + rnd.uniform(-18, 18), y + rnd.uniform(-18, 18), 5, paint(hexc('#5B2C83')))
            pb = paint(hexc('#FFFFFF'), 'stroke', 13)
            c.drawLine(-120, 50, 120, -60, pb); c.drawLine(-20, -100, 30, 100, pb); c.drawLine(-120, -40, 30, 10, pb)
        c.restore()
    return f

def ic_rs(c, u=9.0):
    blob(c, [(-80, -10), (-60, -62), (0, -78), (66, -58), (86, 0), (60, 60), (0, 76), (-62, 58)], '#F3D9E8')
    for x in (-30, 30):
        c.drawOval(skia.Rect.MakeLTRB(x - 30, -38, x + 30, 38), paint(hexc('#7E5BB5'))); c.drawOval(skia.Rect.MakeLTRB(x - 30, -38, x + 30, 38), OL(3))
        c.drawCircle(x, -2, 12, paint(hexc('#C8322B'))); c.drawCircle(x - 3, -6, 4, paint(hexc('#FFFFFF', 0.5)))

def ic_lacunar(c, u=9.0):
    c.drawCircle(0, 0, 78, paint(hexc('#E9B9C6'))); c.drawCircle(0, 0, 78, OL())
    blob(c, [(-48, 0), (-30, -42), (10, -50), (46, -20), (44, 26), (10, 48), (-34, 40)], '#FFFFFF', True, 3)
    blob(c, [(-22, 0), (-12, -22), (10, -24), (24, -4), (16, 18), (-8, 22)], '#F3D9E8', True, 3)
    c.drawCircle(0, 0, 10, paint(hexc('#7E5BB5')))

def ic_eos(c, u=9.0):
    c.drawCircle(0, 0, 66, paint(hexc('#F7C9A8'))); c.drawCircle(0, 0, 66, OL())
    rnd = random.Random(2)
    for i in range(46):
        a, r = rnd.uniform(0, 6.28), rnd.uniform(10, 58); c.drawCircle(r * math.cos(a), r * math.sin(a), 5, paint(hexc('#E0533A')))
    for x in (-22, 22): c.drawOval(skia.Rect.MakeLTRB(x - 20, -26, x + 20, 26), paint(hexc('#5B2C83'))); c.drawOval(skia.Rect.MakeLTRB(x - 20, -26, x + 20, 26), OL(3))
    c.drawLine(-4, 0, 4, 0, paint(hexc('#5B2C83'), 'stroke', 8))

def ic_virus(c, u=9.0): E3.ic_virus(c)
def ic_flame(c, u=9.0): E6.ic_flame(c)
def ic_thyroid(c, u=9.0): E6.ic_thyroid(c)
def face_fn(hair='#3B2A20', kid=False, grey=False):
    def f(c, u=9.0): E3.face(c, '#C9C9C9' if grey else hair, kid)
    return f

def chrom(c, x, y, h, col='#C9B6E8', label=''):
    w = 30
    p = skia.Path(); p.addRoundRect(skia.Rect.MakeLTRB(x - w / 2, y - h / 2, x + w / 2, y - 6), 15, 15); p.addRoundRect(skia.Rect.MakeLTRB(x - w / 2, y + 6, x + w / 2, y + h / 2), 15, 15)
    c.drawPath(p, paint(hexc(col))); c.drawPath(p, OL(4))
    if label: text(c, label, x, y + h / 2 + 46, 40, hexc(OUT), 'anton', 'center')

def ic_trans(src_chr, gene, gcol='#F2B300'):
    def f(c, u=9.0):
        k = ease(clamp((u - 0.3) / 0.9))
        chrom(c, -110, -10, 190, label=src_chr); chrom(c, 110, -10, 190, label='14')
        c.drawRoundRect(skia.Rect.MakeLTRB(95, -40, 125, 0), 6, 6, paint(hexc(NAVY)))
        text(c, 'IgH', 180, -10, 30, hexc(NAVY), 'nbl', 'center')
        x0, y0, x1, y1 = -110, -80, 110, -62
        x = lerp(x0, x1, k); y = lerp(y0, y1, k) - 70 * math.sin(math.pi * k)
        c.drawRoundRect(skia.Rect.MakeLTRB(x - 17, y - 20, x + 17, y + 20), 7, 7, paint(hexc(gcol))); c.drawRoundRect(skia.Rect.MakeLTRB(x - 17, y - 20, x + 17, y + 20), 7, 7, OL(3))
        text(c, gene, x + (0 if k > 0.5 else -0), y - 34, 34, hexc(OUT), 'anton', 'center')
        if k >= 1:
            g = 0.5 + 0.5 * math.sin(u * 6)
            c.drawCircle(x1, y1, 36 + 6 * g, paint(hexc(gcol, 0.25 + 0.2 * g), 'stroke', 6))
    return f

def ic_divide(c, u=9.0):
    s = 0.5 + 0.5 * math.sin(u * 3)
    d = 18 + 22 * s
    for sx in (-1, 1): lymph(c, sx * d, 0, 40)
    for a in range(0, 360, 60):
        r = math.radians(a + u * 40); c.drawCircle(95 * math.cos(r), 70 * math.sin(r), 4, paint(hexc(OUT, 0.4)))

def ic_immortal(c, u=9.0):
    g = 0.5 + 0.5 * math.sin(u * 4)
    c.drawCircle(0, 0, 70 + 4 * g, paint(hexc('#F2B300', 0.25)))
    p = skia.Path(); p.moveTo(0, -78); p.lineTo(64, -50); p.quadTo(64, 40, 0, 80); p.quadTo(-64, 40, -64, -50); p.close()
    c.drawPath(p, paint(hexc('#F2B300', 0.35))); c.drawPath(p, OL(4))
    lymph(c, 0, 4, 40)

def ic_starry(c, u=9.0):
    c.save(); c.drawCircle(0, 0, 120, paint(hexc('#3A2A6E')))
    cp = skia.Path(); cp.addCircle(0, 0, 118); c.clipPath(cp)
    rnd = random.Random(11)
    for i in range(170): c.drawCircle(rnd.uniform(-120, 120), rnd.uniform(-120, 120), rnd.uniform(6, 9), paint(hexc('#5B3FA0')))
    for i, (x, y) in enumerate(((-55, -50), (40, -70), (65, 20), (-20, 30), (-75, 55), (20, 85), (90, -20))):
        tw_ = 0.6 + 0.4 * math.sin(u * 3 + i)
        c.drawCircle(x, y, 18, paint(hexc('#F5EBD0', tw_))); c.drawCircle(x + 4, y + 2, 4, paint(hexc('#8E6A3A', tw_)))
    c.restore(); c.drawCircle(0, 0, 120, OL(6))

def ic_macro(c, u=9.0):
    blob(c, [(-60, 0), (-40, -46), (10, -56), (56, -24), (60, 20), (20, 54), (-36, 44)], '#F5EBD0')
    c.drawCircle(-10, -6, 16, paint(hexc('#7E5BB5'))); c.drawCircle(22, 18, 10, paint(hexc('#8E6A3A'))); c.drawCircle(-24, 22, 8, paint(hexc('#8E6A3A')))

def ic_sheet_cells(c, u=9.0):
    for i, (x, y) in enumerate(((-40, -30), (0, -40), (40, -30), (-60, 6), (-20, 0), (20, 0), (60, 6), (-40, 36), (0, 40), (40, 36))): lymph(c, x, y, 22, '#3A2A6E')

def ic_rocket(c, u=9.0):
    c.save(); c.rotate(-35); c.translate(0, -6 * math.sin(u * 8))
    p = skia.Path(); p.moveTo(0, -70); p.cubicTo(30, -40, 30, 20, 22, 40); p.lineTo(-22, 40); p.cubicTo(-30, 20, -30, -40, 0, -70); p.close()
    c.drawPath(p, paint(hexc('#F3F3F3'))); c.drawPath(p, OL())
    c.drawCircle(0, -14, 12, paint(hexc('#6FB1E8'))); c.drawCircle(0, -14, 12, OL(3))
    for sx in (-1, 1):
        q = skia.Path(); q.moveTo(sx * 22, 10); q.lineTo(sx * 40, 44); q.lineTo(sx * 22, 40); q.close(); c.drawPath(q, paint(hexc('#C8322B'))); c.drawPath(q, OL(3))
    fl = skia.Path(); fl.moveTo(-14, 42); fl.quadTo(0, 90 + 10 * math.sin(u * 20), 14, 42); fl.close(); c.drawPath(fl, paint(hexc('#F07A2E')))
    c.restore()

def ic_snail(c, u=9.0):
    c.translate(4 * math.sin(u * 1.5), 0)
    body = skia.Path(); body.moveTo(-80, 40); body.quadTo(-80, 20, -40, 22); body.lineTo(60, 22); body.quadTo(84, 22, 84, 0); body.lineTo(90, -26)
    body.lineTo(96, 0); body.quadTo(100, 44, 60, 44); body.lineTo(-70, 44); body.close()
    c.drawPath(body, paint(hexc('#E9C27A'))); c.drawPath(body, OL(4))
    c.drawCircle(-6, -14, 46, paint(hexc('#B07A2E'))); c.drawCircle(-6, -14, 46, OL(4))
    sp = skia.Path(); sp.moveTo(-6, -14)
    for i in range(1, 40):
        a = i * 0.4; r = i * 1.0; sp.lineTo(-6 + r * math.cos(a), -14 + r * math.sin(a))
    c.drawPath(sp, OL(3))

def ic_wave(c, u=9.0):
    c.drawLine(-110, 60, 120, 60, OL(4)); c.drawLine(-110, 60, -110, -70, OL(4))
    p = skia.Path(); p.moveTo(-100, 20)
    n = int(clamp(u / 1.2) * 60) if u < 9 else 60
    for i in range(1, max(2, n)):
        x = -100 + i * 3.6; p.lineTo(x, 10 - 40 * math.sin(i * 0.2) - i * 0.4)
    c.drawPath(p, paint(hexc('#2E8B57'), 'stroke', 7))

def ic_bigsmall(c, u=9.0):
    lymph(c, -60, 20, 26); lymph(c, 30, 0, 56, '#5B3FA0', '#D7C9F2')

def ic_chemo(c, u=9.0): E2.ic_bottle(c, 'CHEMO', '#7FB3E0')

def ic_gut(c, u=9.0):
    p = skia.Path(); p.moveTo(-80, -50)
    for i, (x, y) in enumerate(((80, -50), (80, -16), (-80, -16), (-80, 18), (80, 18), (80, 52), (-40, 52))):
        p.lineTo(x, y)
    c.drawPath(p, paint(hexc('#E58C8C'), 'stroke', 28)); c.drawPath(p, paint(hexc('#B9505A'), 'stroke', 4))
    c.drawCircle(40, -16, 16, paint(hexc('#5B2C83')))

def ic_stomach(c, u=9.0):
    p = skia.Path(); p.moveTo(-30, -80); p.lineTo(-10, -80); p.cubicTo(-6, -40, 20, -46, 50, -40); p.cubicTo(100, -26, 90, 60, 30, 70)
    p.cubicTo(-10, 78, -40, 60, -60, 72); p.lineTo(-70, 56); p.cubicTo(-40, 40, -20, 40, -24, 10); p.cubicTo(-30, -20, -36, -50, -30, -80); p.close()
    c.drawPath(p, paint(hexc('#E58C8C'))); c.drawPath(p, OL())
    for x, y in ((20, 0), (40, 30), (0, 40)): c.drawCircle(x, y, 9, paint(hexc('#5B2C83', 0.8)))

def ic_bug(c, u=9.0):
    w = math.sin(u * 5) * 6
    p = skia.Path(); p.moveTo(-70, 10)
    for i in range(1, 15): x = -70 + i * 10; p.lineTo(x, 22 * math.sin(i * 0.55) + w * 0.3)
    c.drawPath(p, paint(hexc('#3D8C5A'), 'stroke', 30)); c.drawPath(p, paint(hexc('#24603C'), 'stroke', 4))
    for j in range(4):
        q = skia.Path(); q.moveTo(70, 20 * math.sin(14 * 0.55)); x0, y0 = 70, 20 * math.sin(14 * 0.55)
        for i in range(1, 12): q.lineTo(x0 + i * 7, y0 - 18 + j * 12 + 6 * math.sin(i * 1.2 + u * 8 + j))
        c.drawPath(q, paint(hexc('#24603C'), 'stroke', 3))
    for ex in (-48, -36): c.drawCircle(ex, 6, 4, paint(hexc('#FFFFFF')))

def ic_pill(c, u=9.0):
    c.save(); c.rotate(-30 + 6 * math.sin(u * 2))
    c.drawRoundRect(skia.Rect.MakeLTRB(-80, -32, 80, 32), 32, 32, paint(hexc('#FFFFFF'))); c.save(); c.clipRect(skia.Rect.MakeLTRB(-80, -40, 0, 40))
    c.drawRoundRect(skia.Rect.MakeLTRB(-80, -32, 80, 32), 32, 32, paint(hexc('#1F8A8A'))); c.restore()
    c.drawRoundRect(skia.Rect.MakeLTRB(-80, -32, 80, 32), 32, 32, OL()); c.restore()

def ic_gland(c, u=9.0):
    E3.face(c, '#3B2A20', False)
    for x, y in ((-48, 30), (48, 30)):
        c.drawOval(skia.Rect.MakeLTRB(x - 18, y - 12, x + 18, y + 12), paint(hexc('#F07A8A'))); c.drawOval(skia.Rect.MakeLTRB(x - 18, y - 12, x + 18, y + 12), OL(3))

def ic_clone(c, u=9.0):
    rnd = random.Random(3)
    for i in range(12):
        x, y = rnd.uniform(-80, 80), rnd.uniform(-55, 55)
        lymph(c, x, y, 18, '#1F8A8A' if i % 4 else '#4B2C83', '#BDE6E6' if i % 4 else '#BFD3F2')

def ic_tube(c, u=9.0):
    c.drawRoundRect(skia.Rect.MakeLTRB(-26, -80, 26, 74), 24, 24, paint(hexc('#FFFFFF'))); c.save(); c.clipRect(skia.Rect.MakeLTRB(-30, -20, 30, 80))
    c.drawRoundRect(skia.Rect.MakeLTRB(-26, -80, 26, 74), 24, 24, paint(hexc('#C8322B'))); c.restore()
    c.drawRoundRect(skia.Rect.MakeLTRB(-26, -80, 26, 74), 24, 24, OL()); c.drawRect(skia.Rect.MakeLTRB(-32, -92, 32, -76), paint(hexc('#7B4BC4')))
    for y in (10, 40): lymph(c, 0, y, 11)

def ic_antibody(c, u=9.0):
    for i, x in enumerate((-50, 0, 50)):
        a = 1.0 if i == 0 else 0.25
        p = paint(hexc('#2E6FB7', a), 'stroke', 10)
        c.drawLine(x, 0, x, 50, p); c.drawLine(x, 0, x - 24, -30, p); c.drawLine(x, 0, x + 24, -30, p)
    R.arrow_up(c, 95, 10, 50, hexc('#C8322B'), True)

def ic_rbc_ab(c, u=9.0):
    E5.rbc(c, 0, 0, 56, pallor=0.4)
    for a in range(0, 360, 60):
        r = math.radians(a); x, y = 70 * math.cos(r), 70 * math.sin(r)
        c.save(); c.translate(x, y); c.rotate(a + 90)
        p = paint(hexc('#2E6FB7'), 'stroke', 5); c.drawLine(0, 0, 0, -18, p); c.drawLine(0, 0, -10, 12, p); c.drawLine(0, 0, 10, 12, p); c.restore()

def ic_smudge(c, u=9.0):
    c.save(); c.drawCircle(0, 0, 120, paint(hexc('#F7EEF0')))
    cp = skia.Path(); cp.addCircle(0, 0, 118); c.clipPath(cp)
    rnd = random.Random(8)
    for i in range(10): E5.rbc(c, rnd.uniform(-100, 100), rnd.uniform(-100, 100), 16, pallor=0.4)
    for x, y in ((-50, -30), (30, 40), (60, -50), (-20, 60)): lymph(c, x, y, 20)
    for x, y in ((10, -10), (-70, 30), (70, 10)):
        p = skia.Path(); p.moveTo(x - 30, y); p.cubicTo(x - 20, y - 26, x + 30, y - 22, x + 34, y + 2); p.cubicTo(x + 20, y + 26, x - 26, y + 22, x - 30, y); p.close()
        c.drawPath(p, paint(hexc('#8E6AC8', 0.75), blur=3)); c.drawPath(p, paint(hexc('#5B2C83', 0.5), 'stroke', 2))
    c.restore(); c.drawCircle(0, 0, 120, OL(6))

def ic_skin(stage='patch'):
    def f(c, u=9.0):
        c.drawRoundRect(skia.Rect.MakeLTRB(-90, -60, 90, 60), 18, 18, paint(hexc('#F1C7A5'))); c.drawRoundRect(skia.Rect.MakeLTRB(-90, -60, 90, 60), 18, 18, OL())
        if stage == 'patch':
            for x, y, r in ((-30, -10, 26), (34, 18, 20), (10, -30, 14)): c.drawCircle(x, y, r, paint(hexc('#D96A6A', 0.45)))
        elif stage == 'plaque':
            blob(c, [(-50, -20), (-10, -40), (40, -26), (50, 20), (0, 36), (-44, 22)], '#C4505A', True, 3)
        else:
            c.drawCircle(-10, 0, 44, paint(hexc('#A8323C'))); c.drawCircle(-10, 0, 44, OL(4)); c.drawCircle(-24, -14, 10, paint(hexc('#FFFFFF', 0.3)))
    return f

def ic_pautrier(c, u=9.0):
    c.drawRect(skia.Rect.MakeLTRB(-130, -70, 130, 0), paint(hexc('#F1C7A5'))); c.drawRect(skia.Rect.MakeLTRB(-130, 0, 130, 70), paint(hexc('#F6E1CF')))
    wv = skia.Path(); wv.moveTo(-130, 0)
    for i in range(1, 27): wv.lineTo(-130 + i * 10, 10 * math.sin(i * 0.8))
    c.drawPath(wv, OL(4)); c.drawRect(skia.Rect.MakeLTRB(-130, -70, 130, 70), OL(4))
    for cx in (-60, 50):
        c.drawCircle(cx, -32, 30, paint(hexc('#FFFFFF', 0.7)))
        for j in range(5): lymph(c, cx + 14 * math.cos(j * 1.3), -32 + 12 * math.sin(j * 1.3), 10, '#A23B72', '#F2D0E2')

def cerebriform(c, x, y, r, col='#A23B72'):
    p = skia.Path(); n = 80
    for i in range(n + 1):
        a = i / n * 2 * math.pi; rr = r * (1 + 0.12 * math.sin(a * 9) + 0.05 * math.sin(a * 17))
        (p.moveTo if i == 0 else p.lineTo)(x + rr * math.cos(a), y + rr * math.sin(a))
    p.close(); c.drawPath(p, paint(hexc(col))); c.drawPath(p, OL(3))
    for k in range(4):
        q = skia.Path(); q.moveTo(x - r * 0.7, y - r * 0.45 + k * r * 0.3)
        for i in range(1, 15): q.lineTo(x - r * 0.7 + i * r * 0.1, y - r * 0.45 + k * r * 0.3 + r * 0.08 * math.sin(i * 1.4 + k))
        c.drawPath(q, paint(hexc('#5A1E40'), 'stroke', 3))

def ic_sezary(c, u=9.0):
    c.drawCircle(0, 0, 80, paint(hexc('#F2D0E2'))); c.drawCircle(0, 0, 80, OL()); cerebriform(c, 0, 0, 58)

def ic_flower(c, u=9.0):
    c.drawCircle(0, 0, 84, paint(hexc('#FBE3CF'))); c.drawCircle(0, 0, 84, OL())
    for i in range(6):
        a = i / 6 * 2 * math.pi + 0.05 * math.sin(u * 2)
        c.save(); c.rotate(math.degrees(a)); c.drawOval(skia.Rect.MakeLTRB(10, -18, 66, 18), paint(hexc('#B04A1E'))); c.drawOval(skia.Rect.MakeLTRB(10, -18, 66, 18), OL(3)); c.restore()
    c.drawCircle(0, 0, 16, paint(hexc('#8A3A16'))); c.drawCircle(0, 0, 16, OL(3))

def ic_bone_holes(c, u=9.0):
    E2.ic_bone(c)
    c.save(); c.rotate(-30)
    for x in (-24, 4, 28): c.drawCircle(x, 0, 7, paint(hexc('#8A6A4A')))
    c.restore()

def ic_osteoclast(c, u=9.0):
    blob(c, [(-80, 0), (-60, -40), (0, -52), (64, -36), (84, 8), (50, 44), (-10, 50), (-64, 36)], '#E8B4A0')
    for x, y in ((-36, -10), (-6, -20), (26, -12), (50, 6), (-20, 20), (12, 18)): c.drawCircle(x, y, 11, paint(hexc('#7E3A5B')))
    c.drawLine(-90, 62, 90, 62, paint(hexc('#FFFDF5'), 'stroke', 16)); c.drawLine(-90, 62, 90, 62, OL(3))

def ic_switch(c, u=9.0):
    c.drawRoundRect(skia.Rect.MakeLTRB(-70, -36, 70, 36), 36, 36, paint(hexc('#2E8B57'))); c.drawRoundRect(skia.Rect.MakeLTRB(-70, -36, 70, 36), 36, 36, OL())
    c.drawCircle(34, 0, 28, paint(hexc('#FFFFFF'))); c.drawCircle(34, 0, 28, OL(3)); text(c, 'ON', -22, 14, 34, hexc('#FFFFFF'), 'anton', 'center')

def ic_cycle(c, u=9.0):
    c.drawCircle(0, 0, 66, paint(hexc(OUT), 'stroke', 6))
    for i, lab in enumerate(('G1', 'S', 'G2', 'M')):
        a = -math.pi / 2 + i * math.pi / 2; text(c, lab, 96 * math.cos(a), 96 * math.sin(a) + 12, 32, hexc(OUT), 'anton', 'center')
    a = -math.pi / 2 + (u * 2.5) % (2 * math.pi)
    c.drawCircle(66 * math.cos(a), 66 * math.sin(a), 13, paint(hexc('#6A3D9A')))

def ic_cells2(c, u=9.0):
    lymph(c, -50, 0, 44, '#6A3D9A', '#E2D4F2'); lymph(c, 50, 0, 44, '#2E6FB7', '#CFE0F5')
    text(c, '?', 0, 16, 60, hexc(OUT), 'anton', 'center')

def ic_four(c, u=9.0):
    for i, col in enumerate(('#2E6FB7', '#C8322B', '#2E8B57', '#6B6B6B')):
        x = -96 + i * 64; y = 8 * math.sin(u * 3 + i)
        c.drawCircle(x, y, 28, paint(hexc(col))); c.drawCircle(x, y, 28, OL(3)); text(c, '?', x, y + 14, 38, hexc('#FFFFFF'), 'anton', 'center')

def ic_neck(c, u=9.0):
    E3.face(c, '#3B2A20', False)
    c.drawRect(skia.Rect.MakeLTRB(-26, 50, 26, 100), paint(hexc(N.SKIN))); c.drawLine(-26, 50, -26, 100, OL(4)); c.drawLine(26, 50, 26, 100, OL(4))
    g = 1 + 0.12 * math.sin(u * 4)
    c.drawCircle(30, 76, 14 * g, paint(hexc('#E58C8C'))); c.drawCircle(30, 76, 14 * g, OL(3))

def ic_chain(mode):
    pts = [(-40, -110), (-30, -60), (-30, -10), (-20, 40), (-10, 90)] if mode == 'line' else [(-40, -110), (60, -20), (-70, 30), (30, 100), (90, 70)]
    def f(c, u=9.0):
        c.drawCircle(0, -150, 34, paint(hexc(N.SKIN))); c.drawCircle(0, -150, 34, OL(4))
        body = skia.Path(); body.moveTo(-70, -100); body.lineTo(70, -100); body.lineTo(60, 130); body.lineTo(-60, 130); body.close()
        c.drawPath(body, paint(hexc('#FFFFFF', 0.7))); c.drawPath(body, OL(4))
        n = clamp(u / 0.35)
        for i, (x, y) in enumerate(pts):
            on = n * len(pts) > i
            if mode == 'line' and i and on: c.drawLine(pts[i - 1][0], pts[i - 1][1], x, y, paint(hexc('#7B4BC4'), 'stroke', 5))
            c.drawCircle(x, y, 15, paint(hexc('#7B4BC4' if on and mode == 'line' else '#2E6FB7' if on else '#DDDDDD'))); c.drawCircle(x, y, 15, OL(3))
    return f

def ic_check(c, u=9.0):
    c.drawCircle(0, 0, 56, paint(hexc(OKG))); c.drawCircle(0, 0, 56, OL())
    p = skia.Path(); p.moveTo(-26, 2); p.lineTo(-6, 22); p.lineTo(28, -20); c.drawPath(p, paint(hexc('#FFFFFF'), 'stroke', 12))

def ic_calcium(c, u=9.0):
    c.drawCircle(0, 0, 58, paint(hexc('#FFFFFF'))); c.drawCircle(0, 0, 58, paint(hexc(RED), 'stroke', 6))
    text(c, 'Ca', -10, 16, 48, hexc(OUT), 'anton', 'center'); R.arrow_up(c, 32, 0, 40, hexc(RED))

def ic_cell(c, u=9.0): lymph(c, 0, 0, 50)
def ic_cluster(c, u=9.0):
    for x, y in ((-50, -20), (0, -36), (50, -16), (-26, 26), (26, 30), (72, 30), (-72, 26)): lymph(c, x, y, 26, '#2E6FB7')

ICONS = dict(node=ic_node('normal'), sheets=ic_node('sheets'), nodular=ic_node('nodular'), crowded=ic_node('crowded'), mantle=ic_node('mantle'),
             marginal=ic_node('marginal'), rs=ic_rs, lacunar=ic_lacunar, eos=ic_eos, virus=ic_virus, flame=ic_flame, thyroid=ic_thyroid,
             kid=face_fn(kid=True), adult=face_fn(), old=face_fn(grey=True), woman=face_fn('#8A4B1E'), divide=ic_divide, immortal=ic_immortal,
             starry=ic_starry, macro=ic_macro, sheetcells=ic_sheet_cells, rocket=ic_rocket, snail=ic_snail, wave=ic_wave, bigsmall=ic_bigsmall,
             chemo=ic_chemo, gut=ic_gut, stomach=ic_stomach, bug=ic_bug, pill=ic_pill, gland=ic_gland, clone=ic_clone, tube=ic_tube,
             antibody=ic_antibody, rbc_ab=ic_rbc_ab, smudge=ic_smudge, patch=ic_skin('patch'), plaque=ic_skin('plaque'), tumor=ic_skin('tumor'),
             pautrier=ic_pautrier, sezary=ic_sezary, flower=ic_flower, bone=ic_bone_holes, osteoclast=ic_osteoclast, switch=ic_switch, cycle=ic_cycle,
             cells2=ic_cells2, four=ic_four, neck=ic_neck, chain=ic_chain('line'), scatter=ic_chain('scatter'), check=ic_check, calcium=ic_calcium,
             cell=ic_cell, cluster=ic_cluster,
             t814=ic_trans('8', 'MYC'), t1418=ic_trans('18', 'BCL2', '#2E8B57'), t1114=ic_trans('11', 'CYCLIN D1', '#6A3D9A'))

def draw_icon(c, name, x, y, k, s, u):
    if k <= 0: return
    c.save(); c.translate(x, y); c.scale(s * k, s * k); c.saveLayerAlpha(None, int(255 * clamp(k))); ICONS[name](c, u); c.restore(); c.restore()

# ================================================================== episode state
SPEC = None; EPN = None; cue = S0 = S1 = None
DUR = T_END = OUTRO_T = None; PAGES = []; TICKS = []

def setup(n):
    global SPEC, EPN, cue, S0, S1, DUR, T_END, OUTRO_T, PAGES, TICKS
    from lymph_specs import SPECS
    EPN, SPEC = n, SPECS[n]
    D = json.load(open(os.environ.get(f'EP{n}_TIMING', f'timing_ep{n}.json')))
    M.WORDS = D['words']; M.SECS = {s['sec']: s for s in D['secs']}; M.CHUNKS = M.make_chunks()
    M.KEY.update({k.lower(): v for k, v in SPEC.get('key', {}).items()})
    cue, S0, S1 = M.cue, M.S0, M.S1
    T_END = S1('04') + 0.3; DUR = round(T_END + 1.2, 2); OUTRO_T = None
    if O.enabled(): OUTRO_T, DUR = O.timing(S1('04')); T_END = min(T_END, OUTRO_T)
    M.T_END = N.T_END = T_END; M.DUR = N.DUR = DUR
    PAGES = [('01', 0.0, S0('02') - 0.3), ('02', S0('02') - 0.3, S0('03') - 0.3), ('03', S0('03') - 0.3, S0('04') - 0.3), ('04', S0('04') - 0.3, DUR + 1)]
    TICKS = [cue('04', 'read the caption')]
    for sec in ('02', '03', '04'):
        for row in SPEC[sec]['rows']:
            for ph in row_cues(row): TICKS.append(cue(sec, ph))
    # sanity: content must fit above the treatment banner
    for sec in ('02', '03', '04'):
        y = Y0 + sum(row_h(r) for r in SPEC[sec]['rows'])
        if y > (YMAX if sec == '04' else 1330): print(f'WARN ep{n} page {sec} rows end at {y}', file=sys.stderr)

def row_cues(row):
    k = row[0]
    if k in ('ic', 'tag', 'chips', 'big', 'tl', 'ladder'): return [row[1]]
    if k == 'two': return [row[1], row[3]]
    if k == 'seq': return [x[0] for x in row[1]]
    if k == 'cols': return [ph for col in row[1] for _, ph in col[2]]
    return []

def row_h(row):
    return dict(ic=170, tag=105, chips=125, big=300, tl=80, two=360, seq=250, ladder=380,
                cols=130 + 92 * max(len(c[2]) for c in row[1]) if row[0] == 'cols' else 0).get(row[0], 0)

# ================================================================== row drawing
def pill_chip(c, x, y, label, col, t0, t, arrow=None, size=44):
    k = back(prog(t, t0, t0 + 0.35))
    if k <= 0: return
    f1 = N.font('anton', size); w = f1.measureText(label) + (120 if arrow else 70)
    c.save(); c.translate(x, y); c.scale(k, k)
    r = skia.Rect.MakeLTRB(-w / 2, -42, w / 2, 42)
    c.drawRoundRect(r, 42, 42, paint(hexc('#FFFFFF'))); c.drawRoundRect(r, 42, 42, paint(hexc(col), 'stroke', 5))
    c.drawString(label, -w / 2 + 35, size * 0.36, f1, paint(hexc(OUT)))
    if arrow: R.arrow_up(c, w / 2 - 46, -2, 42, hexc(col), arrow == 'down')
    c.restore()

def chip_w(label, arrow=None, size=44): return N.font('anton', size).measureText(label) + (120 if arrow else 70)

def tagp(c, x, y, lab, col, t0, t, size=40, h=78):
    k = back(prog(t, t0, t0 + 0.35))
    if k <= 0: return
    size = font_fit(lab, 'anton', size, 900)
    c.save(); c.translate(x, y); c.scale(k, k); R.pill(c, 0, 0, lab, size, col, '#FFFFFF', 'anton', h=h); c.restore()

def segs_fit(segs, face, size, maxw):
    tot = sum(N.font(face, size).measureText(s) for s, _ in segs)
    return size if tot <= maxw else size * maxw / tot

def draw_row(c, sec, row, y, t):
    kind = row[0]
    if kind == 'ic':
        _, ph, ic, segs, sub = (row + (None,))[:5]
        t0 = cue(sec, ph)
        draw_icon(c, ic, 190, y + 80, back(prog(t, t0, t0 + 0.4)), 0.95, t - t0)
        sz = segs_fit(segs, 'nbl', 46, 690)
        N.write(c, segs, 330, y + (78 if sub else 96), sz, t0 + 0.1, t, 'nbl')
        if sub: N.write(c, [(sub, INK)], 332, y + 128, segs_fit([(sub, 0)], 'nb', 32, 690), t0 + 0.3, t, 'nb')
    elif kind == 'tag':
        _, ph, lab, col = row; tagp(c, W / 2, y + 50, lab, col, cue(sec, ph), t)
    elif kind == 'tl':
        _, ph, segs = row
        sz = segs_fit(segs, 'nbl', 44, 900); tot = sum(N.font('nbl', sz).measureText(s) for s, _ in segs)
        N.write(c, segs, W / 2 - tot / 2, y + 52, sz, cue(sec, ph), t, 'nbl')
    elif kind == 'chips':
        _, ph, chips = row; t0 = cue(sec, ph)
        ws = [chip_w(lab, (ch[2] if len(ch) > 2 else None)) for ch in chips for lab in [ch[0]]]
        gap = 30; tot = sum(ws) + gap * (len(ws) - 1); x = W / 2 - tot / 2
        for i, ch in enumerate(chips):
            pill_chip(c, x + ws[i] / 2, y + 60, ch[0], ch[1], t0 + 0.15 * i, t, ch[2] if len(ch) > 2 else None); x += ws[i] + gap
    elif kind == 'big':
        _, ph, ic, s = row[:4]; t0 = cue(sec, ph)
        draw_icon(c, ic, W / 2, y + 150, back(prog(t, t0, t0 + 0.45)), s, t - t0)
    elif kind == 'two':
        _, ph1, a, ph2, b = row
        for x, ph, (ic, lab, col) in ((290, ph1, a), (790, ph2, b)):
            t0 = cue(sec, ph); k = back(prog(t, t0, t0 + 0.4))
            if k <= 0: continue
            c.save(); c.translate(x, y + 150); c.scale(k, k)
            r = skia.Rect.MakeLTRB(-230, -140, 230, 190)
            c.drawRoundRect(r, 30, 30, paint(hexc('#FFFFFF'))); c.drawRoundRect(r, 30, 30, paint(hexc(col), 'stroke', 7)); c.restore()
            draw_icon(c, ic, x, y + 125, k, 1.0, t - t0)
            tagp(c, x, y + 290, lab, col, t0 + 0.15, t, 36, 70)
    elif kind == 'seq':
        items = row[1]; n = len(items); xs = [W / 2 + (i - (n - 1) / 2) * 320 for i in range(n)]
        for i, (ph, ic, lab, col) in enumerate(items):
            t0 = cue(sec, ph); draw_icon(c, ic, xs[i], y + 90, back(prog(t, t0, t0 + 0.4)), 1.0, t - t0)
            tagp(c, xs[i], y + 200, lab, col, t0 + 0.1, t, 34, 64)
            if i and t >= t0: R.arrow_up if False else None
            if i:
                k = eout(prog(t, t0 - 0.1, t0 + 0.2))
                if k > 0:
                    xa, xb = xs[i - 1] + 105, xs[i] - 105
                    c.drawLine(xa, y + 90, lerp(xa, xb, k), y + 90, paint(hexc(OUT, 0.7), 'stroke', 6))
                    if k >= 1: c.drawLine(xb, y + 90, xb - 14, y + 78, paint(hexc(OUT, 0.7), 'stroke', 6)); c.drawLine(xb, y + 90, xb - 14, y + 102, paint(hexc(OUT, 0.7), 'stroke', 6))
    elif kind == 'ladder':
        _, ph, items = row; base = cue(sec, ph)
        for i, it in enumerate(items):
            lab, col = it[0], it[1]; t0 = cue(sec, it[2]) if len(it) > 2 and it[2] else base + 0.12 * i
            k = eout(prog(t, t0, t0 + 0.4))
            if k <= 0: continue
            wbar = 880 - i * 110; yy = y + 20 + i * 90
            c.drawRoundRect(skia.Rect.MakeLTRB(100, yy, 100 + wbar * k, yy + 72), 20, 20, paint(hexc(col)))
            if k > 0.6: text(c, lab, 130, yy + 52, font_fit(lab, 'anton', 40, wbar - 60), hexc('#FFFFFF'), 'anton')
    elif kind == 'cols':
        cols = row[1]; xs = (290, 790)
        for (head, col, chips), x in zip(cols, xs):
            t0 = cue(sec, chips[0][1]) - 0.2
            tagp(c, x, y + 50, head, col, t0, t, 42, 84)
            for j, (lab, ph) in enumerate(chips): pill_chip(c, x, y + 150 + j * 92, lab, col, cue(sec, ph), t, None, 40)
        k = eout(prog(t, cue(sec, cols[0][2][0][1]) - 0.3, cue(sec, cols[0][2][0][1])))
        if k > 0: c.drawLine(W / 2, y + 10, W / 2, y + row_h(row), paint(hexc(OUT, 0.18 * k), 'stroke', 4))

# ================================================================== pages
def punch(t, t0=0.0, d=0.45, amt=0.10):
    return 1.0 + amt * math.exp(-max(0.0, t - t0) / d * 3) * math.cos(max(0.0, t - t0) * 14)

def hook(c, t):
    h = SPEC['hook']; k = punch(t)
    lines = h['big']; sizes = h.get('sizes', [140, 96][:len(lines)])
    yy = 300
    for i, segs in enumerate(lines):
        sz = segs_fit(segs, 'anton', sizes[i], 960); tot = sum(N.font('anton', sz).measureText(s) for s, _ in segs)
        c.save(); c.translate(W / 2, yy); c.scale(k, k); x = -tot / 2
        for s, col in segs: text(c, s, x + 4, 5, sz, hexc('#000000', 0.10), 'anton'); text(c, s, x, 0, sz, hexc(col), 'anton'); x += N.font('anton', sz).measureText(s)
        c.restore(); yy += sz * 0.95 + 10
    sub = h['sub']; sz = font_fit(sub, 'nbl', 46, 940)
    text(c, sub, W / 2, yy + 30, sz, hexc(INK), 'nbl', 'center')
    yc = max(820, yy + 330)
    for i, (x, col) in enumerate(((290, h['col']), (790, NAVY))):
        kk = punch(t, 0.06 * i, 0.5, 0.06)
        c.save(); c.translate(x, yc); c.scale(kk, kk)
        r = skia.Rect.MakeLTRB(-235, -230, 235, 230)
        c.drawRoundRect(r, 34, 34, paint(hexc('#FFFFFF'))); c.drawRoundRect(r, 34, 34, paint(hexc(col), 'stroke', 7))
        c.restore()
    draw_icon(c, h['art'], 290, yc - 10, 1.0, h.get('art_s', 1.25), t + 0.5)
    c.save(); c.translate(790, yc - 30); c.rotate(6 * math.sin(t * 3)); text(c, '?', 0, 70, 220, hexc(NAVY), 'anton', 'center'); c.restore()
    text(c, h['mystery'], 790, yc + 185, font_fit(h['mystery'], 'anton', 46, 420), hexc(NAVY), 'anton', 'center')
    ts = cue('01', 'Stay to the end')
    kb = 1.0 + 0.08 * math.sin(math.pi * clamp(prog(t, ts, ts + 0.5)))
    lab = h['banner']; bs = font_fit(lab, 'anton', 56, 860)
    c.save(); c.translate(W / 2, yc + 300); c.scale(kb, kb); c.rotate(-3)
    wv = N.font('anton', bs).measureText(lab) + 80
    c.drawRoundRect(skia.Rect.MakeLTRB(-wv / 2, -56, wv / 2, 56), 20, 20, paint(hexc(YEL)))
    text(c, lab, 0, bs * 0.36, bs, hexc(NAVY), 'anton', 'center'); c.restore()

def page(c, t, sec):
    p = SPEC[sec]
    ttl = p['title']; size = font_fit(ttl, 'anton', 96, 980)
    N.title(c, ttl, 330, size, p['col'], S0(sec) - 0.1, t)
    y = Y0
    for row in p['rows']:
        draw_row(c, sec, row, y, t); y += row_h(row)
    if sec == '04':
        tc = cue('04', 'read the caption'); kb = back(prog(t, tc, tc + 0.4))
        if kb > 0:
            c.save(); c.translate(W / 2, BANNER_Y); c.scale(kb, kb); c.rotate(-2)
            c.drawRoundRect(skia.Rect.MakeLTRB(-360, -52, 360, 52), 20, 20, paint(hexc(YEL)))
            text(c, 'TREATMENT: READ THE CAPTION', 0, 18, 46, hexc(NAVY), 'anton', 'center'); c.restore()

def frame(t):
    NOW[0] = t
    surf = skia.Surface(W, H); c = surf.getCanvas(); N.paper(c)
    for name, a, b in PAGES:
        if t < a - 1e-6 or t >= b + XF: continue
        kin = ease(prog(t, a, a + XF)) if a > 0 else 1.0; kout = ease(prog(t, b, b + XF))
        alpha = kin * (1 - kout)
        if alpha <= 0: continue
        dx = (1 - kin) * 140 - kout * 140
        c.save(); c.translate(dx, 0); c.saveLayerAlpha(None, int(255 * alpha))
        hook(c, t) if name == '01' else page(c, t, name)
        c.restore(); c.restore()
    N.chrome(c, t)
    M.captions(c, t)
    if OUTRO_T is not None: O.draw(c, t, OUTRO_T, NAVY, YEL)
    return surf.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType)

def render_range(i0, i1, path):
    tmp = path + '.part.mp4'
    ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', f'{W}x{H}', '-r', str(FPS),
                           '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', tmp], stdin=subprocess.PIPE)
    for i in range(i0, i1): ff.stdin.write(frame(i / FPS).tobytes())
    ff.stdin.close()
    if ff.wait() == 0: os.replace(tmp, path)

def run(n):
    setup(n)
    if __import__('__main__').__name__ != '__main__' or len(sys.argv) < 2: return
    if sys.argv[1] == 'stills':
        for ts in sys.argv[2:]: skia.Image.fromarray(frame(float(ts)), colorType=skia.kRGBA_8888_ColorType).save(f'e{n}_{ts}.png')
    elif sys.argv[1] == 'part':
        k, m = int(sys.argv[2]), int(sys.argv[3]); NF = int(DUR * FPS)
        render_range(NF * k // m, NF * (k + 1) // m, f'e{n}_part{k}.mp4')
    else: print('DUR', DUR, 'OUTRO', OUTRO_T if OUTRO_T is not None else '')

def sfx(n):
    import numpy as np, wave
    from sfx_full import whoosh, tick, pop
    setup(n)
    SR = 44100; out = np.zeros(int(SR * DUR))
    def add(sig, t, g=1.0):
        i = int(t * SR); j = min(len(out), i + len(sig))
        if 0 <= i < len(out): out[i:j] += g * sig[:j - i]
    for name, a, b in PAGES[1:]: add(whoosh(0.35), a - 0.05, 0.28)
    add(pop(420, 0.2), cue('01', 'Stay to the end'), 0.35)
    for tt in sorted(set(round(x, 2) for x in TICKS)): add(tick(1200, 0.035), tt, 0.14)
    out = out / max(1e-9, np.max(np.abs(out))) * 0.8
    with wave.open(f'sfx_ep{n}.wav', 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out * 32767).astype(np.int16).tobytes())
    print('ok', DUR)
