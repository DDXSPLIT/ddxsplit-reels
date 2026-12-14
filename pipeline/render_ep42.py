"""DDx Split ep42 - name this cough: the cough map, opening on a real whooping-cough recording."""
import os, sys, json, math, subprocess, skia
import render_ep7 as E7
E6, E5, E3, E2, N, M, R = E7.E6, E7.E5, E7.E3, E7.E2, E7.N, E7.M, E7.R
from render_light import hexc, clamp, prog, ease, eout, back, lerp, paint, text
import outro as O

W, H, FPS = 1080, 1920, 30
D = json.load(open(os.environ.get('EP42_TIMING', 'timing_ep42_voice.json')))
M.WORDS = D['words']; M.SECS = {s['sec']: s for s in D['secs']}; M.CHUNKS = M.make_chunks()
M.KEY.update({'cough.': R.CAP_YEL, 'barking': R.CAP_YEL, 'seal,': R.CAP_YEL, 'croup.': R.CAP_YEL, 'steeple': R.CAP_YEL, 'dry': R.CAP_YEL,
              'inhibitor:': R.CAP_YEL, 'wet': R.CAP_YEL, 'bronchiectasis.': R.CAP_YEL, 'whoop': R.CAP_YEL, 'pertussis.': R.CAP_YEL, 'vaccine': '#8FE3A8'})
cue, S0, S1 = M.cue, M.S0, M.S1
CL = {c['k']: c for c in D['clips']}
T_END = S1('04') + 0.3; DUR = round(T_END + 1.2, 2)
OUTRO_T = None
if O.enabled(): OUTRO_T, DUR = O.timing(S1('04')); T_END = min(T_END, OUTRO_T)
M.T_END = N.T_END = T_END; M.DUR = N.DUR = DUR
NAVY, RED, INK, YEL = N.NAVY, N.RED, N.INK, N.YEL
OUT = '#2B2B33'; WHITE = '#FFFFFF'; BLUE = '#2E6FB7'; PUR = '#7B4BC4'; GRN = '#3E9B5C'; BRN = '#9A6A2F'
write = N.write
PAGES = [('p1', 0.0, S0('02') - 0.3), ('p2', S0('02') - 0.3, S0('03') - 0.3), ('p3', S0('03') - 0.3, S0('04') - 0.3), ('p4', S0('04') - 0.3, DUR + 1)]
XF = 0.35
ENV = json.load(open('env_ep42.json'))

def rrect(c, l, t_, r, b, rad, fill, stroke=None, sw=5):
    rc = skia.Rect.MakeLTRB(l, t_, r, b)
    c.drawRoundRect(rc, rad, rad, paint(hexc(fill) if isinstance(fill, str) else fill))
    if stroke: c.drawRoundRect(rc, rad, rad, paint(hexc(stroke), 'stroke', sw))

def popat(c, x, y, k, fn, rot=0):
    if k <= 0: return
    c.save(); c.translate(x, y); c.scale(k, k)
    if rot: c.rotate(rot)
    fn(); c.restore()

def pulse_at(t, tp):
    return 1 + 0.05 * math.sin(max(0, t - tp) * 6) * eout(prog(t, tp, tp + 0.2)) * (1 - eout(prog(t, tp + 0.5, tp + 0.8)))

def speaker(c, x, y, s, t, col=WHITE):
    p = skia.Path(); p.moveTo(x - 30 * s, y - 14 * s); p.lineTo(x - 12 * s, y - 14 * s); p.lineTo(x + 8 * s, y - 32 * s)
    p.lineTo(x + 8 * s, y + 32 * s); p.lineTo(x - 12 * s, y + 14 * s); p.lineTo(x - 30 * s, y + 14 * s); p.close(); c.drawPath(p, paint(hexc(col)))
    for k in range(3):
        a = 0.35 + 0.65 * (0.5 + 0.5 * math.sin(t * 8 - k))
        arc = skia.Path(); r = (22 + k * 16) * s
        arc.addArc(skia.Rect.MakeLTRB(x + 8 * s - r, y - r, x + 8 * s + r, y + r), -45, 90); c.drawPath(arc, paint(hexc(col, a), 'stroke', 5 * s))

