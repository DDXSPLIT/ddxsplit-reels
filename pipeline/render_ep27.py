"""DDx Split ep27 - the acid-base map: whole map on frame one, steps 1-2 (pH, who caused it), step 3 (anion gap), step 4 payoff (Winter's)."""
import os, sys, json, math, subprocess, skia
import render_ep7 as E7
E6, E5, E3, E2, N, M, R = E7.E6, E7.E5, E7.E3, E7.E2, E7.N, E7.M, E7.R
from render_light import hexc, clamp, prog, ease, eout, back, lerp, paint, text
import outro as O

W, H, FPS = 1080, 1920, 30
D = json.load(open(os.environ.get('EP27_TIMING', 'timing_ep27.json')))
M.WORDS = D['words']; M.SECS = {s['sec']: s for s in D['secs']}; M.CHUNKS = M.make_chunks()
M.KEY.update({'acidosis': '#FF8A7A', 'acidosis,': '#FF8A7A', 'alkalosis': '#9CC3FF', 'alkalosis.': '#9CC3FF', 'acid': '#FF8A7A', 'acid,': '#FF8A7A',
              'base': '#9CC3FF', 'base.': '#9CC3FF', 'gap': R.CAP_YEL, 'gap.': R.CAP_YEL, 'winters': R.CAP_YEL, 'hiding': R.CAP_YEL, 'hiding.': R.CAP_YEL})
cue, S0, S1 = M.cue, M.S0, M.S1
T_END = S1('04') + float(os.environ.get('END_GAP', '0.3')); DUR = round(T_END + float(os.environ.get('END_HOLD', '1.2')), 2)
OUTRO_T = None
if O.enabled(): OUTRO_T, DUR = O.timing(S1('04')); T_END = min(T_END, OUTRO_T)
M.T_END = N.T_END = T_END; M.DUR = N.DUR = DUR
NAVY, RED, INK, YEL = N.NAVY, N.RED, N.INK, N.YEL
ACID, BASE, OK_, MET, RESP = '#C8322B', '#2E6FB7', '#3E9B5C', '#B5542C', '#7B4BC4'
OUT = '#2B2B33'; WHITE = '#FFFFFF'
write = N.write
PAGES = [('p1', 0.0, S0('02') - 0.3), ('p2', S0('02') - 0.3, S0('03') - 0.3), ('p3', S0('03') - 0.3, S0('04') - 0.3), ('p4', S0('04') - 0.3, DUR + 1)]
XF = 0.35

def rrect(c, l, t_, r, b, rad, fill, stroke=None, sw=5):
    rc = skia.Rect.MakeLTRB(l, t_, r, b)
    c.drawRoundRect(rc, rad, rad, paint(hexc(fill) if isinstance(fill, str) else fill))
    if stroke: c.drawRoundRect(rc, rad, rad, paint(hexc(stroke), 'stroke', sw))

def popat(c, x, y, k, fn, rot=0):
    if k <= 0: return
    c.save(); c.translate(x, y); c.scale(k, k)
    if rot: c.rotate(rot)
    fn(); c.restore()

def arrow_down(c, x, y0, y1, col=OUT, a=0.55):
    c.drawLine(x, y0, x, y1 - 8, paint(hexc(col, a), 'stroke', 6))
    p = skia.Path(); p.moveTo(x - 16, y1 - 20); p.lineTo(x + 16, y1 - 20); p.lineTo(x, y1); p.close(); c.drawPath(p, paint(hexc(col, a)))

def updown(c, x, y, col, up, s=34):
    R.arrow_up(c, x, y, s, hexc(col), not up)

# ------------------------------------------------------------------ mini-map
STEPS = [('1', 'pH'), ('2', 'CAUSE'), ('3', 'GAP'), ('4', "WINTER'S")]
def minimap(c, active, t, t0):
    k = eout(prog(t, t0, t0 + 0.4))
    if k <= 0: return
    c.saveLayerAlpha(None, int(255 * k))
    for i, (n, lab) in enumerate(STEPS):
        x = 175 + i * 243; on = i == active; done = i < active
        if i: c.drawLine(x - 243 + 105, 222, x - 105, 222, paint(hexc(OUT, 0.35), 'stroke', 4))
        rrect(c, x - 105, 186, x + 105, 258, 18, NAVY if on else ('#E4E8F2' if done else '#FFFFFF'), NAVY, 4)
        text(c, n + '  ' + lab, x, 236, 38, hexc(WHITE if on else NAVY, 1 if on or done else 0.45), 'anton', 'center')
    c.restore()

