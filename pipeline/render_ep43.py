"""DDx Split ep43 - the jaundice map (anemia-map format): which bilirubin -> indirect / mixed / direct, notebook layout."""
import os, sys, json, math, subprocess, skia
import render_ep6 as E6x
E5, E3, E2, N, M, R = E6x.E5, E6x.E3, E6x.E2, E6x.N, E6x.M, E6x.R
from render_light import hexc, clamp, prog, ease, eout, back, lerp, paint, text

W, H, FPS = 1080, 1920, 30
D = json.load(open(os.environ.get('EP43_TIMING', 'timing_ep43_voice.json')))
M.WORDS = D['words']; M.SECS = {s['sec']: s for s in D['secs']}; M.CHUNKS = M.make_chunks()
M.KEY.update({'indirect': '#FFC46B', 'direct': '#9CC3FF', 'mixed': '#8FE3A8', 'jaundice': R.CAP_YEL, 'bilirubin': R.CAP_YEL, 'map.': R.CAP_YEL,
              'hemolysis,': '#FFC46B', 'gilbert': '#FFC46B', 'crigler-najjar.': '#FF8A7A', 'blocked.': '#9CC3FF'})
cue, S0, S1 = M.cue, M.S0, M.S1
T_END = S1('05') + 0.3; DUR = round(T_END + 0.8, 2)
M.T_END = N.T_END = T_END; M.DUR = N.DUR = DUR
NAVY, RED, INK, YEL = N.NAVY, N.RED, N.INK, N.YEL
IN_, MX, DI = '#D98A1F', '#3E9B5C', '#2E6FB7'
OUT = '#2B2B33'; OL = E2.OL; WHITE = '#FFFFFF'
write, title, icon = N.write, N.title, E2.icon
PAGES = [('p1', 0.0, S0('02') - 0.3), ('p2', S0('02') - 0.3, S0('03') - 0.3), ('p3', S0('03') - 0.3, S0('04') - 0.3),
         ('p4', S0('04') - 0.3, S0('05') - 0.3), ('p5', S0('05') - 0.3, DUR + 1)]
XF = 0.4

# ------------------------------------------------------------------ icons (drawn, centred on 0,0, ~100 px)
ic_broken, ic_bottle, ic_liver = E6x.ic_broken, E6x.ic_bottle, E6x.ic_liver
def ic_virus(c):
    for i in range(10):
        a = i * math.pi / 5; c.drawLine(38 * math.cos(a), 38 * math.sin(a), 56 * math.cos(a), 56 * math.sin(a), paint(hexc('#2B2B33'), 'stroke', 5))
        c.drawCircle(58 * math.cos(a), 58 * math.sin(a), 8, paint(hexc('#E4572E'))); c.drawCircle(58 * math.cos(a), 58 * math.sin(a), 8, OL(3))
    c.drawCircle(0, 0, 40, paint(hexc('#F2A65A'))); c.drawCircle(0, 0, 40, OL(4))
    for x, y in ((-12, -8), (10, 6), (-4, 16)): c.drawCircle(x, y, 6, paint(hexc('#E4572E')))
def ic_stones(c):
    c.drawOval(skia.Rect.MakeLTRB(-58, -40, 58, 52), paint(hexc('#7DB36B'))); c.drawOval(skia.Rect.MakeLTRB(-58, -40, 58, 52), OL(4))
    for x, y, r in ((-20, 10, 16), (12, 18, 13), (6, -8, 12), (-4, 30, 9)):
        c.drawCircle(x, y, r, paint(hexc('#F1D27A'))); c.drawCircle(x, y, r, OL(3))
def ic_pancreas(c):
    p = skia.Path(); p.moveTo(-62, 10); p.cubicTo(-60, -30, -20, -26, 0, -16); p.cubicTo(30, -4, 60, -20, 66, -6)
    p.cubicTo(70, 8, 40, 14, 10, 18); p.cubicTo(-10, 22, -30, 40, -50, 38); p.close()
    c.drawPath(p, paint(hexc('#F3B38A'))); c.drawPath(p, OL(4))
    c.drawCircle(-42, 14, 20, paint(hexc('#C8322B'))); c.drawCircle(-42, 14, 20, OL(3))
