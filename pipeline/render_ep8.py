"""DDx Split ep8 - normocytic anemia split by the reticulocyte count, notebook layout."""
import os, sys, json, math, random, subprocess, skia
import render_ep7 as E7
E6, E5, E3, E2, N, M, R = E7.E6, E7.E5, E7.E3, E7.E2, E7.N, E7.M, E7.R
from render_light import hexc, clamp, prog, ease, eout, back, lerp, paint, text

W, H, FPS = 1080, 1920, 30
D = json.load(open(os.environ.get('EP8_TIMING', 'timing_ep8.json')))
M.WORDS = D['words']; M.SECS = {s['sec']: s for s in D['secs']}; M.CHUNKS = M.make_chunks()
M.KEY.update({'reticulocyte': '#9CC3FF', 'retic': '#9CC3FF', 'hemolysis': '#FF8A7A'})
cue, S0, S1 = M.cue, M.S0, M.S1
T_END = S1('05') + float(os.environ.get('END_GAP', '0.3')); DUR = round(T_END + float(os.environ.get('END_HOLD', '0.8')), 2)
M.T_END = N.T_END = T_END; M.DUR = N.DUR = DUR
NAVY, RED, INK, YEL = N.NAVY, N.RED, N.INK, N.YEL
NO = E6.NO; LO, HI = '#2E6FB7', '#C8322B'
OUT = '#2B2B33'; OL = E2.OL
write, title, icon, chip, rbc, note = N.write, N.title, E2.icon, E3.chip, E5.rbc, E7.note
PAGES = [('p1', 0.0, S0('02') - 0.3), ('p2', S0('02') - 0.3, S0('03') - 0.3), ('p3', S0('03') - 0.3, S0('04') - 0.3),
         ('p4', S0('04') - 0.3, S0('05') - 0.3), ('p5', S0('05') - 0.3, DUR + 1)]
XF = 0.4

def factory(c, t, busy=True):
    c.drawRect(skia.Rect.MakeLTRB(-110, -40, 60, 70), paint(hexc('#D9C9B0'))); c.drawRect(skia.Rect.MakeLTRB(-110, -40, 60, 70), OL())
    roof = skia.Path(); roof.moveTo(-110, -40)
    for i in range(3): roof.lineTo(-110 + i * 57 + 28, -80); roof.lineTo(-110 + (i + 1) * 57, -40)
    c.drawPath(roof, paint(hexc('#C2AE8C'))); c.drawPath(roof, OL())
    c.drawRect(skia.Rect.MakeLTRB(20, -120, 46, -60), paint(hexc('#A9927A'))); c.drawRect(skia.Rect.MakeLTRB(20, -120, 46, -60), OL(4))
    text(c, 'MARROW', -26, 10, 22, hexc(OUT), 'nbl', 'center')
    c.drawRect(skia.Rect.MakeLTRB(60, 50, 330, 64), paint(hexc('#8A96A8')))
    if busy:
        for i in range(3):
            ph = (t * 0.9 + i / 3) % 1; c.drawCircle(33 + 10 * math.sin(ph * 6), -130 - ph * 70, 10 + ph * 14, paint(hexc('#9AA5B8', 0.6 * (1 - ph))))
        for i in range(8):
            x = 70 + ((t * 120 + i * 34) % 260); rbc(c, x, 38, 12, pallor=0.35)
    else:
        for i, (dx, dy, s) in enumerate(((70, -70, 26), (98, -96, 32), (128, -124, 38))):
            text(c, 'z', dx, dy, s, hexc(LO, 0.4 + 0.2 * i), 'anton')
        rbc(c, 150, 38, 12, pallor=0.35)

def lab_row(c, x, y, label, up, col, t0, t):
    k = back(prog(t, t0, t0 + 0.35))
    if k <= 0: return
    c.save(); c.translate(x, y); c.scale(k, k)
    f = N.font('anton', 44); w = f.measureText(label) + 110
    c.drawRoundRect(skia.Rect.MakeLTRB(-w / 2, -40, w / 2, 40), 40, 40, paint(hexc('#FFFFFF'))); c.drawRoundRect(skia.Rect.MakeLTRB(-w / 2, -40, w / 2, 40), 40, 40, paint(hexc(col), 'stroke', 5))
    text(c, label, -w / 2 + 28, 16, 44, hexc(OUT), 'anton'); R.arrow_up(c, w / 2 - 40, -2, 42, hexc(col), not up)
    c.restore()