# ------------------------------------------------------------------ pages
CARDS = [('1', 'pH', 'acidosis or alkalosis?'), ('2', 'CO2 vs BICARB', 'who caused it?'), ('3', 'ANION GAP', 'high or normal?')]
def p1(c, t):
    # the whole hook is on screen from frame one
    text(c, 'ACID-BASE', W / 2 + 5, 345, 170, hexc('#000000', 0.10), 'anton', 'center')
    text(c, 'ACID-BASE', W / 2, 340, 170, hexc(NAVY), 'anton', 'center')
    text(c, 'EVERY QUESTION, 4 STEPS', W / 2, 430, 66, hexc(RED), 'anton', 'center')
    tp = cue('01', 'the whole map')
    for i, (n, big, sub) in enumerate(CARDS):
        y = 500 + i * 200
        pulse = 1 + 0.04 * math.sin(max(0, t - tp - 0.25 * i) * 6) * eout(prog(t, tp + 0.25 * i, tp + 0.25 * i + 0.2)) * (1 - eout(prog(t, tp + 0.25 * i + 0.5, tp + 0.25 * i + 0.8)))
        c.save(); c.translate(W / 2, y + 75); c.scale(pulse, pulse); c.translate(-W / 2, -(y + 75))
        rrect(c, 130, y, 950, y + 150, 26, WHITE, NAVY, 5)
        c.drawCircle(210, y + 75, 46, paint(hexc(NAVY))); text(c, n, 210, y + 98, 64, hexc(WHITE), 'anton', 'center')
        text(c, big, 290, y + 78, 60, hexc(NAVY), 'anton')
        text(c, sub, 290, y + 126, 36, hexc(INK, 0.75), 'nbl')
        c.restore()
        arrow_down(c, W / 2, y + 152, y + 198)
    y = 1100
    ts = cue('01', 'the step most people skip')
    sk = 1 + 0.05 * math.sin(max(0, t - ts) * 7) * (1 if t > ts else 0) * (1 - eout(prog(t, ts + 0.8, ts + 1.2)))
    c.save(); c.translate(W / 2, y + 75); c.scale(sk, sk); c.translate(-W / 2, -(y + 75))
    rrect(c, 130, y, 950, y + 150, 26, NAVY, YEL, 7)
    c.drawCircle(210, y + 75, 46, paint(hexc(YEL))); text(c, '4', 210, y + 98, 64, hexc(NAVY), 'anton', 'center')
    text(c, '? ? ?', 560, y + 100, 90, hexc(YEL), 'anton', 'center')
    c.restore()
    c.save(); c.translate(W / 2, 1305); c.rotate(-3)
    rrect(c, -380, -42, 380, 42, 14, YEL)
    text(c, 'THE STEP MOST PEOPLE SKIP: AT THE END', 0, 15, 40, hexc(NAVY), 'anton', 'center'); c.restore()