def trace(c, t, key, x0, y, w, h, lit_col='#7CF29A', always_lit=False):
    env = ENV[key]; cl = CL[key]; n = len(env); bw = w / n
    play = 1.0 if always_lit else clamp((t - cl['t0']) / cl['d'])
    playing = cl['t0'] <= t < cl['t0'] + cl['d']
    rrect(c, x0 - 20, y - h - 26, x0 + w + 20, y + h + 26, 24, '#0F1B3D')
    c.drawLine(x0, y, x0 + w, y, paint(hexc('#3A5299'), 'stroke', 2))
    for i, e in enumerate(env):
        hh = max(2, (e ** 0.6) * h)
        c.drawRect(skia.Rect.MakeLTRB(x0 + i * bw + 0.5, y - hh, x0 + (i + 1) * bw - 0.5, y + hh), paint(hexc(lit_col if i / n <= play else '#3A5299')))
    if playing:
        px = x0 + play * w; c.drawLine(px, y - h - 10, px, y + h + 10, paint(hexc(YEL), 'stroke', 5))
    return playing

def listen_badge(c, x, y, t, on):
    if not on: return
    s = 1 + 0.06 * math.sin(t * 10)
    c.save(); c.translate(x, y); c.scale(s, s)
    rrect(c, -120, -36, 120, 36, 36, YEL); speaker(c, -70, 0, 0.6, t, NAVY)
    text(c, 'LISTEN', 22, 17, 44, hexc(NAVY), 'anton', 'center'); c.restore()

STEPS = [('1', 'BARK'), ('2', 'DRY / WET'), ('3', '???')]
def minimap(c, active, t, t0):
    k = eout(prog(t, t0, t0 + 0.4))
    if k <= 0: return
    c.saveLayerAlpha(None, int(255 * k))
    for i, (n, lab) in enumerate(STEPS):
        if i == 2 and active == 2 and t >= cue('04', 'pertussis'): lab = 'PERTUSSIS'
        x = 220 + i * 320; on = i == active; done = i < active
        if i: c.drawLine(x - 320 + 130, 222, x - 130, 222, paint(hexc(OUT, 0.35), 'stroke', 4))
        rrect(c, x - 130, 186, x + 130, 258, 18, NAVY if on else ('#E4E8F2' if done else '#FFFFFF'), NAVY, 4)
        text(c, n + '  ' + lab, x, 236, 34, hexc(WHITE if on else NAVY, 1 if on or done else 0.45), 'anton', 'center')
    c.restore()

def p1(c, t):
    rrect(c, 90, 150, 990, 300, 30, RED)
    text(c, 'NAME THIS COUGH', 490, 252, 92, hexc(WHITE), 'anton', 'center'); speaker(c, 920, 225, 1.1, t)
    playing = trace(c, t, 'hook', 140, 470, 800, 95)
    if playing or t < 0.2:
        s = 1 + 0.05 * math.sin(t * 9)
        c.save(); c.translate(W / 2, 640); c.scale(s, s)
        rrect(c, -170, -40, 170, 40, 40, YEL); text(c, 'SOUND ON', 0, 20, 52, hexc(NAVY), 'anton', 'center'); c.restore()
    else:
        c.save(); c.translate(W / 2, 650); c.rotate(-2)
        rrect(c, -380, -48, 380, 48, 16, YEL); text(c, 'ON EVERY STEP 1 EXAM', 0, 20, 62, hexc(NAVY), 'anton', 'center'); c.restore()
    rows = [('1', 'BARKING', 'like a seal'), ('2', 'DRY OR WET', 'what each one means'), ('3', '???', 'the one you just heard')]
    tw0 = cue('01', 'Watch')
    for i, (n, big, sub) in enumerate(rows):
        y = 750 + i * 150; p = pulse_at(t, tw0 + 0.35 * i)
        c.save(); c.translate(W / 2, y + 60); c.scale(p, p); c.translate(-W / 2, -(y + 60))
        rrect(c, 130, y, 950, y + 120, 24, WHITE, NAVY, 5)
        c.drawCircle(205, y + 60, 40, paint(hexc(NAVY))); text(c, n, 205, y + 82, 56, hexc(WHITE), 'anton', 'center')
        text(c, big, 275, y + 62, 52, hexc(NAVY), 'anton'); text(c, sub, 275, y + 104, 32, hexc(INK, 0.75), 'nbl')
        c.restore()
    y = 1210; sk = pulse_at(t, cue('01', 'name every'))
    c.save(); c.translate(W / 2, y + 55); c.scale(sk, sk); c.translate(-W / 2, -(y + 55))
    rrect(c, 130, y, 950, y + 110, 24, NAVY, YEL, 7)
    text(c, 'THE ANSWER: AT THE END', W / 2, y + 72, 54, hexc(YEL), 'anton', 'center'); c.restore()