def ic_baby(c):
    c.drawCircle(0, -10, 44, paint(hexc('#F4C27A'))); c.drawCircle(0, -10, 44, OL(4))
    c.drawCircle(-15, -14, 5, paint(hexc('#2B2B33'))); c.drawCircle(15, -14, 5, paint(hexc('#2B2B33')))
    a = skia.Path(); a.addArc(skia.Rect.MakeLTRB(-14, -6, 14, 14), 20, 140); c.drawPath(a, paint(hexc('#2B2B33'), 'stroke', 4))
    c.drawRoundRect(skia.Rect.MakeLTRB(-40, 30, 40, 62), 14, 14, paint(hexc('#9CC3FF'))); c.drawRoundRect(skia.Rect.MakeLTRB(-40, 30, 40, 62), 14, 14, OL(3))
def ic_enzyme(c):
    c.drawRoundRect(skia.Rect.MakeLTRB(-54, -40, 54, 40), 18, 18, paint(hexc('#FFE08A'))); c.drawRoundRect(skia.Rect.MakeLTRB(-54, -40, 54, 40), 18, 18, OL(4))
    text(c, 'UGT', 0, 16, 44, hexc('#2B2B33'), 'anton', 'center')
    c.drawLine(-48, 34, 48, -34, paint(hexc('#C8322B'), 'stroke', 7))
def ic_cup(c, col):
    p = skia.Path(); p.moveTo(-40, -44); p.lineTo(40, -44); p.lineTo(30, 50); p.lineTo(-30, 50); p.close()
    c.drawPath(p, paint(hexc('#FFFFFF'))); c.drawPath(p, OL(4))
    q = skia.Path(); q.moveTo(-36, -10); q.lineTo(36, -10); q.lineTo(30, 46); q.lineTo(-30, 46); q.close(); c.drawPath(q, paint(hexc(col)))
def ic_dark_urine(c): ic_cup(c, '#7A3E12')
def ic_black_liver(c):
    ic_liver(c); c.drawCircle(0, 0, 70, paint(hexc('#1A1A1A', 0.0)))

# ------------------------------------------------------------------ the tree header
BR = [('INDIRECT', 'before the liver', IN_, 200), ('MIXED', 'the liver', MX, 540), ('DIRECT', 'bile blocked', DI, 880)]
def root(c, a=1.0):
    r = skia.Rect.MakeLTRB(400, 285, 680, 355); c.drawRoundRect(r, 18, 18, paint(hexc(NAVY, a))); text(c, 'BILIRUBIN', 540, 336, 46, hexc(WHITE, a), 'anton', 'center')
def minimap(c, active, t, t0):
    k = eout(prog(t, t0, t0 + 0.4))
    if k <= 0: return
    c.saveLayerAlpha(None, int(255 * k)); root(c)
    for i, (nm, sub, col, x) in enumerate(BR):
        on = (i == active); a = 1.0 if on else 0.28
        c.drawLine(540, 355, x, 405, paint(hexc(OUT, 0.5 * a + 0.1), 'stroke', 5))
        rr = skia.Rect.MakeLTRB(x - 150, 405, x + 150, 505)
        c.drawRoundRect(rr, 20, 20, paint(hexc(col if on else WHITE, 1.0 if on else 0.6))); c.drawRoundRect(rr, 20, 20, paint(hexc(col, a), 'stroke', 5))
        text(c, nm, x, 450, 44, hexc(WHITE if on else col, 1 if on else 0.5), 'anton', 'center')
        text(c, sub, x, 490, 28, hexc(WHITE if on else col, 0.9 if on else 0.45), 'nbl', 'center')
    c.restore()

def item(c, fn, x, y, label, t0, t, s=0.8, size=40):
    icon(c, fn, x, y, back(prog(t, t0 - 0.05, t0 + 0.35)), s)
    write(c, label, x + 90, y + 14, size, t0, t, 'nbl')

def pillat(c, x, y, lab, size, col, t0, t, h=78, rot=0):
    k = back(prog(t, t0, t0 + 0.4))
    if k <= 0: return
    c.save(); c.translate(x, y); c.scale(k, k)
    if rot: c.rotate(rot)
    R.pill(c, 0, 0, lab, size, col, WHITE, 'anton', h=h); c.restore()

