"""DDx Split ep44 - all 12 cranial nerves, one map (anemia-map format): Sensory / Motor / Both."""
import os, sys, json, math, subprocess, skia
import render_ep6 as E6x
E5, E3, E2, N, M, R = E6x.E5, E6x.E3, E6x.E2, E6x.N, E6x.M, E6x.R
from render_light import hexc, clamp, prog, ease, eout, back, lerp, paint, text

W, H, FPS = 1080, 1920, 30
D = json.load(open(os.environ.get('EP44_TIMING', 'timing_ep44_voice.json')))
M.WORDS = D['words']; M.SECS = {s['sec']: s for s in D['secs']}; M.CHUNKS = M.make_chunks()
SC, MC, BC = '#2E6FB7', '#C8322B', '#7B4BC4'
M.KEY.update({'sensory': '#9CC3FF', 'sensory,': '#9CC3FF', 'motor': '#FF8A7A', 'motor,': '#FF8A7A', 'both.': '#D2B8FF', 'both': '#D2B8FF',
              'down': R.CAP_YEL, 'out.': R.CAP_YEL, 'weak': R.CAP_YEL, 'away': R.CAP_YEL, 'map.': R.CAP_YEL})
cue, S0, S1 = M.cue, M.S0, M.S1
T_END = S1('05') + 0.3; DUR = round(T_END + 0.8, 2)
M.T_END = N.T_END = T_END; M.DUR = N.DUR = DUR
NAVY, RED, INK, YEL = N.NAVY, N.RED, N.INK, N.YEL
OUT = '#2B2B33'; OL = E2.OL; WHITE = '#FFFFFF'
write, title = N.write, N.title
PAGES = [('p1', 0.0, S0('02') - 0.3), ('p2', S0('02') - 0.3, S0('03') - 0.3), ('p3', S0('03') - 0.3, S0('04') - 0.3),
         ('p4', S0('04') - 0.3, S0('05') - 0.3), ('p5', S0('05') - 0.3, DUR + 1)]
XF = 0.4
ROMAN = ['I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI', 'XII']
WORDS12 = ['Some', 'Say', 'Marry', 'Money', 'But', 'My', 'Brother', 'Says', 'Big', 'Brains', 'Matter', 'More']
TYPE = {'S': SC, 'M': MC, 'B': BC}

BR = [('SENSORY', 'feel only', SC, 200), ('MOTOR', 'move only', MC, 540), ('BOTH', 'feel + move', BC, 880)]
def root(c, a=1.0):
    r = skia.Rect.MakeLTRB(350, 285, 730, 355); c.drawRoundRect(r, 18, 18, paint(hexc(NAVY, a))); text(c, 'CRANIAL NERVES', 540, 336, 46, hexc(WHITE, a), 'anton', 'center')
def branches(c, active=None):
    for i, (nm, sub, col, x) in enumerate(BR):
        on = active is None or i == active; a = 1.0 if on else 0.28
        c.drawLine(540, 355, x, 405, paint(hexc(OUT, 0.5 * a + 0.1), 'stroke', 5))
        rr = skia.Rect.MakeLTRB(x - 150, 405, x + 150, 505)
        c.drawRoundRect(rr, 20, 20, paint(hexc(col if on else WHITE, 1.0 if on else 0.6))); c.drawRoundRect(rr, 20, 20, paint(hexc(col, a), 'stroke', 5))
        text(c, nm, x, 450, 44, hexc(WHITE if on else col, 1 if on else 0.5), 'anton', 'center')
        text(c, sub, x, 490, 28, hexc(WHITE if on else col, 0.9 if on else 0.45), 'nbl', 'center')
def minimap(c, active, t, t0):
    k = eout(prog(t, t0, t0 + 0.4))
    if k <= 0: return
    c.saveLayerAlpha(None, int(255 * k)); root(c); branches(c, active); c.restore()

# ------------------------------------------------------------------ small drawn icons
def eye(c, x, y, s=1.0, dx=0.0, dy=0.0):
    p = skia.Path(); p.moveTo(x - 46 * s, y); p.quadTo(x, y - 34 * s, x + 46 * s, y); p.quadTo(x, y + 34 * s, x - 46 * s, y); p.close()
    c.drawPath(p, paint(hexc(WHITE))); c.drawPath(p, OL(4))
    c.drawCircle(x + dx * s, y + dy * s, 15 * s, paint(hexc('#4A7BB7'))); c.drawCircle(x + dx * s, y + dy * s, 7 * s, paint(hexc('#111111')))
