"""DDx Split ep11 - hemolytic anemia basics: hook on frame one, the labs, where it happens (side by side), haptoglobin rule payoff."""
import os, sys, json, math, random, subprocess, skia
import render_ep7 as E7
E6, E5, E3, E2, N, M, R = E7.E6, E7.E5, E7.E3, E7.E2, E7.N, E7.M, E7.R
from render_light import hexc, clamp, prog, ease, eout, back, lerp, paint, text
import outro as O

W, H, FPS = 1080, 1920, 30
D = json.load(open(os.environ.get('EP11_TIMING', 'timing_ep11.json')))
M.WORDS = D['words']; M.SECS = {s['sec']: s for s in D['secs']}; M.CHUNKS = M.make_chunks()
M.KEY.update({'hemolytic': '#FF8A7A', 'hemolysis': '#FF8A7A', 'haptoglobin': R.CAP_YEL, 'retic': '#9CC3FF', 'spleen': '#C9A2E8'})
cue, S0, S1 = M.cue, M.S0, M.S1
T_END = S1('04') + float(os.environ.get('END_GAP', '0.3')); DUR = round(T_END + float(os.environ.get('END_HOLD', '1.2')), 2)
OUTRO_T = None
if O.enabled(): OUTRO_T, DUR = O.timing(S1('04')); T_END = min(T_END, OUTRO_T)
M.T_END = N.T_END = T_END; M.DUR = N.DUR = DUR
NAVY, RED, INK, YEL = N.NAVY, N.RED, N.INK, N.YEL
HEM = '#C8322B'; IV, EV = '#B5542C', '#7B4BC4'; GREY = '#9AA0AA'
OUT = '#2B2B33'; OL = E2.OL
write, title, icon, chip, rbc, note = N.write, N.title, E2.icon, E3.chip, E5.rbc, E7.note
PAGES = [('p1', 0.0, S0('02') - 0.3), ('p2', S0('02') - 0.3, S0('03') - 0.3), ('p3', S0('03') - 0.3, S0('04') - 0.3), ('p4', S0('04') - 0.3, DUR + 1)]
XF = 0.35

# ------------------------------------------------------------------ icons
def ic_spleen(c):
    p = skia.Path(); p.moveTo(-70, -40); p.cubicTo(-40, -90, 60, -80, 80, -20); p.cubicTo(96, 30, 60, 80, 0, 70)
    p.cubicTo(-30, 64, -20, 30, -50, 30); p.cubicTo(-90, 30, -96, -10, -70, -40); p.close()
    c.drawPath(p, paint(hexc('#B05A8C'))); c.drawPath(p, OL())
    c.drawCircle(-10, 0, 14, paint(hexc('#FFFFFF', 0.25)))
def ic_burst(c):
    rbc(c, 0, 0, 50, pallor=0.4)
    for a in range(0, 360, 45):
        r = math.radians(a); c.drawLine(64 * math.cos(r), 64 * math.sin(r), 84 * math.cos(r), 84 * math.sin(r), paint(hexc(HEM), 'stroke', 6))
def ic_urine(c): N.beaker(c, 0, 0, '#5B2C17', 1.3)
def ic_eaten(c):
    ic_spleen(c); rbc(c, 70, -50, 26, pallor=0.4)

def lab_chip(c, x, y, label, up, sub, col, t0, t, grey=False):
    k = back(prog(t, t0, t0 + 0.35))
    if k <= 0: return
    f1 = N.font('anton', 48); w = f1.measureText(label) + 130
    c.save(); c.translate(x, y); c.scale(k, k)
    r = skia.Rect.MakeLTRB(-w / 2, -44, w / 2, 44)
    c.drawRoundRect(r, 44, 44, paint(hexc('#FFFFFF'))); c.drawRoundRect(r, 44, 44, paint(hexc(GREY if grey else col), 'stroke', 5))
    c.drawString(label, -w / 2 + 34, 17, f1, paint(hexc(GREY if grey else OUT)))
    if grey: text(c, '?', w / 2 - 50, 22, 60, hexc(GREY), 'anton', 'center')
    else: R.arrow_up(c, w / 2 - 50, -2, 44, hexc(col), not up)
    c.restore()
    if sub and not grey: text(c, sub, x, y + 84, 32, hexc(OUT, 0.8 * clamp(k)), 'nbl', 'center')