def steeple(c, x, y, k):
    """neck X-ray cartoon: the trachea narrows to a point below the vocal cords"""
    if k <= 0: return
    c.save(); c.saveLayerAlpha(None, int(255 * k))
    rrect(c, x - 170, y - 20, x + 170, y + 330, 26, '#121216', NAVY, 6)
    nar = ease(k)
    p = skia.Path()
    p.moveTo(x - 60, y + 310); p.lineTo(x - 60, y + 170); p.lineTo(x - 60 + 52 * nar, y + 40); p.lineTo(x + 60 - 52 * nar, y + 40)
    p.lineTo(x + 60, y + 170); p.lineTo(x + 60, y + 310); p.close()
    c.drawPath(p, paint(hexc('#E8E8E8', 0.35)))
    c.drawPath(p, paint(hexc('#E8E8E8', 0.8), 'stroke', 4))
    text(c, 'neck X-ray', x, y + 15 + 0, 24, hexc('#9AA4C0'), 'nbl', 'center')
    c.restore(); c.restore()

def p2(c, t):
    minimap(c, 0, t, S0('02') - 0.2)
    write(c, [('STEP 1: ', RED), ('THE BARK', NAVY)], 110, 370, 66, S0('02'), t, 'anton')
    tb = cue('02', 'barking')
    k = eout(prog(t, tb, tb + 0.4))
    if k > 0:
        c.save(); c.translate((1 - k) * 80, 0); c.saveLayerAlpha(None, int(255 * k))
        rrect(c, 90, 430, 990, 760, 28, WHITE, BLUE, 6)
        text(c, 'BARKING, LIKE A SEAL', 130, 510, 56, hexc(BLUE), 'anton')
        text(c, 'a toddler with a cold', 130, 560, 36, hexc(INK), 'nbl')
        on = trace(c, t, 'croup', 150, 680, 780, 44)
        listen_badge(c, 840, 560, t, on)
        c.restore(); c.restore()
    tc = cue('02', 'croup')
    def stamp():
        rrect(c, -190, -58, 190, 58, 24, NAVY, YEL, 7); text(c, 'CROUP', 0, 26, 84, hexc(YEL), 'anton', 'center')
    popat(c, 300, 870, back(prog(t, tc, tc + 0.45)), stamp, rot=-3)
    tp = cue('02', 'parainfluenza')
    popat(c, 300, 1010, back(prog(t, tp, tp + 0.4)), lambda: R.pill(c, 0, 0, 'PARAINFLUENZA', 42, PUR, WHITE, 'anton', h=74))
    ts = cue('02', 'steeple')
    steeple(c, 790, 830, eout(prog(t, ts - 0.4, ts + 0.6)))
    popat(c, 790, 1215, back(prog(t, ts, ts + 0.4)), lambda: R.pill(c, 0, 0, 'STEEPLE SIGN', 42, RED, WHITE, 'anton', h=74))

