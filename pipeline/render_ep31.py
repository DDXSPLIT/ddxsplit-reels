"""DDx Split ep31 - How diabetes works (type 1 vs type 2). First 'How X works' reel, with Dex."""
import os, sys, json, math, subprocess, random, skia
import render_ep27 as B
N, M, R, O = B.N, B.M, B.R, B.O
from render_light import hexc, clamp, prog, ease, eout, back, lerp, paint, text, font
from mascot import dex, bubble

W, H, FPS = 1080, 1920, 30
D = json.load(open(os.environ.get('EP31_TIMING', 'timing_ep31.json')))
M.WORDS = D['words']; M.SECS = {s['sec']: s for s in D['secs']}; M.CHUNKS = M.make_chunks()
M.KEY.update({'diabetes.': R.CAP_YEL, 'insulin': R.CAP_YEL, 'key.': R.CAP_YEL, 'keys.': R.CAP_YEL, 'locks': '#9CC3FF', 'resistance.': '#9CC3FF',
              'immune': '#FF8A7A', 'destroys': '#FF8A7A', 'c-peptide.': R.CAP_YEL, 'sugar': '#FFD98A'})
cue, S0, S1 = M.cue, M.S0, M.S1
T_END = S1('04') + 0.3; DUR = round(T_END + 1.2, 2)
OUTRO_T = None
if O.enabled(): OUTRO_T, DUR = O.timing(S1('04')); T_END = min(T_END, OUTRO_T)
M.T_END = N.T_END = T_END; M.DUR = N.DUR = DUR
NAVY, RED, INK, YEL = N.NAVY, N.RED, N.INK, N.YEL
T1, T2, GOLD, SUG, IMM, OUT, WHITE = '#C8322B', '#2E6FB7', '#E3A21A', '#F2B705', '#7B4BC4', '#2B2B33', '#FFFFFF'
write, rrect, popat = N.write, B.rrect, B.popat
PAGES = [('p1', 0.0, S0('02') - 0.3), ('p2', S0('02') - 0.3, S0('03') - 0.3), ('p3', S0('03') - 0.3, S0('04') - 0.3), ('p4', S0('04') - 0.3, DUR + 1)]
XF = 0.35
PHOTO = (98, 548, 438, 448)   # inner photo rect for the sandbox overlay (hook)

# ------------------------------------------------------------------ props
def key(c, x, y, s=1.0, rot=0, col=GOLD, k=1.0):
    if k <= 0: return
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(s * k, s * k)
    c.drawCircle(-38, 0, 26, paint(hexc(col))); c.drawCircle(-38, 0, 11, paint(hexc('#FFF4D6')))
    c.drawRect(skia.Rect.MakeLTRB(-14, -8, 52, 8), paint(hexc(col)))
    c.drawRect(skia.Rect.MakeLTRB(30, 6, 40, 22), paint(hexc(col))); c.drawRect(skia.Rect.MakeLTRB(44, 6, 52, 18), paint(hexc(col)))
    c.restore()

def lock(c, x, y, s=1.0, open_=0.0, broken=False, k=1.0):
    if k <= 0: return
    c.save(); c.translate(x, y); c.scale(s * k, s * k)
    sh = paint(hexc('#5A5F6B'), 'stroke', 12)
    p = skia.Path(); p.moveTo(-22, 0); p.lineTo(-22, -26 - open_ * 18); p.arcTo(skia.Rect.MakeLTRB(-22, -66 - open_ * 18, 22, -22 - open_ * 18), 180, 180, False); p.lineTo(22, -26 - open_ * 18 + (0 if open_ < 0.5 else 0))
    c.drawPath(p, sh)
    body = '#8C6239' if broken else ('#3E9B5C' if open_ > 0.5 else '#6B7280')
    c.drawRoundRect(skia.Rect.MakeLTRB(-38, -6, 38, 56), 10, 10, paint(hexc(body)))
    c.drawCircle(0, 18, 8, paint(hexc('#1E2330'))); c.drawRect(skia.Rect.MakeLTRB(-3, 18, 3, 38), paint(hexc('#1E2330')))
    if broken:
        for (a, b) in (((-30, 0), (30, 52)), ((30, 0), (-30, 52))):
            c.drawLine(a[0], a[1], b[0], b[1], paint(hexc(T1), 'stroke', 8))
        for i in range(6):
            rx, ry = -30 + (i * 13) % 60, 4 + (i * 17) % 46
            c.drawCircle(rx, ry, 5, paint(hexc('#B5542C', 0.8)))
    c.restore()