# ------------------------------------------------------------------ pages
def p1(c, t):
    # the whole hook is on screen from frame one
    text(c, 'HEMOLYTIC', W / 2 + 4, 425, 190, hexc('#000000', 0.10), 'anton', 'center'); text(c, 'HEMOLYTIC', W / 2, 420, 190, hexc(HEM), 'anton', 'center')
    text(c, 'ANEMIA', W / 2, 560, 120, hexc(NAVY), 'anton', 'center')
    c.save(); c.translate(W / 2, 760); c.scale(1.3, 1.3); E6.ic_broken(c); c.restore()
    text(c, 'red cells dying too early', W / 2, 920, 46, hexc(INK), 'nbl', 'center')
    text(c, '(normal lifespan: 120 days)', W / 2, 975, 34, hexc(INK, 0.6), 'nb', 'center')
    ts = cue('01', 'Stay to the end')
    kk = 1.0 + 0.08 * math.sin(math.pi * clamp(prog(t, ts, ts + 0.5)))
    c.save(); c.translate(W / 2, 1160); c.scale(kk, kk); c.rotate(-3)
    c.drawRoundRect(skia.Rect.MakeLTRB(-380, -58, 380, 58), 20, 20, paint(hexc(YEL)))
    text(c, 'ONE LAB RULE AT THE END', 0, 22, 60, hexc(NAVY), 'anton', 'center'); c.restore()

def p2(c, t):
    title(c, 'HOW DO YOU SPOT IT?', 330, 104, NAVY, S0('02') - 0.1, t)
    tm = cue('02', 'The marrow fights back')
    icon(c, E6.ic_marrow, 200, 520, back(prog(t, tm, tm + 0.35)), 0.9)
    write(c, [('marrow ', INK), ('fights back', NAVY)], 310, 530, 44, tm + 0.1, t, 'nbl')
    lab_chip(c, W / 2, 680, 'RETIC', True, 'retic index > 2', HEM, cue('02', 'the retic goes up'), t)
    lab_chip(c, W / 2, 870, 'LDH', True, 'spilled from broken cells', HEM, cue('02', 'spill LDH'), t)
    lab_chip(c, W / 2, 1060, 'INDIRECT BILIRUBIN', True, 'heme → bilirubin', HEM, cue('02', 'indirect bilirubin'), t)
    lab_chip(c, W / 2, 1250, 'HAPTOGLOBIN', False, None, HEM, cue('02', 'so that rises too') + 0.4, t, grey=True)

def p3(c, t):
    title(c, 'WHERE IS IT HAPPENING?', 330, 92, NAVY, S0('03') - 0.1, t)
    for x, lab, col, tt in ((280, 'INSIDE VESSELS', IV, cue('03', 'burst inside vessels')), (800, 'IN THE SPLEEN', EV, cue('03', 'If the spleen eats them'))):
        kk = back(prog(t, tt, tt + 0.35))
        if kk > 0: c.save(); c.translate(x, 470); c.scale(kk, kk); R.pill(c, 0, 0, lab, 40, col, '#FFFFFF', 'anton', h=78); c.restore()
    k = eout(prog(t, cue('03', 'burst inside vessels'), cue('03', 'burst inside vessels') + 0.4))
    if k > 0: c.drawLine(W / 2, 430, W / 2, 1180, paint(hexc(OUT, 0.18 * k), 'stroke', 4))
    tb, tu = cue('03', 'burst inside vessels'), cue('03', 'turns it dark')
    icon(c, ic_burst, 280, 650, back(prog(t, tb + 0.2, tb + 0.55)), 1.0)
    write(c, [('cells ', INK), ('burst', IV)], 190, 790, 44, tb + 0.3, t, 'nbl')
    icon(c, ic_urine, 280, 930, back(prog(t, tu, tu + 0.35)), 1.0)
    write(c, [('dark urine', IV)], 175, 1070, 44, tu + 0.1, t, 'nbl')
    write(c, [('(hemoglobinuria)', INK)], 165, 1115, 30, tu + 0.3, t, 'nb')
    te, tj, ts = cue('03', 'If the spleen eats them'), cue('03', 'jaundice'), cue('03', 'a big spleen')
    icon(c, ic_eaten, 800, 650, back(prog(t, te + 0.2, te + 0.55)), 1.0)
    write(c, [('spleen ', INK), ('eats them', EV)], 655, 790, 44, te + 0.4, t, 'nbl')
    kj = back(prog(t, tj, tj + 0.35))
    if kj > 0: c.save(); c.translate(800, 930); c.scale(kj, kj); R.pill(c, 0, 0, 'JAUNDICE', 40, '#D9A21A', '#FFFFFF', 'anton', h=76); c.restore()
    write(c, [('+ big spleen', EV)], 690, 1070, 44, ts, t, 'nbl')
    note(c, [('deep dive on ', INK), ('each type', HEM), (' in the next episodes', INK)], 1250, cue('03', 'a big spleen') + 0.5, t, 30)