# ------------------------------------------------------------------ pages
def p1(c, t):
    # frame one is already full: no build-up before the hook
    text(c, 'NORMOCYTIC', W / 2 + 4, 425, 170, hexc('#000000', 0.10), 'anton', 'center'); text(c, 'NORMOCYTIC', W / 2, 420, 170, hexc(NO), 'anton', 'center')
    R.pill(c, W / 2, 540, 'MCV 80 - 100', 48, NO, '#FFFFFF', 'anton', h=86)
    text(c, 'ONE NUMBER', W / 2, 720, 120, hexc(RED), 'anton', 'center')
    text(c, 'splits them all', W / 2, 800, 56, hexc(INK), 'nbl', 'center')
    c.save(); c.translate(440, 1010); c.scale(1.05, 1.05); factory(c, t, True); c.restore()
    text(c, '?', 870, 990, 150, hexc(RED, 0.85), 'anton', 'center')
    tt = cue('01', 'trick at the end')
    kk = back(prog(t, tt, tt + 0.4))
    if kk > 0:
        c.save(); c.translate(W / 2, 1230); c.scale(kk, kk); c.rotate(-3)
        c.drawRoundRect(skia.Rect.MakeLTRB(-340, -58, 340, 58), 20, 20, paint(hexc(YEL)))
        text(c, 'TRICK AT THE END', 0, 22, 62, hexc(NAVY), 'anton', 'center'); c.restore()

def p2(c, t):
    title(c, 'THE RETIC', 340, 140, NAVY, S0('02') - 0.1, t)
    c.drawLine(W / 2, 460, W / 2, 1220, paint(hexc(OUT, 0.18 * eout(prog(t, S0('02'), S0('02') + 0.4))), 'stroke', 4))
    th, tl = cue('02', 'If its high'), cue('02', 'If its low')
    for x, lab, col, tt, busy, sub in ((280, 'HIGH RETIC', HI, th, True, 'working overtime'), (800, 'LOW RETIC', LO, tl, False, "not keeping up")):
        kk = back(prog(t, tt, tt + 0.4))
        if kk <= 0: continue
        c.save(); c.translate(x, 560); c.scale(kk, kk); R.pill(c, 0, 0, lab, 50, col, '#FFFFFF', 'anton', h=92); c.restore()
        icon(c, lambda c, busy=busy: factory(c, t, busy), x - 60, 840, kk, 1.0)
        text(c, sub, x, 1040, 40, hexc(col, clamp(kk)), 'nbl', 'center')

def p3(c, t):
    title(c, 'LOW RETIC', 330, 130, LO, S0('03') - 0.1, t)
    k = eout(prog(t, S0('03'), S0('03') + 0.4))
    if k > 0: text(c, 'production problem: ask WHY', W / 2, 420, 40, hexc(INK, k), 'nbl', 'center')
    rows = [(E6.ic_kidney, 'Kidney disease', [('EPO ', INK), ('LOW', LO), (' + creatinine HIGH', INK)], cue('03', 'kidney disease'), 1.0),
            (E6.ic_flame, 'Early chronic disease', [('ferritin ', INK), ('HIGH', LO), (', TIBC low', INK)], cue('03', 'early anemia of chronic disease'), 0.8)]
    y = 600
    for fn, nm, segs, tt, s in rows:
        icon(c, fn, 170, y + 20, back(prog(t, tt, tt + 0.4)), s * (0.6 if fn is E6.ic_kidney else 1.0))
        write(c, [(nm, INK)], 290, y + 10, 50, tt, t, 'nbl')
        write(c, segs, 290, y + 70, 38, tt + 0.5, t, 'nb')
        y += 300