def p2(c, t):
    t2 = cue('02', 'Step two')
    minimap(c, 0 if t < t2 else 1, t, S0('02') - 0.2)
    write(c, [('STEP 1: ', RED), ('THE pH', NAVY)], 130, 370, 66, S0('02'), t, 'anton')
    # pH ruler 7.20 .. 7.60
    kb = eout(prog(t, S0('02') + 0.2, S0('02') + 0.6))
    X = lambda v: 140 + (v - 7.20) / 0.40 * 800
    if kb > 0:
        c.saveLayerAlpha(None, int(255 * kb))
        sh = skia.GradientShader.MakeLinear([skia.Point(140, 0), skia.Point(940, 0)],
                                            [hexc(ACID), hexc('#F2C9C4'), hexc('#CFE8D6'), hexc('#C9DBF2'), hexc(BASE)], [0, 0.34, 0.5, 0.66, 1])
        pp = skia.Paint(Shader=sh, AntiAlias=True); c.drawRoundRect(skia.Rect.MakeLTRB(140, 420, 940, 480), 30, 30, pp)
        c.drawRoundRect(skia.Rect.MakeLTRB(140, 420, 940, 480), 30, 30, paint(hexc(OUT, 0.6), 'stroke', 3))
        c.restore()
    for v, ph in ((7.35, '7.35'), (7.45, '7.45')):
        k = back(prog(t, cue('02', ph), cue('02', ph) + 0.35))
        if k > 0:
            c.drawLine(X(v), 405, X(v), 495, paint(hexc(OUT, clamp(k)), 'stroke', 6))
            text(c, ph, X(v), 545, 44 * clamp(k) + 0.1, hexc(OUT, clamp(k)), 'anton', 'center')
    if t > cue('02', '7.45'): text(c, 'normal', X(7.40), 470, 30, hexc(OK_, eout(prog(t, cue('02', '7.45'), cue('02', '7.45') + 0.4))), 'nbl', 'center')
    for x, lab, col, ph in ((250, 'ACIDOSIS', ACID, 'acidosis,'), (830, 'ALKALOSIS', BASE, 'alkalosis.')):
        popat(c, x, 610, back(prog(t, cue('02', ph), cue('02', ph) + 0.4)), lambda lab=lab, col=col: R.pill(c, 0, 0, lab, 44, col, WHITE, 'anton', h=76))
    write(c, [('STEP 2: ', RED), ('WHO CAUSED IT?', NAVY)], 130, 740, 66, t2, t, 'anton')
    popat(c, 300, 820, back(prog(t, cue('02', 'CO2 acts'), cue('02', 'CO2 acts') + 0.4)), lambda: R.pill(c, 0, 0, 'CO2 = ACID', 44, ACID, WHITE, 'anton', h=76))
    popat(c, 780, 820, back(prog(t, cue('02', 'bicarb as'), cue('02', 'bicarb as') + 0.4)), lambda: R.pill(c, 0, 0, 'HCO3 = BASE', 44, BASE, WHITE, 'anton', h=76))
    tw = cue('02', 'Whichever one')
    rows = [('pH LOW', ACID, [('CO2', True, 'RESPIRATORY', 'ACIDOSIS', RESP), ('HCO3', False, 'METABOLIC', 'ACIDOSIS', MET)]),
            ('pH HIGH', BASE, [('CO2', False, 'RESPIRATORY', 'ALKALOSIS', RESP), ('HCO3', True, 'METABOLIC', 'ALKALOSIS', MET)])]
    for r, (rl, rc, cells) in enumerate(rows):
        y = 900 + r * 235
        kr = eout(prog(t, tw + r * 0.5, tw + r * 0.5 + 0.3))
        if kr > 0:
            text(c, rl.split(' ')[0], 175, y + 95, 40, hexc(rc, kr), 'anton', 'center'); text(c, rl.split(' ')[1], 175, y + 140, 40, hexc(rc, kr), 'anton', 'center')
        for j, (who, up, l1, l2, col) in enumerate(cells):
            tc = tw + r * 0.5 + j * 0.25
            def cell(who=who, up=up, l1=l1, l2=l2, col=col):
                rrect(c, -180, -105, 180, 105, 24, WHITE, col, 5)
                text(c, who, -20, -30, 56, hexc(ACID if who == 'CO2' else BASE), 'anton', 'center')
                updown(c, 60, -50, ACID if who == 'CO2' else BASE, up, 34)
                text(c, l1, 0, 32, 38, hexc(col), 'anton', 'center'); text(c, l2, 0, 78, 38, hexc(col), 'anton', 'center')
            popat(c, 445 + j * 390, y + 105, back(prog(t, tc, tc + 0.4)), cell)

