"""DDx Split ep28 - MUDPILES: hook (gap of 24, which one?) on frame one, why the gap opens + clues, payoff = osmolal gap."""
import os, sys, json, math, subprocess, skia
import render_ep27 as B
E7, N, M, R, O = B.E7, B.N, B.M, B.R, B.O
from render_light import hexc, clamp, prog, ease, eout, back, lerp, paint, text

W, H, FPS = 1080, 1920, 30
D = json.load(open(os.environ.get('EP28_TIMING', 'timing_ep28.json')))
M.WORDS = D['words']; M.SECS = {s['sec']: s for s in D['secs']}; M.CHUNKS = M.make_chunks()
M.KEY.update({'mudpiles': R.CAP_YEL, 'dka': '#FFB08A', 'dka.': '#FFB08A', 'lactate.': '#FFB08A', 'uremia.': '#FFB08A', 'aspirin.': '#FF8A7A',
              'methanol.': '#FF8A7A', 'glycol.': '#FF8A7A', 'osmolal': R.CAP_YEL, 'gap.': R.CAP_YEL})
cue, S0, S1 = M.cue, M.S0, M.S1
T_END = S1('04') + float(os.environ.get('END_GAP', '0.3')); DUR = round(T_END + float(os.environ.get('END_HOLD', '1.2')), 2)
OUTRO_T = None
if O.enabled(): OUTRO_T, DUR = O.timing(S1('04')); T_END = min(T_END, OUTRO_T)
M.T_END = N.T_END = T_END; M.DUR = N.DUR = DUR
NAVY, RED, INK, YEL = N.NAVY, N.RED, N.INK, N.YEL
ACID, BASE, ORG, TOX, GREY = '#C8322B', '#2E6FB7', '#B5542C', '#8E2A52', '#7C8290'
OUT = '#2B2B33'; WHITE = '#FFFFFF'
write, rrect, popat, updown = N.write, B.rrect, B.popat, B.updown
PAGES = [('p1', 0.0, S0('02') - 0.3), ('p2', S0('02') - 0.3, S0('03') - 0.3), ('p3', S0('03') - 0.3, S0('04') - 0.3), ('p4', S0('04') - 0.3, DUR + 1)]
XF = 0.35
PHOTO = (290, 905, 500, 330)   # x, y, w, h of the crystal photo (overlaid in the sandbox)

LET = [('M', 'methanol', TOX), ('U', 'uremia', ORG), ('D', 'DKA', ORG), ('P', 'propylene glycol', GREY), ('I', 'iron, INH', GREY),
       ('L', 'lactate', ORG), ('E', 'ethylene glycol', TOX), ('S', 'salicylates', TOX)]

def tile(c, x, y, L, col, s=104, fs=96):
    rrect(c, x - s / 2, y - s / 2, x + s / 2, y + s / 2, 18, col)
    text(c, L, x, y + fs * 0.36, fs, hexc(WHITE), 'anton', 'center')

def p1(c, t):
    # whole hook on screen from frame one
    rrect(c, 230, 190, 850, 470, 30, WHITE, NAVY, 6)
    text(c, 'ANION GAP', 540, 270, 64, hexc(NAVY), 'anton', 'center')
    text(c, '24', 470, 430, 170, hexc(ACID), 'anton', 'center')
    updown(c, 600, 360, ACID, True, 60)
    text(c, 'normal ~12', 720, 430, 36, hexc(INK, 0.6), 'nbl', 'center')
    text(c, 'WHICH ONE IS IT?', W / 2, 570, 76, hexc(RED), 'anton', 'center')
    tc = cue('01', 'Each one leaves')
    for i, (L, lab, col) in enumerate(LET):
        x = 113 + i * 122
        bob = 8 * math.sin(max(0, t - tc - i * 0.08) * 9) * (1 - eout(prog(t, tc + i * 0.08 + 0.3, tc + i * 0.08 + 0.6))) if t > tc + i * 0.08 else 0
        tile(c, x, 690 - bob, L, col, 112, 100)
        ws = lab.split(' ')
        for j, wd in enumerate(ws if len(ws) > 1 else [lab]): text(c, wd, x, 790 + j * 32, 26, hexc(INK, 0.85), 'nbl', 'center')
    text(c, 'EACH ONE LEAVES A CLUE', W / 2, 960, 60, hexc(NAVY), 'anton', 'center')
    c.save(); c.translate(W / 2, 1120); c.rotate(-3)
    rrect(c, -400, -44, 400, 44, 14, YEL)
    text(c, 'THE LAB MOST PEOPLE FORGET: AT THE END', 0, 15, 40, hexc(NAVY), 'anton', 'center'); c.restore()