def sugar(c, x, y, r=13, a=1.0):
    p = skia.Path()
    for i in range(6):
        ang = math.pi / 3 * i + math.pi / 6
        (p.moveTo if i == 0 else p.lineTo)(x + r * math.cos(ang), y + r * math.sin(ang))
    p.close(); c.drawPath(p, paint(hexc(SUG, a))); c.drawPath(p, paint(hexc('#B07F00', a), 'stroke', 3))

def immune(c, x, y, r=34, t=0, k=1.0):
    if k <= 0: return
    c.save(); c.translate(x, y); c.scale(k, k); c.rotate(t * 40)
    for i in range(10):
        a = math.pi * 2 * i / 10
        c.drawLine(r * 0.8 * math.cos(a), r * 0.8 * math.sin(a), (r + 14) * math.cos(a), (r + 14) * math.sin(a), paint(hexc(IMM), 'stroke', 6))
    c.drawCircle(0, 0, r, paint(hexc(IMM))); c.drawCircle(0, 0, r * 0.45, paint(hexc('#4B2A86')))
    c.restore()

# ------------------------------------------------------------------ pages
def p1(c, t):
    text(c, 'DIABETES', W / 2 + 5, 335, 196, hexc('#000000', 0.10), 'anton', 'center')
    text(c, 'DIABETES', W / 2, 330, 196, hexc(NAVY), 'anton', 'center')
    f = font('anton', 84); parts = [('TYPE 1', T1), ('  vs  ', INK), ('TYPE 2', T2)]
    tot = sum(f.measureText(s) for s, _ in parts); x = W / 2 - tot / 2
    for s, col in parts: text(c, s, x, 445, 84, hexc(col), 'anton'); x += f.measureText(s)
    x, y, w, h = PHOTO
    rrect(c, x - 8, y - 8, x + w + 8, y + h + 8, 30, WHITE, T1, 7)
    c.drawRect(skia.Rect.MakeLTRB(x, y, x + w, y + h), paint(hexc('#E9E1D6')))
    text(c, 'Mr Hyde, public domain', x + w / 2, y + h + 42, 20, hexc('#55505A'), 'nb', 'center')
    rrect(c, 560, y - 8, 990, y + h + 8, 30, WHITE, NAVY, 7)
    c.save(); c.translate(775, 720); c.rotate(6 * math.sin(t * 3)); text(c, '?', 0, 70, 220, hexc(NAVY), 'anton', 'center'); c.restore()
    text(c, 'THE TEST', 775, 930, 50, hexc(NAVY), 'anton', 'center')
    ts = cue('01', 'Stay to the end'); kb = 1.0 + 0.08 * math.sin(math.pi * clamp(prog(t, ts, ts + 0.5)))
    c.save(); c.translate(430, 1120); c.scale(kb, kb); c.rotate(-3)
    rrect(c, -330, -48, 330, 48, 18, YEL); text(c, 'THE TEST THAT SPLITS THEM: AT THE END', 0, 15, 38, hexc(NAVY), 'anton', 'center'); c.restore()
    to = cue('01', 'opposite reasons')
    dex(c, 900, 1210, 0.85, t, 'shock' if t > to else 'happy')