def gamble(c, t, t0):
    k = eout(prog(t, t0, t0 + 0.5))
    if k <= 0: return
    c.saveLayerAlpha(None, int(255 * k))
    base, sc = 760, 2.0   # mEq -> px (140 mEq = 280 px)
    x1, x2, w = 770, 880, 90
    c.drawRect(skia.Rect.MakeLTRB(x1, base - 140 * sc, x1 + w, base), paint(hexc('#E9B949')))
    text(c, 'Na', x1 + w / 2, base - 120, 40, hexc(NAVY), 'anton', 'center')
    segs = [(104, '#8FB3E0', 'Cl'), (24, BASE, 'HCO3'), (12, ACID, 'GAP')]
    y = base
    for v, col, lab in segs:
        hh = v * sc
        if lab == 'GAP':
            kg = eout(prog(t, t0 + 0.4, t0 + 0.8)); hh *= kg
        c.drawRect(skia.Rect.MakeLTRB(x2, y - hh, x2 + w, y), paint(hexc(col)))
        if lab == 'Cl': text(c, lab, x2 + w / 2, y - hh / 2 + 14, 38, hexc(NAVY), 'anton', 'center')
        elif lab == 'HCO3': text(c, lab, x2 + w / 2, y - hh / 2 + 10, 26, hexc(WHITE), 'anton', 'center')
        else: text(c, 'GAP', x2 + w + 12, y - hh / 2 + 10, 30, hexc(ACID), 'anton')
        y -= hh
    for xx in (x1, x2): c.drawRect(skia.Rect.MakeLTRB(xx, base - 140 * sc, xx + w, base), paint(hexc(OUT, 0.7), 'stroke', 3))
    c.restore()

def p3(c, t):
    minimap(c, 2, t, S0('03') - 0.2)
    write(c, [('STEP 3: ', RED), ('THE ANION GAP', NAVY)], 130, 370, 66, S0('03'), t, 'anton')
    tg = cue('03', 'the anion gap')
    k = eout(prog(t, S0('03') + 0.3, S0('03') + 0.6))
    if k > 0: text(c, 'for metabolic acidosis', 130, 425, 34, hexc(MET, k), 'nbl')
    kf = back(prog(t, tg, tg + 0.4))
    if kf > 0:
        def fbox():
            rrect(c, -300, -80, 300, 80, 24, WHITE, NAVY, 5)
            text(c, 'Na − (Cl + HCO3)', 0, 10, 54, hexc(NAVY), 'anton', 'center')
            text(c, 'normal: about 12', 0, 58, 32, hexc(INK, 0.75), 'nbl', 'center')
        popat(c, 430, 560, kf, fbox)
    gamble(c, t, tg + 0.2)
    th, tn = cue('03', 'A high gap'), cue('03', 'A normal gap')
    c.drawLine(W / 2, 800, W / 2, 1350, paint(hexc(OUT, 0.18 * eout(prog(t, th, th + 0.4))), 'stroke', 4))
    for x, lab, col, tt in ((300, 'HIGH GAP', ACID, th), (780, 'NORMAL GAP', BASE, tn)):
        popat(c, x, 830, back(prog(t, tt, tt + 0.4)), lambda lab=lab, col=col: R.pill(c, 0, 0, lab, 48, col, WHITE, 'anton', h=82))
    write(c, [('acids ', INK), ('ADDED', ACID)], 150, 930, 44, cue('03', 'extra acids'), t, 'nbl')
    for i, (lab, ph) in enumerate((('lactate', 'lactate'), ('ketones (DKA)', 'ketones'), ('aspirin', 'aspirin'))):
        write(c, [('• ' + lab, INK)], 150, 1010 + i * 62, 40, cue('03', ph), t, 'nbl')
    km = eout(prog(t, cue('03', 'aspirin'), cue('03', 'aspirin') + 0.4))
    if km > 0:
        text(c, 'full list:', 150, 1240, 30, hexc(INK, 0.6 * km), 'nbl'); text(c, 'MUDPILES', 150, 1300, 58, hexc(ACID, km), 'anton')
    write(c, [('bicarb ', INK), ('LOST', BASE)], 630, 930, 44, cue('03', 'bicarb was lost'), t, 'nbl')
    write(c, [('• diarrhea', INK)], 630, 1010, 40, cue('03', 'diarrhea'), t, 'nbl')
    write(c, [('• renal tubular', INK)], 630, 1072, 40, cue('03', 'diarrhea') + 0.3, t, 'nbl')
    write(c, [('   acidosis', INK)], 630, 1124, 40, cue('03', 'diarrhea') + 0.5, t, 'nbl')
    tc = cue('03', 'chloride rises')
    def clbox():
        rrect(c, -200, -62, 200, 62, 20, '#E7EFFA', BASE, 4)
        text(c, 'Cl', -110, 18, 58, hexc(NAVY), 'anton', 'center'); updown(c, -50, -2, BASE, True, 30)
        text(c, 'replaces', 70, -4, 32, hexc(INK), 'nbl', 'center'); text(c, 'bicarb', 70, 34, 32, hexc(INK), 'nbl', 'center')
    popat(c, 790, 1240, back(prog(t, tc, tc + 0.4)), clbox)
    if t > tc: text(c, 'hyperchloremic', 790, 1345, 32, hexc(BASE, eout(prog(t, tc + 0.3, tc + 0.7))), 'nbl', 'center')