def row(c, t, y, L, col, clue, dx, t0, t1):
    k = back(prog(t, t0, t0 + 0.4))
    popat(c, 180, y, k, lambda: tile(c, 0, 0, L, col, 110, 98))
    write(c, clue, 270, y + 14, 40, t0 + 0.05, t, 'nbl')
    k2 = back(prog(t, t1, t1 + 0.4))
    if k2 > 0:
        B.N.hand_arrow(c, (650, y, 680, y, 700, y, 730, y), t1 - 0.15, t, OUT, 5)
        popat(c, 880, y, k2, lambda: R.pill(c, 0, 0, dx, 44, col, WHITE, 'anton', h=80))

def gap_bars(c, t, t0):
    k = eout(prog(t, t0, t0 + 0.4))
    if k <= 0: return
    c.saveLayerAlpha(None, int(255 * k))
    base, sc, w = 720, 1.9, 80
    for x, (cl, hc, gp), lab in ((640, (104, 24, 12), 'normal'), (840, (104, 12, 24), 'MUDPILES')):
        gk = 1.0 if lab == 'normal' else eout(prog(t, t0 + 0.4, t0 + 1.0))
        hc2 = 24 - (24 - hc) * gk; gp2 = 12 + (gp - 12) * gk
        y = base
        for v, col, nm in ((cl, '#8FB3E0', 'Cl'), (hc2, BASE, ''), (gp2, ACID, 'gap')):
            hh = v * sc; c.drawRect(skia.Rect.MakeLTRB(x, y - hh, x + w, y), paint(hexc(col)))
            if nm == 'Cl': text(c, 'Cl', x + w / 2, y - hh / 2 + 12, 34, hexc(NAVY), 'anton', 'center')
            if nm == 'gap': text(c, 'gap', x + w + 10, y - hh / 2 + 10, 28, hexc(ACID), 'anton')
            y -= hh
        c.drawRect(skia.Rect.MakeLTRB(x, y, x + w, base), paint(hexc(OUT, 0.7), 'stroke', 3))
        text(c, lab, x + w / 2, base + 40, 28, hexc(INK, 0.8), 'nbl', 'center')
    c.restore()

def p2(c, t):
    write(c, [('WHY THE ', NAVY), ('GAP', ACID), (' OPENS', NAVY)], 130, 330, 66, S0('02'), t, 'anton')
    ta = cue('02', 'adds an acid')
    write(c, [('an acid the lab', INK)], 130, 430, 40, ta, t, 'nbl')
    write(c, [("doesn't ", INK), ('measure', ACID)], 130, 480, 40, ta + 0.3, t, 'nbl')
    write(c, [('uses up bicarb,', INK)], 130, 560, 36, ta + 0.7, t, 'nbl')
    write(c, [('chloride stays put', INK)], 130, 605, 36, ta + 0.9, t, 'nbl')
    write(c, [('= wider gap', ACID)], 130, 665, 44, ta + 1.1, t, 'anton')
    gap_bars(c, t, ta)
    tcl = cue('02', 'Now the clues')
    write(c, [('THE CLUES', NAVY)], 130, 830, 60, tcl, t, 'anton')
    row(c, t, 940, 'D', ORG, [('ketones + ', INK), ('high sugar', ACID)], 'DKA', cue('02', 'Ketones'), cue('02', 'mean DKA'))
    row(c, t, 1090, 'L', ORG, [('shock or ', INK), ('seizure', ACID)], 'LACTATE', cue('02', 'Shock'), cue('02', 'means lactate'))
    row(c, t, 1240, 'U', ORG, [('high ', INK), ('BUN', ACID)], 'UREMIA', cue('02', 'A high BUN'), cue('02', 'means uremia'))

def p3(c, t):
    write(c, [('THE ', NAVY), ('TOXIC', TOX), (' ONES', NAVY)], 130, 330, 66, S0('03') - 0.1, t, 'anton')
    row(c, t, 440, 'S', TOX, [('ringing ears + ', INK)], 'ASPIRIN', cue('03', 'Ringing ears'), cue('03', 'means aspirin'))
    k = eout(prog(t, cue('03', 'respiratory alkalosis'), cue('03', 'respiratory alkalosis') + 0.3))
    if k > 0: text(c, 'respiratory alkalosis', 270, 500, 32, hexc(BASE, k), 'nbl')
    row(c, t, 610, 'M', TOX, [('snowstorm ', INK), ('vision', ACID)], 'METHANOL', cue('03', 'Blurry'), cue('03', 'means methanol'))
    row(c, t, 770, 'E', TOX, [('kidney failure', INK)], 'ETHYLENE GLY.', cue('03', 'Kidney failure'), cue('03', 'means ethylene glycol'))
    k = eout(prog(t, cue('03', 'oxalate crystals'), cue('03', 'oxalate crystals') + 0.3))
    if k > 0: text(c, '+ oxalate crystals', 270, 830, 32, hexc(TOX, k), 'nbl')
    tp = cue('03', 'oxalate crystals')
    kp = eout(prog(t, tp, tp + 0.4))
    if kp > 0:
        x, y, w, h = PHOTO
        c.saveLayerAlpha(None, int(255 * kp))
        rrect(c, x - 8, y - 8, x + w + 8, y + h + 8, 14, WHITE, TOX, 6)
        c.drawRect(skia.Rect.MakeLTRB(x, y, x + w, y + h), paint(hexc('#D9CFC4')))
        text(c, 'calcium oxalate crystals (urine)', W / 2, y + h + 46, 28, hexc(INK, 0.8), 'nbl', 'center')
        text(c, 'Ajay Kumar Chaurasiya, CC BY-SA 4.0', W / 2, y + h + 80, 20, hexc('#55505A'), 'nb', 'center')
        c.restore()

