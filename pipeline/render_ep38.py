"""DDx Split ep38 - her urine turns black: alkaptonuria."""
import os, sys, json, math, subprocess, skia
import render_ep7 as E7
E6, E5, E3, E2, N, M, R = E7.E6, E7.E5, E7.E3, E7.E2, E7.N, E7.M, E7.R
from render_light import hexc, clamp, prog, ease, eout, back, lerp, paint, text
import outro as O

W, H, FPS = 1080, 1920, 30
D = json.load(open(os.environ.get('EP38_TIMING', 'timing_ep38_voice.json')))
M.WORDS = D['words']; M.SECS = {s['sec']: s for s in D['secs']}; M.CHUNKS = M.make_chunks()
M.KEY.update({'black': '#FFD84D', 'black.': '#FFD84D', 'favorite.': R.CAP_YEL, 'oxidase.': R.CAP_YEL, 'missing.': '#FF8A7A',
              'air,': R.CAP_YEL, 'cartilage.': R.CAP_YEL, 'ochronosis.': R.CAP_YEL, 'alkaptonuria.': R.CAP_YEL, 'alkaptonuria,': R.CAP_YEL})
cue, S0, S1 = M.cue, M.S0, M.S1
LAST = '05'
T_END = S1(LAST) + 0.3; DUR = round(T_END + 1.2, 2)
OUTRO_T = None
if O.enabled(): OUTRO_T, DUR = O.timing(S1(LAST)); T_END = min(T_END, OUTRO_T)
M.T_END = N.T_END = T_END; M.DUR = N.DUR = DUR
NAVY, RED, INK, YEL = N.NAVY, N.RED, N.INK, N.YEL
OUT = '#2B2B33'; WHITE = '#FFFFFF'; URINE = '#E8C547'; BLACK = '#17120E'; PUR = '#6B3FA0'
write = N.write
PAGES = [('p1', 0.0, S0('02') - 0.3), ('p2', S0('02') - 0.3, S0('03') - 0.3), ('p3', S0('03') - 0.3, S0('04') - 0.3),
         ('p4', S0('04') - 0.3, S0('05') - 0.3), ('p5', S0('05') - 0.3, DUR + 1)]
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

def arrow_down(c, x, y0, y1, col=OUT, a=0.55, w=6):
    c.drawLine(x, y0, x, y1 - 8, paint(hexc(col, a), 'stroke', w))
    p = skia.Path(); p.moveTo(x - 16, y1 - 20); p.lineTo(x + 16, y1 - 20); p.lineTo(x, y1); p.close(); c.drawPath(p, paint(hexc(col, a)))

def pulse_at(t, tp):
    return 1 + 0.05 * math.sin(max(0, t - tp) * 6) * eout(prog(t, tp, tp + 0.2)) * (1 - eout(prog(t, tp + 0.5, tp + 0.8)))

# ------------------------------------------------------------------ slots filled in post with real Wikimedia photos
PH_HOOK = (190, 420, 700, 700)
PH_FACE = (100, 500, 540, 354)
PH_SPINE = (690, 500, 290, 357)
PH_ANS = (400, 1000, 280, 280)
def slot(c, r, col):
    x, y, w, h = r
    rrect(c, x - 8, y - 8, x + w + 8, y + h + 8, 18, WHITE, col, 6)
    c.drawRect(skia.Rect.MakeXYWH(x, y, w, h), paint(hexc('#E6E0D6')))

STEPS = [('1', 'PATHWAY'), ('2', 'THE BLOCK'), ('3', 'THE STAINS')]
def minimap(c, active, t, t0):
    k = eout(prog(t, t0, t0 + 0.4))
    if k <= 0: return
    c.saveLayerAlpha(None, int(255 * k))
    for i, (n, lab) in enumerate(STEPS):
        x = 220 + i * 320; on = i == active; done = i < active
        if i: c.drawLine(x - 320 + 130, 222, x - 130, 222, paint(hexc(OUT, 0.35), 'stroke', 4))
        rrect(c, x - 130, 186, x + 130, 258, 18, NAVY if on else ('#E4E8F2' if done else '#FFFFFF'), NAVY, 4)
        text(c, n + '  ' + lab, x, 236, 34, hexc(WHITE if on else NAVY, 1 if on or done else 0.45), 'anton', 'center')
    c.restore()