def nose(c, x, y):
    p = skia.Path(); p.moveTo(x - 6, y - 44); p.cubicTo(x - 10, y - 10, x - 34, y + 14, x - 26, y + 30); p.quadTo(x - 6, y + 40, x + 18, y + 30)
    c.drawPath(p, paint(hexc(OUT), 'stroke', 6))
    for k in range(3):
        a = skia.Path(); a.addArc(skia.Rect.MakeLTRB(x + 20 + k * 14 - 12, y - 30 - 12, x + 20 + k * 14 + 12, y - 30 + 12), -60, 120)
        c.drawPath(a, paint(hexc(SC, 0.8), 'stroke', 4))
def ear(c, x, y):
    a = skia.Path(); a.addArc(skia.Rect.MakeLTRB(x - 30, y - 44, x + 30, y + 44), 160, 260); c.drawPath(a, paint(hexc(OUT), 'stroke', 7))
    b = skia.Path(); b.addArc(skia.Rect.MakeLTRB(x - 12, y - 18, x + 14, y + 16), 180, 220); c.drawPath(b, paint(hexc(OUT), 'stroke', 5))

def row(c, t, y, num, col, ttl, sub, t0, icon=None, h=150):
    k = eout(prog(t, t0, t0 + 0.35))
    if k <= 0: return
    c.save(); c.translate((1 - k) * 70, 0); c.saveLayerAlpha(None, int(255 * k))
    rr = skia.Rect.MakeLTRB(80, y, 1000, y + h - 18); c.drawRoundRect(rr, 24, 24, paint(hexc(WHITE))); c.drawRoundRect(rr, 24, 24, paint(hexc(col), 'stroke', 5))
    cy = y + (h - 18) / 2
    c.drawCircle(165, cy, 52, paint(hexc(col))); text(c, num, 165, cy + 20, 52 if len(num) < 4 else 40, hexc(WHITE), 'anton', 'center')
    text(c, ttl, 245, cy - 4, 46, hexc(INK), 'anton')
    if sub: text(c, sub, 245, cy + 40, 32, hexc(INK, 0.75), 'nbl')
    if icon: icon(c, 905, cy, t, t0)
    c.restore(); c.restore()