def sub_head(c, txt, col, t0, t, y=600):
    k = eout(prog(t, t0, t0 + 0.4))
    if k > 0: text(c, txt, W / 2, y, 44, hexc(col, k), 'nbl', 'center')

# ------------------------------------------------------------------ pages
def p1(c, t):
    title(c, 'JAUNDICE', 450, 200, NAVY, 0.2, t)
    title(c, 'THE ONLY MAP YOU NEED', 560, 70, RED, 0.6, t)
    tb = cue('01', 'which bilirubin')
    k = back(prog(t, tb, tb + 0.45))
    if k > 0:
        c.save(); c.translate(W / 2, 760); c.scale(k, k)
        c.drawRoundRect(skia.Rect.MakeLTRB(-260, -70, 260, 70), 30, 30, paint(hexc(NAVY)))
        text(c, 'BILIRUBIN?', 0, 34, 96, hexc(WHITE), 'anton', 'center'); c.restore()
    for i, (nm, sub, col, x) in enumerate(BR):
        tt = tb + 0.6 + i * 0.3; kk = back(prog(t, tt, tt + 0.4))
        if kk <= 0: continue
        c.drawLine(W / 2, 830, x, 900, paint(hexc(OUT, 0.45 * clamp(kk)), 'stroke', 5))
        c.save(); c.translate(x, 960); c.scale(kk, kk)
        c.drawRoundRect(skia.Rect.MakeLTRB(-140, -56, 140, 56), 22, 22, paint(hexc(col)))
        text(c, nm, 0, 20, 56, hexc(WHITE), 'anton', 'center'); c.restore()
        text(c, sub, x, 1060, 32, hexc(col, clamp(kk)), 'nbl', 'center')
    N.stamp(c, 300, 1230, back(prog(t, cue('01', '60 seconds'), cue('01', '60 seconds') + 0.45)), 'UNDER', '60 SEC')

def p2(c, t):
    minimap(c, 0, t, S0('02') - 0.2)
    sub_head(c, 'not processed by the liver yet', IN_, cue('02', 'the liver'), t)
    t1, t2 = cue('02', 'too much'), cue('02', 'too little')
    pillat(c, 290, 700, 'TOO MUCH MADE', 40, IN_, t1, t)
    pillat(c, 790, 700, 'TOO LITTLE CONJUGATED', 34, IN_, t2, t)
    c.drawLine(W / 2, 660, W / 2, 1300, paint(hexc(OUT, 0.18 * eout(prog(t, t2, t2 + 0.4))), 'stroke', 4))
    icon(c, ic_broken, 290, 880, back(prog(t, cue('02', 'hemolysis'), cue('02', 'hemolysis') + 0.4)), 1.1)
    k = eout(prog(t, cue('02', 'hemolysis') + 0.1, cue('02', 'hemolysis') + 0.4))
    if k > 0: text(c, 'hemolysis', 290, 1010, 44, hexc(INK, k), 'nbl', 'center'); text(c, 'cells burst', 290, 1055, 30, hexc(INK, 0.6 * k), 'nb', 'center')
    item(c, ic_enzyme, 620, 860, [('Gilbert', INK)], cue('02', 'Gilbert'), t, 0.7, 42)
    k = eout(prog(t, cue('02', 'Gilbert') + 0.3, cue('02', 'Gilbert') + 0.6))
    if k > 0: text(c, 'mild, with stress or fasting', 710, 915, 26, hexc(INK, 0.65 * k), 'nb')
    item(c, ic_baby, 620, 1060, [('Crigler-Najjar', RED)], cue('02', 'Crigler-Najjar'), t, 0.75, 40)
    k = eout(prog(t, cue('02', 'Crigler-Najjar') + 0.3, cue('02', 'Crigler-Najjar') + 0.6))
    if k > 0: text(c, 'newborn, kernicterus risk', 710, 1115, 26, hexc(INK, 0.65 * k), 'nb')

def p3(c, t):
    minimap(c, 1, t, S0('03') - 0.2)
    sub_head(c, 'the liver itself is sick', MX, cue('03', 'the liver itself'), t)
    item(c, ic_virus, 200, 760, [('hepatitis', INK)], cue('03', 'hepatitis'), t, 0.8, 46)
    item(c, ic_bottle, 200, 920, [('alcohol', INK)], cue('03', 'alcohol'), t, 0.8, 46)
    item(c, ic_liver, 200, 1080, [('cirrhosis', INK)], cue('03', 'cirrhosis'), t, 0.8, 46)
    pillat(c, 790, 920, 'AST + ALT HIGH', 46, MX, cue('03', 'AST'), t, h=86, rot=-3)