# ------------------------------------------------------------------ p1: the mystery
def p1(c, t):
    c.save(); c.translate(W / 2, 250); c.rotate(-1.5)
    rrect(c, -450, -85, 450, 85, 30, BLACK)
    text(c, 'HER URINE TURNS BLACK', 0, 34, 88, hexc(WHITE), 'anton', 'center'); c.restore()
    slot(c, PH_HOOK, BLACK)
    text(c, 'urine test: black = patient · white = normal', W / 2, PH_HOOK[1] + PH_HOOK[3] + 45, 28, hexc(INK, 0.65), 'nbl', 'center')
    text(c, 'Datta et al., Cases Journal 2008, CC BY 2.0', W / 2, PH_HOOK[1] + PH_HOOK[3] + 80, 20, hexc(INK, 0.5), 'nb', 'center')
    tf = cue('01', 'This is')
    popat(c, W / 2, 1270, back(prog(t, tf, tf + 0.4)), lambda: (rrect(c, -360, -48, 360, 48, 16, YEL), text(c, 'A STEP 1 FAVORITE', 0, 20, 62, hexc(NAVY), 'anton', 'center')), rot=-2)
    ts = cue('01', 'Stay'); sk = pulse_at(t, cue('01', 'see why'))
    k = eout(prog(t, ts, ts + 0.35))
    if k > 0:
        y = 1345
        c.save(); c.translate(W / 2, y + 45); c.scale(sk, sk); c.translate(-W / 2, -(y + 45)); c.saveLayerAlpha(None, int(255 * k))
        rrect(c, 170, y, 910, y + 90, 22, NAVY, YEL, 6)
        text(c, 'WHY? AT THE END', W / 2, y + 62, 52, hexc(YEL), 'anton', 'center'); c.restore(); c.restore()

# ------------------------------------------------------------------ the pathway chain (p2 builds it, p3 breaks it)
CH = [('PHENYLALANINE', '#2E6FB7'), ('TYROSINE', '#2E6FB7'), ('HOMOGENTISIC ACID', PUR), ('BROKEN DOWN', '#3E9B5C')]
def box(c, x, y, label, col, s=1.0, fill=WHITE, fg=None):
    w = max(380, 30 + 26 * len(label)) * s; h = 100 * s
    rrect(c, x - w / 2, y - h / 2, x + w / 2, y + h / 2, 24 * s, fill, col, 6 * s)
    text(c, label, x, y + 22 * s, 58 * s, hexc(fg or col), 'anton', 'center')

def chain(c, t, ys, x=W / 2, s=1.0, ks=(1, 1, 1, 1), ka=(1, 1, 1), enzyme_k=1.0, blocked=0.0, build=0.0):
    for i in range(3):
        if ka[i] <= 0: continue
        c.save(); c.saveLayerAlpha(None, int(255 * ka[i]))
        dead = i == 2 and blocked > 0
        arrow_down(c, x, ys[i] + 55 * s, ys[i + 1] - 55 * s, OUT, 0.55 * (1 - 0.6 * blocked) if dead else 0.55)
        c.restore(); c.restore()
    for i, (lab, col) in enumerate(CH):
        k = ks[i]
        if k <= 0: continue
        sc = s * (1 + 0.18 * build) if i == 2 else s
        fill = WHITE
        if i == 3 and blocked > 0: c.saveLayerAlpha(None, int(255 * (1 - 0.65 * blocked)))
        popat(c, x, ys[i], k, lambda: box(c, 0, 0, lab, col, sc, fill))
        if i == 3 and blocked > 0: c.restore()
    if enzyme_k > 0:
        ym = (ys[2] + ys[3]) / 2
        popat(c, x + 270 * s, ym, enzyme_k, lambda: R.pill(c, 0, 0, 'homogentisate oxidase', int(34 * s), '#3E9B5C', WHITE, 'nbl', h=int(64 * s)))
    if blocked > 0:
        ym = (ys[2] + ys[3]) / 2; r = 70 * s * back(clamp(blocked))
        pr = paint(hexc(RED), 'stroke', 22 * s)
        c.drawLine(x - r, ym - r, x + r, ym + r, pr); c.drawLine(x - r, ym + r, x + r, ym - r, pr)