# ------------------------------------------------------------------ pages
def p1(c, t):
    title(c, 'CRANIAL NERVES', 330, 150, NAVY, 0.2, t)
    title(c, 'ALL 12 · ONE MAP', 440, 70, RED, 0.6, t)
    tcol = cue('01', 'sensory')
    for i, w in enumerate(WORDS12):
        tt = cue('01', w); k = back(prog(t, tt, tt + 0.35))
        if t < tt or k <= 1e-3:   # faint placeholder slots so the grid is there from frame one
            x = 110 + (i % 6) * 172; y = 650 + (i // 6) * 230
            rr = skia.Rect.MakeLTRB(x - 80, y - 80, x + 80, y + 110); c.drawRoundRect(rr, 22, 22, paint(hexc(NAVY, 0.25), 'stroke', 4))
            text(c, ROMAN[i], x, y + 30, 56, hexc(NAVY, 0.3), 'anton', 'center'); continue
        typ = w[0]; col = TYPE[typ]; lit = eout(prog(t, tcol + 0.25 * (0 if typ == 'S' else 1 if typ == 'M' else 2), tcol + 0.25 * (0 if typ == 'S' else 1 if typ == 'M' else 2) + 0.4))
        x = 110 + (i % 6) * 172; y = 650 + (i // 6) * 230
        c.save(); c.translate(x, y); c.scale(k, k)
        fill = hexc(col) if lit > 0.5 else hexc(WHITE)
        rr = skia.Rect.MakeLTRB(-80, -80, 80, 110); c.drawRoundRect(rr, 22, 22, paint(fill)); c.drawRoundRect(rr, 22, 22, paint(hexc(col), 'stroke', 5))
        text(c, ROMAN[i], 0, -30, 40, hexc(WHITE if lit > 0.5 else col), 'anton', 'center')
        text(c, w[0], 0, 52, 84, hexc(WHITE if lit > 0.5 else NAVY), 'anton', 'center')
        text(c, w[1:], 0, 92, 26, hexc(WHITE if lit > 0.5 else INK, 0.9), 'nbl', 'center')
        c.restore()
    for j, (lab, col, w0) in enumerate((('S = SENSORY', SC, 'sensory'), ('M = MOTOR', MC, 'motor'), ('B = BOTH', BC, 'both'))):
        tt = cue('01', w0); k = back(prog(t, tt, tt + 0.4))
        if k > 0: c.save(); c.translate(200 + j * 340, 1290); c.scale(k, k); R.pill(c, 0, 0, lab, 40, col, WHITE, 'anton', h=76); c.restore()

def _p1_stamp(c, t):
    ts = cue('01', '60 seconds')
    N.stamp(c, 540, 1115, back(prog(t, ts, ts + 0.45)), 'UNDER', '60 SEC', rot=-4)

def ic_smell(c, x, y, t, t0): nose(c, x, y)
def ic_eye(c, x, y, t, t0): eye(c, x, y, 1.1)
def ic_ear(c, x, y, t, t0): ear(c, x, y)
def ic_down_out(c, x, y, t, t0):
    m = ease(prog(t, t0 + 0.8, t0 + 1.6)); eye(c, x, y, 1.1, 22 * m, 12 * m)
def ic_down(c, x, y, t, t0):
    m = ease(prog(t, t0 + 0.4, t0 + 1.0)); eye(c, x, y, 1.1, 0, 14 * m)
def ic_out(c, x, y, t, t0):
    m = ease(prog(t, t0 + 0.4, t0 + 1.0)); eye(c, x, y, 1.1, 26 * m, 0)

def p2(c, t):
    minimap(c, 0, t, S0('02') - 0.2)
    row(c, t, 580, 'I', SC, 'SMELL', 'olfactory', cue('02', 'One'), ic_smell, 190)
    row(c, t, 790, 'II', SC, 'VISION', 'optic', cue('02', 'Two'), ic_eye, 190)
    row(c, t, 1000, 'VIII', SC, 'HEARING + BALANCE', 'vestibulocochlear', cue('02', 'eight'), ic_ear, 190)

def p3(c, t):
    minimap(c, 1, t, S0('03') - 0.2)
    row(c, t, 540, 'III', MC, 'MOST EYE MOVEMENT', 'damaged: eye down and out', cue('03', 'Three'), ic_down_out)
    row(c, t, 690, 'IV', MC, 'EYE DOWN + IN', 'trouble walking downstairs', cue('03', 'Four'), ic_down)
    row(c, t, 840, 'VI', MC, 'EYE OUT', 'lateral rectus', cue('03', 'Six'), ic_out)
    row(c, t, 990, 'XI', MC, 'SHRUG + TURN HEAD', 'trapezius, SCM', cue('03', 'Eleven'))
    row(c, t, 1140, 'XII', MC, 'TONGUE', 'points toward the weak side', cue('03', 'twelve'))

def p4(c, t):
    minimap(c, 2, t, S0('04') - 0.2)
    row(c, t, 550, 'V', BC, 'FACE FEELING + CHEWING', 'trigeminal', cue('04', 'Five'), None, 170)
    row(c, t, 730, 'VII', BC, 'FACE MOVES + TASTE', 'facial: front 2/3 of tongue', cue('04', 'Seven'), None, 170)
    row(c, t, 910, 'IX', BC, 'GAG (SENSING) + BACK OF TONGUE', 'glossopharyngeal', cue('04', 'Nine'), None, 170)
    row(c, t, 1090, 'X', BC, 'HEART, GUT, VOICE', 'vagus: uvula points AWAY', cue('04', 'ten'), None, 170)

def p5(c, t):
    k0 = eout(prog(t, S0('05') - 0.2, S0('05') + 0.3))
    if k0 <= 0: return
    c.saveLayerAlpha(None, int(255 * k0)); root(c); branches(c)
    lists = [['I  smell', 'II  vision', 'VIII  hearing'], ['III  eye (down+out)', 'IV  eye down', 'VI  eye out', 'XI  shrug', 'XII  tongue'],
             ['V  face + chew', 'VII  face + taste', 'IX  gag', 'X  vagus']]
    for i, (nm, sub, col, x) in enumerate(BR):
        for j, s_ in enumerate(lists[i]): text(c, s_, x, 570 + j * 46, 30, hexc(INK), 'nbl', 'center')
    c.restore()
    tm = cue('05', 'Thats the map')
    if t >= tm:
        kk = back(prog(t, tm, tm + 0.35))
        c.save(); c.translate(W / 2, 1000); c.scale(kk, kk); c.rotate(-4)
        c.drawRoundRect(skia.Rect.MakeLTRB(-320, -70, 320, 70), 20, 20, paint(hexc(YEL)))
        text(c, "THAT'S THE MAP", 0, 30, 84, hexc(NAVY), 'anton', 'center', spacing=2); c.restore()
    write(c, [('Deep dive on each nerve ', INK), ('next', RED)], 180, 1200, 46, cue('05', 'Follow'), t, 'nbl')

FN = {'p1': lambda c, t: (p1(c, t), _p1_stamp(c, t)), 'p2': p2, 'p3': p3, 'p4': p4, 'p5': p5}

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
        for ts in sys.argv[2:]: skia.Image.fromarray(frame(float(ts)), colorType=skia.kRGBA_8888_ColorType).save(f'e44_{ts}.png')
    elif sys.argv[1] == 'part':
        k, n = int(sys.argv[2]), int(sys.argv[3]); NF = int(DUR * FPS)
        render_range(NF * k // n, NF * (k + 1) // n, f'e44_part{k}.mp4')
    else: print('DUR', DUR)