def p4(c, t):
    title(c, 'HIGH RETIC', 330, 130, HI, S0('04') - 0.1, t)
    k = eout(prog(t, S0('04'), S0('04') + 0.4))
    if k > 0: text(c, 'cells lost or destroyed', W / 2, 420, 40, hexc(INK, k), 'nbl', 'center')
    tb = cue('04', 'no bleeding')
    icon(c, E6.ic_drop, 270, 580, back(prog(t, S0('04') + 0.6, S0('04') + 1.0)), 1.0)
    write(c, [('bleeding?', HI)], 180, 700, 44, S0('04') + 0.8, t, 'nbl'); write(c, [('find the source', INK)], 150, 750, 34, S0('04') + 1.1, t, 'nb')
    icon(c, E6.ic_broken, 790, 580, back(prog(t, cue('04', 'check for hemolysis'), cue('04', 'check for hemolysis') + 0.4)), 1.0)
    write(c, [('hemolysis', HI)], 700, 700, 44, cue('04', 'check for hemolysis'), t, 'nbl')
    lab_row(c, W / 2, 880, 'LDH', True, HI, cue('04', 'LDH goes up'), t)
    lab_row(c, W / 2, 1000, 'HAPTOGLOBIN', False, HI, cue('04', 'haptoglobin drops'), t)
    lab_row(c, W / 2, 1120, 'INDIRECT BILIRUBIN', True, HI, cue('04', 'indirect bilirubin rises'), t)
    note(c, [('next: the ', INK), ('hemolytic', HI), (' split', INK)], 1260, cue('04', 'indirect bilirubin rises') + 0.6, t, 32)

def p5(c, t):
    title(c, 'THE TRICK', 340, 150, RED, S0('05') - 0.1, t)
    tl = cue('05', 'if the retic is low')
    k = back(prog(t, tl, tl + 0.4))
    if k > 0: c.save(); c.translate(W / 2, 480); c.scale(k, k); R.pill(c, 0, 0, 'LOW RETIC?', 50, LO, '#FFFFFF', 'anton', h=90); c.restore()
    tc = cue('05', 'check the white cells and platelets')
    write(c, [('check the ', INK), ('other cell lines', RED)], 230, 610, 48, tc, t, 'nbl')
    tа = cue('05', 'If all three are down')
    for i, (lab, col, tt) in enumerate((('RBC', '#C8322B', tc + 0.2), ('WBC', '#7B4BC4', tc + 0.5), ('PLT', '#D9A21A', tc + 0.8))):
        x = 260 + i * 280
        kk = back(prog(t, tt, tt + 0.35))
        if kk <= 0: continue
        c.save(); c.translate(x, 780); c.scale(kk, kk)
        c.drawRoundRect(skia.Rect.MakeLTRB(-110, -70, 110, 70), 24, 24, paint(hexc('#FFFFFF'))); c.drawRoundRect(skia.Rect.MakeLTRB(-110, -70, 110, 70), 24, 24, paint(hexc(col), 'stroke', 6))
        text(c, lab, -24, 20, 56, hexc(col), 'anton', 'center')
        d = ease(prog(t, tа, tа + 0.4))
        if d > 0: R.arrow_up(c, 60, 0, 54, hexc(col, d), True)
        c.restore()
    tf = cue('05', 'the marrow itself is failing')
    kf = back(prog(t, tf, tf + 0.4))
    if kf > 0:
        c.save(); c.translate(W / 2, 960); c.scale(kf, kf)
        c.drawRoundRect(skia.Rect.MakeLTRB(-380, -56, 380, 56), 56, 56, paint(hexc(RED))); text(c, 'MARROW ITSELF IS FAILING', 0, 20, 54, hexc('#FFFFFF'), 'anton', 'center'); c.restore()
    ta = cue('05', 'aplastic anemia')
    icon(c, E6.ic_marrow, 240, 1110, back(prog(t, ta, ta + 0.4)), 0.9)
    write(c, [('aplastic anemia', INK)], 340, 1100, 44, ta, t, 'nbl')
    write(c, [('or infiltration', INK)], 340, 1150, 38, cue('05', 'infiltration'), t, 'nb')
    tc2 = cue('05', 'split')
    if t >= tc2:
        kk = back(prog(t, tc2, tc2 + 0.35))
        c.save(); c.translate(W / 2, 1290); c.scale(kk * 0.85, kk * 0.85); c.rotate(-4)
        c.drawRoundRect(skia.Rect.MakeLTRB(-330, -70, 330, 70), 20, 20, paint(hexc(YEL)))
        text(c, "THAT'S THE SPLIT", 0, 30, 84, hexc(NAVY), 'anton', 'center', spacing=2); c.restore()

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
        for ts in sys.argv[2:]: skia.Image.fromarray(frame(float(ts)), colorType=skia.kRGBA_8888_ColorType).save(f'e8_{ts}.png')
    elif sys.argv[1] == 'part':
        k, n = int(sys.argv[2]), int(sys.argv[3]); NF = int(DUR * FPS)
        render_range(NF * k // n, NF * (k + 1) // n, f'e8_part{k}.mp4')
    else: print('DUR', DUR)