def p2(c, t):
    minimap(c, 0, t, S0('02') - 0.2)
    write(c, [('STEP 1: ', RED), ('FOLLOW THE PATHWAY', NAVY)], 130, 370, 58, S0('02'), t, 'anton')
    ys = (520, 720, 920, 1180)
    t1, t2, t3, t4 = cue('02', 'Phenylalanine'), cue('02', 'tyrosine'), cue('02', 'homogentisic'), cue('02', 'Normally')
    te = cue('02', 'homogentisate')
    ks = tuple(back(prog(t, a, a + 0.4)) for a in (t1, t2, t3, t4))
    ka = tuple(eout(prog(t, a - 0.25, a)) for a in (t2, t3, t4))
    chain(c, t, ys, ks=ks, ka=ka, enzyme_k=back(prog(t, te, te + 0.4)))
    k = eout(prog(t, t2 + 0.3, t2 + 0.7))
    if k > 0:   # side note: the other classic block on the same pathway
        text(c, 'PKU blocks here', W / 2 + 60, (ys[0] + ys[1]) / 2 + 12, 30, hexc(INK, 0.5 * k), 'nbl')

# ------------------------------------------------------------------ p3: the block, and the air
def jar(c, x, y, dark):
    w, h = 230, 300
    col = skia.Color4f.FromColor(hexc(URINE)); b = skia.Color4f.FromColor(hexc(BLACK))
    mix = skia.Color4f(lerp(col.fR, b.fR, dark), lerp(col.fG, b.fG, dark), lerp(col.fB, b.fB, dark), 1.0).toColor()
    rrect(c, x - w / 2, y - h / 2 + 60, x + w / 2, y + h / 2, 30, mix)
    rrect(c, x - w / 2, y - h / 2, x + w / 2, y + h / 2, 30, hexc('#FFFFFF', 0.0), OUT, 7)
    c.drawRect(skia.Rect.MakeLTRB(x - w / 2 - 14, y - h / 2 - 26, x + w / 2 + 14, y - h / 2 + 4), paint(hexc(OUT)))

def p3(c, t):
    minimap(c, 1, t, S0('03') - 0.2)
    write(c, [('STEP 2: ', RED), ('THE BLOCK', NAVY)], 130, 370, 66, S0('03'), t, 'anton')
    ys = (470, 590, 710, 880)
    tm, tb = cue('03', 'missing'), cue('03', 'builds')
    chain(c, t, ys, x=W / 2 - 150, s=0.62, enzyme_k=1.0, blocked=clamp(prog(t, tm, tm + 0.4)), build=eout(prog(t, tb, tb + 0.6)))
    k = back(prog(t, tb, tb + 0.4))
    popat(c, W / 2 + 280, ys[2], k, lambda: R.pill(c, 0, 0, 'BUILDS UP', 40, PUR, WHITE, 'anton', h=70))
    ta = cue('03', 'air'); tk = cue('03', 'black')
    kj = eout(prog(t, tb + 0.3, tb + 0.7))
    if kj > 0:
        c.save(); c.saveLayerAlpha(None, int(255 * kj))
        jar(c, W / 2, 1160, ease(prog(t, ta, tk + 0.6)))
        text(c, 'HOMOGENTISIC ACID IN URINE', W / 2, 960, 40, hexc(NAVY), 'anton', 'center')
        c.restore(); c.restore()
    popat(c, W / 2 - 300, 1130, back(prog(t, ta, ta + 0.4)), lambda: R.pill(c, 0, 0, '+ AIR', 46, '#2E6FB7', WHITE, 'anton', h=78))
    popat(c, W / 2 + 300, 1190, back(prog(t, tk, tk + 0.4)), lambda: R.pill(c, 0, 0, 'BLACK', 46, BLACK, WHITE, 'anton', h=78), rot=-3)