def p4(c, t):
    minimap(c, 2, t, S0('04') - 0.2)
    sub_head(c, "bile can't get out", DI, cue('04', 'the bile'), t)
    icon(c, ic_dark_urine, 280, 720, back(prog(t, cue('04', 'dark'), cue('04', 'dark') + 0.4)), 0.8)
    k = eout(prog(t, cue('04', 'dark'), cue('04', 'dark') + 0.4))
    if k > 0: text(c, 'dark urine', 280, 820, 36, hexc(INK, k), 'nbl', 'center')
    k = back(prog(t, cue('04', 'pale'), cue('04', 'pale') + 0.4))
    if k > 0:
        c.save(); c.translate(800, 720); c.scale(k, k)
        c.drawOval(skia.Rect.MakeLTRB(-70, -36, 70, 40), paint(hexc('#E9E2CF'))); c.drawOval(skia.Rect.MakeLTRB(-70, -36, 70, 40), OL(4)); c.restore()
        text(c, 'pale stools', 800, 820, 36, hexc(INK, clamp(k)), 'nbl', 'center')
    item(c, ic_stones, 130, 940, [('gallstones', INK)], cue('04', 'gallstones'), t, 0.8, 42)
    item(c, ic_pancreas, 130, 1090, [('pancreatic head tumor', INK)], cue('04', 'tumor'), t, 0.8, 42)
    pillat(c, W / 2, 1240, 'HARMLESS: DUBIN-JOHNSON · ROTOR', 38, '#5A6170', cue('04', 'Dubin-Johnson'), t, h=76, rot=-1.5)

def p5(c, t):
    k0 = eout(prog(t, S0('05') - 0.2, S0('05') + 0.3))
    if k0 <= 0: return
    c.saveLayerAlpha(None, int(255 * k0)); root(c)
    lists = [['hemolysis', 'Gilbert', 'Crigler-Najjar'], ['hepatitis', 'alcohol', 'cirrhosis', 'AST/ALT high'], ['gallstones', 'pancreas tumor', 'Dubin-Johnson', 'Rotor']]
    for i, (nm, sub, col, x) in enumerate(BR):
        c.drawLine(540, 355, x, 405, paint(hexc(OUT, 0.6), 'stroke', 5))
        rr = skia.Rect.MakeLTRB(x - 150, 405, x + 150, 505); c.drawRoundRect(rr, 20, 20, paint(hexc(col)))
        text(c, nm, x, 450, 44, hexc(WHITE), 'anton', 'center'); text(c, sub, x, 490, 28, hexc(WHITE, 0.9), 'nbl', 'center')
        for j, s_ in enumerate(lists[i]): text(c, s_, x, 570 + j * 46, 32, hexc(INK), 'nbl', 'center')
    c.restore()
    tm = cue('05', 'Thats the map')
    if t >= tm:
        kk = back(prog(t, tm, tm + 0.35))
        c.save(); c.translate(W / 2, 1000); c.scale(kk, kk); c.rotate(-4)
        c.drawRoundRect(skia.Rect.MakeLTRB(-320, -70, 320, 70), 20, 20, paint(hexc(YEL)))
        text(c, "THAT'S THE MAP", 0, 30, 84, hexc(NAVY), 'anton', 'center', spacing=2); c.restore()
    write(c, [('Deep dive on each branch ', INK), ('next', RED)], 170, 1200, 46, cue('05', 'Follow'), t, 'nbl')

FN = {'p1': p1, 'p2': p2, 'p3': p3, 'p4': p4, 'p5': p5}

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
        for ts in sys.argv[2:]: skia.Image.fromarray(frame(float(ts)), colorType=skia.kRGBA_8888_ColorType).save(f'e43_{ts}.png')
    elif sys.argv[1] == 'part':
        k, n = int(sys.argv[2]), int(sys.argv[3]); NF = int(DUR * FPS)
        render_range(NF * k // n, NF * (k + 1) // n, f'e43_part{k}.mp4')
    else: print('DUR', DUR)