def p4(c, t):
    tr = cue('04', 'read the caption')
    popat(c, W / 2, 300, back(prog(t, S0('04'), S0('04') + 0.4)), lambda: (rrect(c, -290, -38, 290, 38, 14, YEL), text(c, 'TREATMENT: READ THE CAPTION', 0, 14, 40, hexc(NAVY), 'anton', 'center')), rot=-2)
    to = cue('04', 'the osmolal gap')
    write(c, [('THE LAB PEOPLE ', NAVY), ('FORGET', RED)], 130, 430, 66, cue('04', 'Now the lab'), t, 'anton')
    def card():
        rrect(c, -420, -150, 420, 150, 30, NAVY, YEL, 6)
        text(c, 'OSMOLAL GAP', 0, -70, 80, hexc(YEL), 'anton', 'center')
        text(c, 'measured − calculated osm', 0, 0, 46, hexc(WHITE), 'anton', 'center')
        text(c, 'calc = 2 Na + glucose/18 + BUN/2.8', 0, 60, 34, hexc(WHITE, 0.85), 'nbl', 'center')
        text(c, 'normal < 10', 0, 112, 32, hexc(YEL), 'nbl', 'center')
    popat(c, W / 2, 660, back(prog(t, to, to + 0.45)), card)
    ts = cue('04', 'small molecules')
    ks = eout(prog(t, ts, ts + 0.4))
    if ks > 0:
        c.saveLayerAlpha(None, int(255 * ks))
        rrect(c, 140, 870, 940, 1080, 26, WHITE, TOX, 5)
        import random; rnd = random.Random(4)
        n = int(26 * eout(prog(t, cue('04', 'add osmoles'), cue('04', 'add osmoles') + 0.8)))
        for i in range(26):
            x, y = 180 + rnd.random() * 300, 900 + rnd.random() * 150
            c.drawCircle(x, y, 9, paint(hexc(TOX if i < n else '#D6D0DA')))
        text(c, 'methanol +', 720, 950, 40, hexc(TOX), 'anton', 'center')
        text(c, 'ethylene glycol', 720, 1000, 40, hexc(TOX), 'anton', 'center')
        text(c, 'small, add osmoles', 720, 1050, 32, hexc(INK), 'nbl', 'center')
        c.restore()
    tf = cue('04', 'flags a toxic alcohol')
    def stamp():
        rrect(c, -400, -78, 400, 78, 22, YEL, NAVY, 6)
        text(c, 'HIGH = TOXIC ALCOHOL', 0, 26, 76, hexc(NAVY), 'anton', 'center')
    popat(c, W / 2, 1210, back(prog(t, tf, tf + 0.4)), stamp, rot=-3)
    ke = eout(prog(t, cue('04', 'early'), cue('04', 'early') + 0.4))
    if ke > 0: text(c, 'before the gap even opens', W / 2, 1335, 36, hexc(RED, ke), 'nbl', 'center')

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
        for ts in sys.argv[2:]: skia.Image.fromarray(frame(float(ts)), colorType=skia.kRGBA_8888_ColorType).save(f'e28_{ts}.png')
    elif sys.argv[1] == 'part':
        k, n = int(sys.argv[2]), int(sys.argv[3]); NF = int(DUR * FPS)
        render_range(NF * k // n, NF * (k + 1) // n, f'e28_part{k}.mp4')
    elif sys.argv[1] == 'slots':
        x, y, w, h = PHOTO; print('SLOT ox', x, y, w, h, round(cue('03', 'oxalate crystals'), 3), round(S0('04') - 0.3, 3))
    else: print('DUR', DUR, 'OUTRO', OUTRO_T if OUTRO_T is not None else '')