def p4(c, t):
    title(c, 'THE RULE', 330, 130, RED, S0('04') - 0.1, t)
    tc = cue('04', 'read the caption')
    kb = back(prog(t, tc, tc + 0.4))
    if kb > 0:
        c.save(); c.translate(W / 2, 1300); c.scale(kb, kb); c.rotate(-2)
        c.drawRoundRect(skia.Rect.MakeLTRB(-390, -54, 390, 54), 20, 20, paint(hexc(YEL)))
        text(c, 'WORKUP + TREATMENT: READ THE CAPTION', 0, 18, 44, hexc(NAVY), 'anton', 'center'); c.restore()
    tu = cue('04', 'everything goes up')
    ku = back(prog(t, tu, tu + 0.4))
    if ku > 0:
        c.save(); c.translate(W / 2, 470); c.scale(ku, ku); text(c, 'EVERYTHING GOES UP', 0, 0, 84, hexc(HEM), 'anton', 'center'); c.restore()
    for i, lab in enumerate(('RETIC', 'LDH', 'BILIRUBIN')):
        x = 200 + i * 340; kk = back(prog(t, tu + 0.25 + 0.15 * i, tu + 0.6 + 0.15 * i))
        if kk > 0:
            c.save(); c.translate(x, 590); c.scale(kk, kk); R.pill(c, 0, 0, lab, 40, '#FFFFFF', OUT, 'anton', h=76)
            c.drawRoundRect(skia.Rect.MakeLTRB(-130, -38, 130, 38), 38, 38, paint(hexc(HEM), 'stroke', 4)); c.restore()
            R.arrow_up(c, x + 150 * 0 + 0, 680, 40, hexc(HEM, clamp(kk)))
    te = cue('04', 'except haptoglobin')
    ke = back(prog(t, te, te + 0.4))
    if ke > 0:
        c.save(); c.translate(W / 2, 880); c.scale(ke, ke)
        c.drawRoundRect(skia.Rect.MakeLTRB(-420, -100, 420, 100), 30, 30, paint(hexc('#FFFFFF'))); c.drawRoundRect(skia.Rect.MakeLTRB(-420, -100, 420, 100), 30, 30, paint(hexc(NAVY), 'stroke', 6))
        text(c, 'EXCEPT HAPTOGLOBIN', -40, -6, 70, hexc(NAVY), 'anton', 'center')
        R.arrow_up(c, 360, -30, 56, hexc(NAVY), True)
        text(c, '< 25 mg/dL', 0, 62, 40, hexc(OUT, 0.8), 'nbl', 'center'); c.restore()
    tg = cue('04', 'grabbing free hemoglobin')
    write(c, [('used up ', INK), ('grabbing free hemoglobin', NAVY)], 190, 1070, 40, cue('04', "because it's used up"), t, 'nbl')

FN = {'p1': p1, 'p2': p2, 'p3': p3, 'p4': p4}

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
    if OUTRO_T is not None: O.draw(c, t, OUTRO_T, NAVY, YEL)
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
        for ts in sys.argv[2:]: skia.Image.fromarray(frame(float(ts)), colorType=skia.kRGBA_8888_ColorType).save(f'e11_{ts}.png')
    elif sys.argv[1] == 'part':
        k, n = int(sys.argv[2]), int(sys.argv[3]); NF = int(DUR * FPS)
        render_range(NF * k // n, NF * (k + 1) // n, f'e11_part{k}.mp4')
    else: print('DUR', DUR, 'OUTRO', OUTRO_T if OUTRO_T is not None else '')
