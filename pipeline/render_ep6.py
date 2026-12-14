"""DDx Split ep6 - the anemia map (MCV -> micro / normo (retic) / macro), notebook layout."""
import os, sys, json, math, random, subprocess, skia
import render_ep5 as E5
import render_v2 as V
E3, E2, N, M, R = E5.E3, E5.E2, E5.N, E5.M, E5.R
from render_light import hexc, clamp, prog, ease, eout, back, lerp, paint, text

W, H, FPS = 1080, 1920, 30
D = json.load(open(os.environ.get('EP6_TIMING', 'timing_ep6.json')))
M.WORDS = D['words']; M.SECS = {s['sec']: s for s in D['secs']}; M.CHUNKS = M.make_chunks()
M.KEY.update({'microcytic': '#FFB08A', 'normocytic': '#9CC3FF', 'macrocytic': '#D2B8FF', 'mcv': R.CAP_YEL, 'mcv.': R.CAP_YEL})
cue, S0, S1 = M.cue, M.S0, M.S1
T_END = S1('05') + float(os.environ.get('END_GAP', '0.3')); DUR = round(T_END + float(os.environ.get('END_HOLD', '0.6')), 2)
M.T_END = N.T_END = T_END; M.DUR = N.DUR = DUR
NAVY, RED, INK, YEL = N.NAVY, N.RED, N.INK, N.YEL
MI, NO, MA = '#B5542C', '#2E6FB7', '#7B4BC4'
OUT = '#2B2B33'; OL = E2.OL
write, title, icon, chip = N.write, N.title, E2.icon, E3.chip
rbc = E5.rbc
PAGES = [('p1', 0.0, S0('02') - 0.3), ('p2', S0('02') - 0.3, S0('03') - 0.3), ('p3', S0('03') - 0.3, S0('04') - 0.3),
         ('p4', S0('04') - 0.3, S0('05') - 0.3), ('p5', S0('05') - 0.3, DUR + 1)]   # no separate end card
XF = 0.4

# ------------------------------------------------------------------ icons
def ic_flame(c):
    p = skia.Path(); p.moveTo(0, 60); p.cubicTo(-56, 50, -60, -10, -20, -40); p.cubicTo(-22, -10, -6, -6, 0, -10)
    p.cubicTo(-4, -40, 10, -60, 20, -70); p.cubicTo(24, -40, 60, -20, 50, 20); p.cubicTo(44, 50, 20, 62, 0, 60); p.close()
    c.drawPath(p, paint(hexc('#F07A2E'))); c.drawPath(p, OL())
    q = skia.Path(); q.moveTo(0, 50); q.cubicTo(-26, 44, -26, 10, -4, -6); q.cubicTo(4, 14, 26, 18, 22, 34); q.cubicTo(18, 46, 10, 50, 0, 50); q.close()
    c.drawPath(q, paint(hexc('#FFD24A')))
def ic_sidero(c):
    c.drawCircle(0, 0, 56, paint(hexc('#E9D9F2'))); c.drawCircle(0, 0, 56, OL(4))
    c.drawCircle(0, 0, 26, paint(hexc('#6A3D9A')))
    for i in range(12):
        a = i / 12 * 2 * math.pi; c.drawCircle(36 * math.cos(a), 36 * math.sin(a), 6, paint(hexc('#1F4E9C')))
def ic_target(c): rbc(c, 0, 0, 52, pallor=0.7, pale=0.2, target=True)
def ic_iron(c):
    c.save(); c.scale(0.55, 0.55); E5.ic_gauge(c, 0.05, MI); c.restore()
def ic_kidney(c):
    c.save(); c.scale(0.28, 0.28); c.translate(-560, -900); V.draw_kidney(c, 0.0, 1.0); c.restore()
def ic_marrow(c):
    c.drawOval(skia.Rect.MakeLTRB(-62, -50, 62, 50), paint(hexc('#EFE3C8'))); c.drawOval(skia.Rect.MakeLTRB(-62, -50, 62, 50), OL())
    c.drawOval(skia.Rect.MakeLTRB(-44, -32, 44, 32), paint(hexc('#FFF4C8'))); c.drawOval(skia.Rect.MakeLTRB(-44, -32, 44, 32), OL(3))
    for x, y in ((-18, -6), (14, 10)): c.drawCircle(x, y, 6, paint(hexc('#C2464A')))
    text(c, 'empty', 0, 76, 22, hexc(OUT, 0.7), 'nb', 'center')