def p2(c, t):
    t0 = S0('02')
    write(c, [('HOW SUGAR ', NAVY), ('GETS IN', GOLD)], 130, 330, 70, t0, t, 'anton')
    tk, tu, tn, tp = cue('02', 'Insulin is the key'), cue('02', 'It unlocks'), cue('02', 'No key'), cue('02', 'piles up')
    popat(c, 300, 440, back(prog(t, tk, tk + 0.4)), lambda: R.pill(c, 0, 0, 'INSULIN = KEY', 46, GOLD, WHITE, 'anton', h=80))
    # the cell
    cx, cy, r = 640, 760, 230
    kc = eout(prog(t, t0, t0 + 0.4))
    c.saveLayerAlpha(None, int(255 * kc))
    c.drawCircle(cx, cy, r, paint(hexc('#FCE9E4'))); c.drawCircle(cx, cy, r, paint(hexc('#C77B6E'), 'stroke', 12))
    c.drawCircle(cx + 40, cy + 20, 60, paint(hexc('#E7B3A8')))
    text(c, 'CELL', cx + 40, cy + 120, 44, hexc('#9A4A3E'), 'anton', 'center')
    c.restore()
    lx, ly = cx - r, cy - 30
    op = eout(prog(t, tu, tu + 0.5)) * (1 - eout(prog(t, tn, tn + 0.3)))
    lock(c, lx, ly, 1.0, op, False, kc)
    # key flies to the lock, then fades on "No key"
    kk = eout(prog(t, tk, tk + 0.8)); gone = eout(prog(t, tn, tn + 0.4))
    if kk > 0 and gone < 1:
        key(c, lerp(110, lx - 90, kk), lerp(560, ly + 26, kk), 1.1, 0, GOLD, 1 - gone)
    if gone > 0:
        c.save(); c.translate(lx - 90, ly + 26); k = back(prog(t, tn, tn + 0.4))
        c.scale(k, k); c.drawLine(-50, -40, 50, 40, paint(hexc(T1), 'stroke', 12)); c.drawLine(-50, 40, 50, -40, paint(hexc(T1), 'stroke', 12)); c.restore()
    # sugar flows in while open; piles up in the blood once the key is gone
    rnd = random.Random(7)
    pts = [(rnd.random(), rnd.random()) for _ in range(26)]
    for i, (u, v) in enumerate(pts):
        if op > 0.3:
            ph = ((t - tu) * 0.6 + u) % 1.0
            sugar(c, lerp(90, cx - 40, ph), ly + 26 + (v - 0.5) * 120 * (1 - ph), 12, clamp(op))
    kb = eout(prog(t, tn, tn + 0.4))
    if kb > 0:
        c.saveLayerAlpha(None, int(255 * kb))
        rrect(c, 90, 1060, 990, 1300, 30, '#FBE3E1', T1, 6)
        text(c, 'BLOOD', 140, 1110, 44, hexc(T1), 'anton')
        n = int(40 * eout(prog(t, tn + 0.2, tp + 0.8)))
        for i in range(n):
            sugar(c, 150 + (i % 14) * 60, 1270 - (i // 14) * 42 - (i % 2) * 8, 15)
        c.restore()
    if t > tp: popat(c, 690, 1110, back(prog(t, tp, tp + 0.4)), lambda: R.pill(c, 0, 0, 'SUGAR STUCK IN BLOOD', 40, T1, WHITE, 'anton', h=72))
    dex(c, 930, 470, 0.62, t, 'shock' if t > tn else 'happy')

def p3(c, t):
    t0 = S0('03')
    write(c, [('TYPE 1', T1), (' vs ', NAVY), ('TYPE 2', T2)], 130, 330, 76, t0, t, 'anton')
    c.drawLine(W / 2, 400, W / 2, 1320, paint(hexc(OUT, 0.18), 'stroke', 4))
    ti, tn = cue('03', 'immune system destroys'), cue('03', 'no keys')
    t2, tl, tr = cue('03', 'In type 2'), cue('03', 'locks stop working'), cue('03', 'insulin resistance')
    popat(c, 290, 450, back(prog(t, t0, t0 + 0.4)), lambda: R.pill(c, 0, 0, 'TYPE 1', 46, T1, WHITE, 'anton', h=80))
    # beta cell full of keys, attacked
    bx, by = 290, 690
    dead = eout(prog(t, ti + 0.6, tn))
    c.drawCircle(bx, by, 120, paint(hexc('#FFF1C9', 1 - 0.6 * dead))); c.drawCircle(bx, by, 120, paint(hexc('#C9A23A', 1 - 0.5 * dead), 'stroke', 8))
    for i in range(5):
        a = math.pi * 2 * i / 5
        key(c, bx + 58 * math.cos(a), by + 58 * math.sin(a), 0.55, a, GOLD, 1 - dead)
    text(c, 'beta cell', bx, by + 165, 32, hexc(INK, 0.8), 'nbl', 'center')
    ka = eout(prog(t, ti, ti + 0.7))
    for i in range(4):
        a = math.pi * 2 * i / 4 + 0.6
        d = lerp(260, 140, ka)
        immune(c, bx + d * math.cos(a), by + d * math.sin(a), 30, t, ka)
    if dead > 0.5:
        for (a, b) in (((bx - 70, by - 70), (bx + 70, by + 70)), ((bx + 70, by - 70), (bx - 70, by + 70))):
            c.drawLine(a[0], a[1], b[0], b[1], paint(hexc(T1, dead), 'stroke', 10))
    popat(c, 290, 960, back(prog(t, tn, tn + 0.4)), lambda: R.pill(c, 0, 0, 'NO KEYS', 52, T1, WHITE, 'anton', h=88))
    k = eout(prog(t, ti, ti + 0.4))
    if k > 0: text(c, 'autoimmune', 290, 1050, 34, hexc(T1, k), 'nbl', 'center')
    # type 2: key present, lock broken
    popat(c, 790, 450, back(prog(t, t2, t2 + 0.4)), lambda: R.pill(c, 0, 0, 'TYPE 2', 46, T2, WHITE, 'anton', h=80))
    k2 = eout(prog(t, t2, t2 + 0.4))
    if k2 > 0:
        c.saveLayerAlpha(None, int(255 * k2))
        c.drawCircle(790, 690, 120, paint(hexc('#FCE9E4'))); c.drawCircle(790, 690, 120, paint(hexc('#C77B6E'), 'stroke', 8))
        c.restore()
        lock(c, 790, 660, 1.1, 0, t > tl, k2)
        wig = 6 * math.sin(t * 18) if t > tl else 0
        key(c, 790 - 120 + wig, 690, 0.9, 0, GOLD, k2)
    popat(c, 790, 960, back(prog(t, tl, tl + 0.4)), lambda: R.pill(c, 0, 0, 'LOCKS BROKEN', 52, T2, WHITE, 'anton', h=88))
    k = eout(prog(t, tr, tr + 0.4))
    if k > 0: text(c, 'insulin resistance', 790, 1050, 34, hexc(T2, k), 'nbl', 'center')
    kk = eout(prog(t, tr + 0.3, tr + 0.7))
    if kk > 0:
        c.saveLayerAlpha(None, int(255 * kk))
        for x, l1, l2, col in ((290, 'kids, thin', 'insulin: none', T1), (790, 'adults, obesity', 'insulin: high early', T2)):
            text(c, l1, x, 1140, 32, hexc(INK, 0.8), 'nbl', 'center'); text(c, l2, x, 1185, 32, hexc(col), 'nbl', 'center')
        c.restore()
    dex(c, W / 2, 1250, 0.55, t, 'think')

def p4(c, t):
    t0 = S0('04')
    rc = cue('04', 'read the caption')
    popat(c, W / 2, 300, back(prog(t, t0, t0 + 0.4)), lambda: (rrect(c, -300, -40, 300, 40, 14, YEL), text(c, 'TREATMENT: READ THE CAPTION', 0, 15, 42, hexc(NAVY), 'anton', 'center')), rot=-2)
    tt = cue('04', 'The test is')
    write(c, [('THE TEST: ', NAVY), ('C-PEPTIDE', '#3E9B5C')], 130, 440, 76, tt, t, 'anton')
    tm = cue('04', 'made along with insulin')
    k = eout(prog(t, tm, tm + 0.5)); sp = eout(prog(t, tm + 0.5, tm + 1.1))
    if k > 0:
        c.saveLayerAlpha(None, int(255 * k))
        text(c, 'proinsulin', 160, 545, 32, hexc(INK, 0.75), 'nbl')
        key(c, 260 - 30 * sp, 610, 0.9, 0, GOLD)
        rrect(c, 360 + 40 * sp, 590, 560 + 40 * sp, 632, 16, '#3E9B5C')
        text(c, 'C-peptide', 460 + 40 * sp, 620, 26, hexc(WHITE), 'anton', 'center')
        if sp > 0.6: text(c, '1 insulin = 1 C-peptide', 160, 700, 32, hexc(INK), 'nbl')
        c.restore()
    base = 1150
    for x, lab, h, col, ph in ((300, 'TYPE 1', 70, T1, 'low in type 1'), (700, 'TYPE 2', 300, T2, 'normal or high')):
        tb = cue('04', ph); kb = eout(prog(t, tb, tb + 0.6))
        if kb <= 0: continue
        c.drawRoundRect(skia.Rect.MakeLTRB(x - 80, base - h * kb, x + 80, base), 14, 14, paint(hexc(col)))
        text(c, lab, x, base + 50, 44, hexc(col), 'anton', 'center')
        if kb > 0.9: text(c, 'LOW' if h < 100 else 'NORMAL / HIGH', x, base - h - 20, 40, hexc(col), 'anton', 'center')
    c.drawLine(160, base, 900, base, paint(hexc(OUT, 0.5), 'stroke', 4))
    tl1 = cue('04', 'low in type 1')
    dex(c, 930, 600, 0.6, t, 'wink' if t > cue('04', 'normal or high') + 0.6 else 'happy', point=200 if t > tl1 else None)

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
        for ts in sys.argv[2:]: skia.Image.fromarray(frame(float(ts)), colorType=skia.kRGBA_8888_ColorType).save(f'e31_{ts}.png')
    elif sys.argv[1] == 'part':
        k, n = int(sys.argv[2]), int(sys.argv[3]); NF = int(DUR * FPS)
        render_range(NF * k // n, NF * (k + 1) // n, f'e31_part{k}.mp4')
    elif sys.argv[1] == 'slots':
        x, y, w, h = PHOTO; print('SLOT ins', x, y, w, h, 0.0, round(S0('02') - 0.3, 3))
    else: print('DUR', DUR, 'OUTRO', OUTRO_T if OUTRO_T is not None else '')