def p4(c, t):
    minimap(c, 3, t, S0('04') - 0.2)
    write(c, [('STEP 4: ', RED), ("WINTER'S FORMULA", NAVY)], 130, 370, 66, S0('04'), t, 'anton')
    tsk = cue('04', 'the one people skip')
    kk = back(prog(t, tsk, tsk + 0.4))
    popat(c, 830, 290 + 140, kk, lambda: (rrect(c, -150, -30, 150, 30, 12, YEL), text(c, 'MOST PEOPLE SKIP', 0, 12, 32, hexc(NAVY), 'anton', 'center')), rot=-4)
    te = cue('04', 'Expected CO2')
    def fcard():
        rrect(c, -420, -120, 420, 120, 30, NAVY, YEL, 6)
        text(c, 'EXPECTED CO2', 0, -52, 44, hexc(YEL), 'anton', 'center')
        text(c, '1.5 × HCO3 + 8', 0, 40, 92, hexc(WHITE), 'anton', 'center')
        text(c, '± 2', 0, 96, 36, hexc(WHITE, 0.8), 'nbl', 'center')
    popat(c, W / 2, 570, back(prog(t, te, te + 0.45)), fcard)
    tr = cue('04', 'If the real')
    for j, (lab, up, res, col) in enumerate((('REAL CO2 HIGHER', True, 'respiratory acidosis', ACID), ('REAL CO2 LOWER', False, 'respiratory alkalosis', BASE))):
        tt = tr + j * 0.35
        def branch(lab=lab, up=up, res=res, col=col):
            rrect(c, -220, -110, 220, 110, 24, WHITE, col, 5)
            text(c, lab, 0, -50, 42, hexc(col), 'anton', 'center')
            text(c, '+ hidden', 0, 10, 34, hexc(INK, 0.75), 'nbl', 'center')
            text(c, res, 0, 60, 36, hexc(INK), 'nbl', 'center')
        popat(c, 300 + j * 480, 850, back(prog(t, tt, tt + 0.4)), branch)
    th = cue('04', 'a second disorder')
    def stamp():
        rrect(c, -400, -78, 400, 78, 22, YEL, NAVY, 6)
        text(c, '2 DISORDERS AT ONCE', 0, 26, 76, hexc(NAVY), 'anton', 'center')
    popat(c, W / 2, 1110, back(prog(t, th, th + 0.4)), stamp, rot=-3)
    ke = eout(prog(t, th + 0.6, th + 1.0))
    if ke > 0:
        text(c, 'classic: aspirin overdose =', W / 2, 1265, 36, hexc(INK, ke), 'nbl', 'center')
        text(c, 'metabolic acidosis + respiratory alkalosis', W / 2, 1315, 36, hexc(RED, ke), 'nbl', 'center')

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
        for ts in sys.argv[2:]: skia.Image.fromarray(frame(float(ts)), colorType=skia.kRGBA_8888_ColorType).save(f'e27_{ts}.png')
    elif sys.argv[1] == 'part':
        k, n = int(sys.argv[2]), int(sys.argv[3]); NF = int(DUR * FPS)
        render_range(NF * k // n, NF * (k + 1) // n, f'e27_part{k}.mp4')
    else: print('DUR', DUR, 'OUTRO', OUTRO_T if OUTRO_T is not None else '')