def cough_card(c, t, y, col, tag, clue, t_in, ans, t_ans, sub):
    k = eout(prog(t, t_in, t_in + 0.4))
    if k <= 0: return
    c.save(); c.translate((1 - k) * 80, 0); c.saveLayerAlpha(None, int(255 * k))
    rrect(c, 90, y, 990, y + 380, 28, WHITE, col, 6)
    rrect(c, 120, y + 30, 330, y + 110, 20, col); text(c, tag, 225, y + 92, 60, hexc(WHITE), 'anton', 'center')
    text(c, clue, 360, y + 84, 38, hexc(INK), 'nbl')
    ka = back(prog(t, t_ans, t_ans + 0.45))
    if ka > 0:
        c.save(); c.translate(W / 2, y + 220); c.scale(ka, ka); c.rotate(-1.5)
        rrect(c, -390, -62, 390, 62, 24, NAVY, YEL, 7); text(c, ans, 0, 26, 74, hexc(YEL), 'anton', 'center'); c.restore()
    if t >= t_ans + 0.3: text(c, sub, W / 2, y + 340, 36, hexc(INK, 0.85), 'nbl', 'center')
    c.restore(); c.restore()

def p3(c, t):
    minimap(c, 1, t, S0('03') - 0.2)
    write(c, [('STEP 2: ', RED), ('DRY OR WET?', NAVY)], 110, 370, 66, S0('03'), t, 'anton')
    cough_card(c, t, 420, BRN, 'DRY', 'after a new blood pressure pill', cue('03', 'dry'), 'ACE INHIBITOR', cue('03', 'ACE'), 'bradykinin builds up')
    cough_card(c, t, 840, GRN, 'WET', 'cups of sputum every day', cue('03', 'wet'), 'BRONCHIECTASIS', cue('03', 'bronchiectasis'), 'dilated, scarred airways')

def p4(c, t):
    minimap(c, 2, t, S0('04') - 0.2)
    write(c, [('THE COUGH ', NAVY), ('YOU HEARD', RED)], 110, 370, 66, S0('04'), t, 'anton')
    if t < CL['whoop']['t0'] - 0.05:
        trace(c, t, 'hook', 150, 520, 780, 70, always_lit=True)
    else:
        on = trace(c, t, 'whoop', 150, 520, 780, 70)
        listen_badge(c, 820, 420, t, on)
    write(c, [('coughing fits, then a ', INK), ('whoop', RED)], 250, 680, 44, cue('04', 'Coughing'), t, 'nbl')
    tp = cue('04', 'pertussis')
    def stamp():
        rrect(c, -330, -70, 330, 70, 28, NAVY, YEL, 8); text(c, 'PERTUSSIS', 0, 30, 104, hexc(YEL), 'anton', 'center')
    popat(c, W / 2, 820, back(prog(t, tp, tp + 0.45)), stamp, rot=-2)
    if t >= tp + 0.3: text(c, 'whooping cough · Bordetella pertussis', W / 2, 950, 36, hexc(INK), 'nbl', 'center')
    tt = cue('04', 'toxin')
    popat(c, W / 2, 1060, back(prog(t, tt, tt + 0.4)), lambda: R.pill(c, 0, 0, 'TOXIN RAISES cAMP', 48, PUR, WHITE, 'anton', h=82))
    tv = cue('04', 'vaccine')
    popat(c, W / 2, 1180, back(prog(t, tv, tv + 0.4)), lambda: R.pill(c, 0, 0, 'PREVENT IT: DTaP VACCINE', 48, GRN, WHITE, 'anton', h=82), rot=-1.5)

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
        for ts in sys.argv[2:]: skia.Image.fromarray(frame(float(ts)), colorType=skia.kRGBA_8888_ColorType).save(f'e42_{ts}.png')
    elif sys.argv[1] == 'part':
        k, n = int(sys.argv[2]), int(sys.argv[3]); NF = int(DUR * FPS)
        render_range(NF * k // n, NF * (k + 1) // n, f'e42_part{k}.mp4')
    else: print('DUR', DUR, 'OUTRO', OUTRO_T if OUTRO_T is not None else '')