def ic_drop(c):
    p = skia.Path(); p.moveTo(0, -60); p.cubicTo(30, -20, 48, 10, 40, 30); p.cubicTo(30, 60, -30, 60, -40, 30); p.cubicTo(-48, 10, -30, -20, 0, -60); p.close()
    c.drawPath(p, paint(hexc('#C8322B'))); c.drawPath(p, OL()); c.drawOval(skia.Rect.MakeLTRB(-22, 0, -10, 24), paint(hexc('#FFFFFF', 0.5)))
def ic_broken(c):
    rbc(c, 0, 0, 52, pallor=0.4)
    p = skia.Path(); p.moveTo(-10, -56); p.lineTo(6, -24); p.lineTo(-8, 0); p.lineTo(10, 22); p.lineTo(-4, 56)
    c.drawPath(p, paint(hexc(N.PAPERC), 'stroke', 10)); c.drawPath(p, paint(hexc(OUT), 'stroke', 3))
def ic_neutro(c):
    c.drawCircle(0, 0, 58, paint(hexc('#F3E3EE'))); c.drawCircle(0, 0, 58, OL(4))
    pts = [(-30, -14), (-14, -30), (8, -28), (28, -12), (26, 14), (6, 26), (-18, 22)]
    for (ax, ay), (bx, by) in zip(pts, pts[1:]): c.drawLine(ax, ay, bx, by, paint(hexc('#5B2A86'), 'stroke', 4))
    for x, y in pts: c.drawCircle(x, y, 11, paint(hexc('#6A3D9A')))
def ic_bottle(c):
    p = skia.Path(); p.moveTo(-14, -66); p.lineTo(14, -66); p.lineTo(14, -30); p.cubicTo(34, -20, 34, -6, 34, 10); p.lineTo(34, 60); p.lineTo(-34, 60); p.lineTo(-34, 10); p.cubicTo(-34, -6, -34, -20, -14, -30); p.close()
    c.drawPath(p, paint(hexc('#7A4A1E'))); c.drawPath(p, OL()); c.drawRect(skia.Rect.MakeLTRB(-26, 10, 26, 40), paint(hexc('#F3E2B0')))
def ic_liver(c):
    p = skia.Path(); p.moveTo(-70, -10); p.cubicTo(-60, -50, 20, -56, 66, -36); p.cubicTo(80, -28, 60, -6, 30, 10); p.cubicTo(0, 30, -30, 44, -50, 34); p.cubicTo(-70, 24, -76, 6, -70, -10); p.close()
    c.drawPath(p, paint(hexc('#A8473A'))); c.drawPath(p, OL())
def ic_thyroid(c):
    for sx in (-1, 1):
        c.save(); c.translate(sx * 30, 6); c.rotate(sx * 12); c.drawOval(skia.Rect.MakeLTRB(-24, -46, 24, 46), paint(hexc('#E8828A'))); c.drawOval(skia.Rect.MakeLTRB(-24, -46, 24, 46), OL(4)); c.restore()
    c.drawRoundRect(skia.Rect.MakeLTRB(-16, 4, 16, 24), 8, 8, paint(hexc('#E8828A'))); c.drawRoundRect(skia.Rect.MakeLTRB(-16, 4, 16, 24), 8, 8, OL(3))

# ------------------------------------------------------------------ mini-map header
BR = [('< 80', 'MICRO', MI, 200), ('80-100', 'NORMO', NO, 540), ('> 100', 'MACRO', MA, 880)]
def minimap(c, active, t, t0):
    k = eout(prog(t, t0, t0 + 0.4))
    if k <= 0: return
    c.saveLayerAlpha(None, int(255 * k))
    r = skia.Rect.MakeLTRB(450, 285, 630, 355); c.drawRoundRect(r, 18, 18, paint(hexc(NAVY))); text(c, 'MCV', 540, 336, 46, hexc('#FFFFFF'), 'anton', 'center')
    for i, (rng, nm, col, x) in enumerate(BR):
        on = (i == active)
        a = 1.0 if on else 0.28
        c.drawLine(540, 355, x, 405, paint(hexc(OUT, 0.5 * a + 0.1), 'stroke', 5))
        rr = skia.Rect.MakeLTRB(x - 150, 405, x + 150, 505)
        c.drawRoundRect(rr, 20, 20, paint(hexc(col if on else '#FFFFFF', 1.0 if on else 0.6)))
        c.drawRoundRect(rr, 20, 20, paint(hexc(col, a), 'stroke', 5))
        text(c, nm + 'CYTIC', x, 448, 40, hexc('#FFFFFF' if on else col, 1 if on else 0.5), 'anton', 'center')
        text(c, rng, x, 490, 32, hexc('#FFFFFF' if on else col, 0.9 if on else 0.45), 'nbl', 'center')
    c.restore()