# ------------------------------------------------------------------ p4: ochronosis (real photos)
def p4(c, t):
    minimap(c, 2, t, S0('04') - 0.2)
    write(c, [('STEP 3: ', RED), ('IT STAINS CARTILAGE', NAVY)], 130, 370, 58, S0('04'), t, 'anton')
    tf, ts = cue('04', 'Dark ears'), cue('04', 'calcified')
    for r, tt, lab, cr in ((PH_FACE, tf, 'dark pigment in the skin', 'Universidad CES, CC BY 3.0'),
                           (PH_SPINE, ts, 'calcified discs', 'G. Bagheri, CC BY-SA 3.0')):
        k = eout(prog(t, tt - 0.1, tt + 0.3))
        if k <= 0: continue
        c.save(); c.translate(0, (1 - k) * 60); c.saveLayerAlpha(None, int(255 * k))
        slot(c, r, BLACK)
        x, y, w, h = r
        text(c, lab, x + w / 2, y + h + 50, 32, hexc(INK), 'nbl', 'center')
        text(c, cr, x + w / 2, y + h + 85, 20, hexc(INK, 0.5), 'nb', 'center')
        c.restore(); c.restore()
    tw = cue('04', 'wear')
    popat(c, W / 2, 1070, back(prog(t, tw, tw + 0.4)), lambda: R.pill(c, 0, 0, 'EARLY ARTHRITIS', 48, RED, WHITE, 'anton', h=82))
    to = cue('04', "That's")
    def stamp():
        rrect(c, -330, -66, 330, 66, 26, BLACK, YEL, 7)
        text(c, 'OCHRONOSIS', 0, 26, 84, hexc(YEL), 'anton', 'center')
    popat(c, W / 2, 1220, back(prog(t, to, to + 0.45)), stamp, rot=-2)

# ------------------------------------------------------------------ p5: the answer
def p5(c, t):
    write(c, [('THE ', NAVY), ('ANSWER', RED)], 130, 370, 66, S0('05'), t, 'anton')
    for i, (w0, lab, col) in enumerate((('black', 'BLACK URINE', BLACK), ('dark', 'DARK CARTILAGE', PUR), ('early', 'EARLY ARTHRITIS', RED))):
        tt = cue('05', w0)
        popat(c, W / 2, 470 + i * 105, back(prog(t, tt, tt + 0.4)), lambda: R.pill(c, 0, 0, lab, 46, col, WHITE, 'anton', h=80))
    ta = cue('05', 'Think')
    def ans():
        rrect(c, -400, -78, 400, 78, 28, NAVY, YEL, 8)
        text(c, 'ALKAPTONURIA', 0, 32, 100, hexc(YEL), 'anton', 'center')
    popat(c, W / 2, 850, back(prog(t, ta, ta + 0.45)), ans, rot=-2)
    k = eout(prog(t, ta + 0.3, ta + 0.7))
    if k > 0:
        c.save(); c.saveLayerAlpha(None, int(255 * k))
        text(c, 'autosomal recessive · no homogentisate oxidase', W / 2, 975, 32, hexc(INK), 'nbl', 'center')
        slot(c, PH_ANS, BLACK)
        c.restore()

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
        for ts in sys.argv[2:]: skia.Image.fromarray(frame(float(ts)), colorType=skia.kRGBA_8888_ColorType).save(f'e38_{ts}.png')
    elif sys.argv[1] == 'part':
        k, n = int(sys.argv[2]), int(sys.argv[3]); NF = int(DUR * FPS)
        render_range(NF * k // n, NF * (k + 1) // n, f'e38_part{k}.mp4')
    else: print('DUR', DUR, 'OUTRO', OUTRO_T if OUTRO_T is not None else '')