def item(c, fn, x, y, label, t0, t, col, s=0.85, size=40):
    icon(c, fn, x, y, back(prog(t, t0 - 0.05, t0 + 0.35)), s)
    write(c, label, x + 90, y + 14, size, t0, t, 'nbl')

# ------------------------------------------------------------------ pages
def p1(c, t):
    title(c, 'ANEMIA', 450, 210, NAVY, 0.2, t)
    title(c, 'THE ONLY MAP YOU NEED', 560, 70, RED, 0.6, t)
    tm = cue('01', 'the MCV')
    k = back(prog(t, tm, tm + 0.45))
    if k > 0:
        c.save(); c.translate(W / 2, 760); c.scale(k, k)
        c.drawRoundRect(skia.Rect.MakeLTRB(-150, -70, 150, 70), 30, 30, paint(hexc(NAVY)))
        text(c, 'MCV', 0, 34, 100, hexc('#FFFFFF'), 'anton', 'center'); c.restore()
    for i, (r_, rng, col, x) in enumerate(((30, '< 80', MI, 230), (46, '80-100', NO, 540), (64, '> 100', MA, 850))):
        tt = tm + 0.5 + i * 0.3
        kk = back(prog(t, tt, tt + 0.4))
        if kk <= 0: continue
        c.save(); c.translate(x, 960); c.scale(kk, kk); rbc(c, 0, 0, r_, pallor=0.4); c.restore()
        text(c, rng, x, 1080, 44, hexc(col, clamp(kk)), 'anton', 'center')
    N.stamp(c, 300, 1230, back(prog(t, cue('01', '60 seconds'), cue('01', '60 seconds') + 0.45)), 'UNDER', '60 SEC')

def ic_lead(c):
    c.drawRoundRect(skia.Rect.MakeLTRB(-52, -52, 52, 52), 12, 12, paint(hexc('#8C93A1'))); c.drawRoundRect(skia.Rect.MakeLTRB(-52, -52, 52, 52), 12, 12, OL())
    text(c, '82', -36, -22, 22, hexc('#FFFFFF', 0.85), 'nbl')
    text(c, 'Pb', 0, 28, 58, hexc('#FFFFFF'), 'anton', 'center')

def p2(c, t):
    minimap(c, 0, t, S0('02') - 0.2)
    tt0 = cue('02', 'spell TAILS')
    k = eout(prog(t, tt0, tt0 + 0.4))
    if k > 0: text(c, 'mnemonic: TAILS', W / 2, 600, 40, hexc(INK, 0.7 * k), 'nbl', 'center')
    cols = [('T', 'Thalassemia', ic_target, cue('02', 'thalassemia')), ('A', 'Anemia of chronic dz', ic_flame, cue('02', 'anemia of chronic disease')),
            ('I', 'Iron deficiency', ic_iron, cue('02', 'iron deficiency')), ('L', 'Lead poisoning', ic_lead, cue('02', 'lead poisoning')),
            ('S', 'Sideroblastic', ic_sidero, cue('02', 'sideroblastic anemia'))]
    for i, (L, lab, fn, tt) in enumerate(cols):
        x = 130 + i * 205
        lit = ease(prog(t, tt, tt + 0.3))
        if k > 0: text(c, L, x, 750, 140, hexc(MI if lit > 0.5 else '#B9B0A0', k), 'anton', 'center')
        icon(c, fn, x, 890, back(prog(t, tt, tt + 0.4)), 0.72)
        kk = eout(prog(t, tt + 0.1, tt + 0.4))
        if kk > 0:
            words = lab.split(' '); lines = [' '.join(words[:2]), ' '.join(words[2:])] if len(words) > 2 else words
            for j, ln in enumerate(l for l in lines if l): text(c, ln, x, 1000 + j * 40, 33, hexc(INK, kk), 'nbl', 'center')

def p3(c, t):
    minimap(c, 1, t, S0('03') - 0.2)
    tr_ = cue('03', 'reticulocyte count')
    kr = back(prog(t, tr_, tr_ + 0.4))
    if kr > 0:
        c.save(); c.translate(W / 2, 620); c.scale(kr, kr)
        c.drawRoundRect(skia.Rect.MakeLTRB(-220, -48, 220, 48), 24, 24, paint(hexc('#FFFFFF'))); c.drawRoundRect(skia.Rect.MakeLTRB(-220, -48, 220, 48), 24, 24, paint(hexc(NO), 'stroke', 6))
        text(c, 'RETIC COUNT', 0, 18, 50, hexc(NO), 'anton', 'center'); c.restore()
    tl, th = cue('03', 'If its low'), cue('03', 'If its high')
    for x, lab, sub, col, tt, up in ((280, 'LOW', 'marrow not keeping up', NO, tl, False), (800, 'HIGH', 'lost or destroyed', RED, th, True)):
        k = back(prog(t, tt, tt + 0.4))
        if k <= 0: continue
        E2.N.hand_arrow(c, (W / 2 + (-120 if x < 540 else 120), 670, W / 2 + (-200 if x < 540 else 200), 700, x, 690, x, 730), tt - 0.1, t, OUT, 5)
        c.save(); c.translate(x, 780); c.scale(k, k); R.pill(c, 0, 0, lab, 50, col, '#FFFFFF', 'anton', h=84); c.restore()
        R.arrow_up(c, x + 110, 778, 40, hexc(col, clamp(k)), not up)
        text(c, sub, x, 860, 32, hexc(INK, clamp(k)), 'nb', 'center')
    item(c, ic_flame, 90, 960, [('early chronic dz', INK)], cue('03', 'early chronic disease'), t, NO, 0.6, 36)
    item(c, ic_kidney, 90, 1090, [('kidney disease', INK)], cue('03', 'kidney disease'), t, NO, 0.55, 36)
    item(c, ic_marrow, 90, 1220, [('aplastic anemia', INK)], cue('03', 'aplastic anemia'), t, NO, 0.7, 36)
    item(c, ic_drop, 620, 960, [('bleeding', INK)], cue('03', 'bleeding'), t, RED, 0.7, 36)
    item(c, ic_broken, 620, 1090, [('hemolysis', INK)], cue('03', 'hemolysis'), t, RED, 0.75, 36)

def p4(c, t):
    minimap(c, 2, t, S0('04') - 0.2)
    tm, tn = cue('04', 'If the cells are megaloblastic'), cue('04', 'If not')
    for x, lab, col, tt in ((280, 'MEGALOBLASTIC', MA, tm), (800, 'NON-MEGALOBLASTIC', '#5A6170', tn)):
        k = back(prog(t, tt, tt + 0.4))
        if k > 0: c.save(); c.translate(x, 620); c.scale(k, k); R.pill(c, 0, 0, lab, 40 if len(lab) < 14 else 34, col, '#FFFFFF', 'anton', h=76); c.restore()
    c.drawLine(W / 2, 580, W / 2, 1280, paint(hexc(OUT, 0.18 * eout(prog(t, tm, tm + 0.4))), 'stroke', 4))
    icon(c, ic_neutro, 280, 790, back(prog(t, tm + 0.2, tm + 0.6)), 1.1)
    k = eout(prog(t, tm + 0.5, tm + 0.9))
    if k > 0: text(c, 'hypersegmented', 280, 900, 32, hexc(INK, 0.75 * k), 'nb', 'center'); text(c, 'neutrophils', 280, 938, 32, hexc(INK, 0.75 * k), 'nb', 'center')
    for i, (lab, tt) in enumerate((('B12', cue('04', 'B12')), ('FOLATE', cue('04', 'folate deficiency')))):
        kk = back(prog(t, tt, tt + 0.4))
        if kk > 0: c.save(); c.translate(280, 1040 + i * 110); c.scale(kk, kk); R.pill(c, 0, 0, lab + ' deficiency', 38, MA, '#FFFFFF', 'anton', h=74); c.restore()
    item(c, ic_bottle, 650, 780, [('alcohol', INK)], cue('04', 'alcohol'), t, MA, 0.75, 40)
    item(c, ic_liver, 650, 930, [('liver disease', INK)], cue('04', 'liver disease'), t, MA, 0.75, 40)
    item(c, ic_thyroid, 650, 1080, [('hypothyroid', INK)], cue('04', 'hypothyroidism'), t, MA, 0.8, 40)

def p5(c, t):
    k0 = eout(prog(t, S0('05') - 0.2, S0('05') + 0.3))
    if k0 <= 0: return
    c.saveLayerAlpha(None, int(255 * k0))
    r = skia.Rect.MakeLTRB(450, 285, 630, 355); c.drawRoundRect(r, 18, 18, paint(hexc(NAVY))); text(c, 'MCV', 540, 336, 46, hexc('#FFFFFF'), 'anton', 'center')
    lists = [['TAILS:', 'Thalassemia', 'Anemia chronic dz', 'Iron deficiency', 'Lead', 'Sideroblastic'], None, ['B12 / folate', '(megaloblastic)', 'Alcohol, liver,', 'hypothyroid']]
    for i, (rng, nm, col, x) in enumerate(BR):
        c.drawLine(540, 355, x, 405, paint(hexc(OUT, 0.6), 'stroke', 5))
        rr = skia.Rect.MakeLTRB(x - 150, 405, x + 150, 505); c.drawRoundRect(rr, 20, 20, paint(hexc(col)))
        text(c, nm + 'CYTIC', x, 448, 40, hexc('#FFFFFF'), 'anton', 'center'); text(c, rng, x, 490, 32, hexc('#FFFFFF', 0.9), 'nbl', 'center')
        if lists[i]:
            for j, s_ in enumerate(lists[i]): text(c, s_, x, 570 + j * 46, 32, hexc(INK), 'nbl', 'center')
    c.drawLine(540, 505, 540, 560, paint(hexc(NO), 'stroke', 5))
    c.drawRoundRect(skia.Rect.MakeLTRB(430, 560, 650, 620), 16, 16, paint(hexc('#FFFFFF'))); c.drawRoundRect(skia.Rect.MakeLTRB(430, 560, 650, 620), 16, 16, paint(hexc(NO), 'stroke', 4))
    text(c, 'RETIC?', 540, 603, 36, hexc(NO), 'anton', 'center')
    text(c, 'low: ACD, CKD,', 540, 670, 30, hexc(INK), 'nbl', 'center'); text(c, 'aplastic', 540, 708, 30, hexc(INK), 'nbl', 'center')
    text(c, 'high: bleed,', 540, 760, 30, hexc(RED), 'nbl', 'center'); text(c, 'hemolysis', 540, 798, 30, hexc(RED), 'nbl', 'center')
    c.restore()
    tm = cue('05', 'Thats the map')
    if t >= tm:
        kk = back(prog(t, tm, tm + 0.35))
        c.save(); c.translate(W / 2, 1000); c.scale(kk, kk); c.rotate(-4)
        c.drawRoundRect(skia.Rect.MakeLTRB(-320, -70, 320, 70), 20, 20, paint(hexc(YEL)))
        text(c, "THAT'S THE MAP", 0, 30, 84, hexc(NAVY), 'anton', 'center', spacing=2); c.restore()
    tf = cue('05', 'Follow')
    write(c, [('Deep dive on each branch ', INK), ('next', RED)], 170, 1200, 46, tf, t, 'nbl')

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
        text(c, 'The microcytic split', 0, 365, 56, hexc(INK), 'nbl', 'center')
        text(c, 'iron def. vs chronic disease vs thal vs sideroblastic', 0, 440, 28, hexc(INK, 0.7), 'nb', 'center')
        c.restore()
    R.pop(c, W / 2, 800, k, card)

FN = {'p1': p1, 'p2': p2, 'p3': p3, 'p4': p4, 'p5': p5, 'end': end}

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
        for ts in sys.argv[2:]: skia.Image.fromarray(frame(float(ts)), colorType=skia.kRGBA_8888_ColorType).save(f'e6_{ts}.png')
    elif sys.argv[1] == 'part':
        k, n = int(sys.argv[2]), int(sys.argv[3]); NF = int(DUR * FPS)
        render_range(NF * k // n, NF * (k + 1) // n, f'e6_part{k}.mp4')
    else: print('DUR', DUR)
