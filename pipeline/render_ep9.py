"""DDx Split ep9 - lead poisoning: hook on frame one, symptoms, smear, LEAD mnemonic payoff."""
import os, sys, json, math, random, subprocess, skia
import render_ep7 as E7
E6, E5, E3, E2, N, M, R = E7.E6, E7.E5, E7.E3, E7.E2, E7.N, E7.M, E7.R
from render_light import hexc, clamp, prog, ease, eout, back, lerp, paint, text

W, H, FPS = 1080, 1920, 30
D = json.load(open(os.environ.get('EP9_TIMING', 'timing_ep9.json')))
M.WORDS = D['words']; M.SECS = {s['sec']: s for s in D['secs']}; M.CHUNKS = M.make_chunks()
M.KEY.update({'lead': '#C9CED8', 'stippling': '#9CC3FF', 'basophilic': '#9CC3FF'})
cue, S0, S1 = M.cue, M.S0, M.S1
T_END = S1('04') + float(os.environ.get('END_GAP', '0.3')); DUR = round(T_END + float(os.environ.get('END_HOLD', '1.2')), 2)
M.T_END = N.T_END = T_END; M.DUR = N.DUR = DUR
NAVY, RED, INK, YEL = N.NAVY, N.RED, N.INK, N.YEL
PB = '#5A6170'; BL = '#24407A'
OUT = '#2B2B33'; OL = E2.OL
write, title, icon, chip, rbc, note = N.write, N.title, E2.icon, E3.chip, E5.rbc, E7.note
PAGES = [('p1', 0.0, S0('02') - 0.3), ('p2', S0('02') - 0.3, S0('03') - 0.3), ('p3', S0('03') - 0.3, S0('04') - 0.3), ('p4', S0('04') - 0.3, DUR + 1)]
XF = 0.35

# ------------------------------------------------------------------ icons
def ic_belly(c):
    c.drawRoundRect(skia.Rect.MakeLTRB(-50, -60, 50, 60), 40, 40, paint(hexc(N.SKIN))); c.drawRoundRect(skia.Rect.MakeLTRB(-50, -60, 50, 60), 40, 40, OL())
    c.drawCircle(0, 10, 5, paint(hexc(OUT)))
    b = skia.Path(); b.moveTo(-8, -40); b.lineTo(14, -12); b.lineTo(0, -10); b.lineTo(16, 24); b.lineTo(-12, -6); b.lineTo(2, -8); b.close()
    c.save(); c.translate(26, 0); c.drawPath(b, paint(hexc(YEL))); c.drawPath(b, OL(3)); c.restore()
def ic_wristdrop(c):
    arm = skia.Path(); arm.moveTo(-90, -14); arm.lineTo(10, -14); arm.lineTo(10, 14); arm.lineTo(-90, 14); arm.close()
    c.drawPath(arm, paint(hexc(N.SKIN))); c.drawPath(arm, OL())
    c.save(); c.translate(10, 0); c.rotate(65)
    hand = skia.Path(); hand.addRoundRect(skia.Rect.MakeLTRB(-4, -20, 70, 20), 18, 18); c.drawPath(hand, paint(hexc(N.SKIN))); c.drawPath(hand, OL())
    for i in range(3): c.drawLine(40, -10 + i * 10, 66, -10 + i * 10, OL(2))
    c.restore()
    p = skia.Path(); p.addArc(skia.Rect.MakeLTRB(-20, -60, 60, 20), -60, 90); c.drawPath(p, paint(hexc(RED), 'stroke', 5))
def ic_paint(c):
    c.drawRoundRect(skia.Rect.MakeLTRB(-50, -40, 50, 60), 10, 10, paint(hexc('#C9CED8'))); c.drawRoundRect(skia.Rect.MakeLTRB(-50, -40, 50, 60), 10, 10, OL())
    c.drawOval(skia.Rect.MakeLTRB(-50, -52, 50, -28), paint(hexc('#F2E3A0'))); c.drawOval(skia.Rect.MakeLTRB(-50, -52, 50, -28), OL(4))
    d = skia.Path(); d.moveTo(-30, -36); d.cubicTo(-30, -10, -18, -10, -18, 6); d.cubicTo(-18, 14, -30, 14, -30, 6); d.close(); c.drawPath(d, paint(hexc('#F2E3A0')))
    text(c, 'Pb', 0, 30, 36, hexc(OUT), 'anton', 'center')
    for i in range(4): c.drawLine(-40 + i * 24, 60, -30 + i * 24, 72, OL(3))
def ic_pipe(c):
    c.drawRoundRect(skia.Rect.MakeLTRB(-70, -18, 40, 18), 6, 6, paint(hexc('#8C93A1'))); c.drawRoundRect(skia.Rect.MakeLTRB(-70, -18, 40, 18), 6, 6, OL())
    c.drawRoundRect(skia.Rect.MakeLTRB(22, -18, 58, 60), 6, 6, paint(hexc('#8C93A1'))); c.drawRoundRect(skia.Rect.MakeLTRB(22, -18, 58, 60), 6, 6, OL())
    for x in (-50, 10): c.drawRect(skia.Rect.MakeLTRB(x, -24, x + 12, 24), paint(hexc('#6E7584')))
    c.drawCircle(40, 74, 7, paint(hexc('#7CC4F2')))
def ic_battery(c):
    c.drawRoundRect(skia.Rect.MakeLTRB(-40, -60, 40, 60), 10, 10, paint(hexc('#3A3F4B'))); c.drawRoundRect(skia.Rect.MakeLTRB(-40, -60, 40, 60), 10, 10, OL())
    c.drawRect(skia.Rect.MakeLTRB(-14, -72, 14, -60), paint(hexc('#8C93A1')))
    c.drawRect(skia.Rect.MakeLTRB(-40, 10, 40, 60), paint(hexc('#E3B23C')))
    text(c, '+', 0, -16, 40, hexc('#FFFFFF'), 'anton', 'center')
def ic_book(c):
    for sx in (-1, 1):
        p = skia.Path(); p.moveTo(0, -40); p.lineTo(sx * 60, -50); p.lineTo(sx * 60, 40); p.lineTo(0, 50); p.close()
        c.drawPath(p, paint(hexc('#FFFFFF'))); c.drawPath(p, OL())
        for i in range(3): c.drawLine(sx * 10, -24 + i * 20, sx * 48, -30 + i * 20, paint(hexc('#9AA5B8'), 'stroke', 3))
    text(c, '?', 0, -56, 44, hexc(RED), 'anton', 'center')
def ic_headache(c):
    E3.face(c, sick=True)
    for a in (-0.5, 0, 0.5):
        c.drawLine(70 * math.sin(a), -70 * math.cos(a), 92 * math.sin(a), -92 * math.cos(a), paint(hexc(RED), 'stroke', 5))
def ic_stipple(c): E7.ic_stipple(c)

def smear(c, x, y, r, k):
    if k <= 0: return
    c.save(); c.translate(x, y); c.scale(k, k)
    c.drawCircle(0, 0, r + 10, paint(hexc('#2B2B33'))); c.drawCircle(0, 0, r, paint(hexc('#F4E9EC')))
    c.save(); c.clipPath(skia.Path.Circle(0, 0, r), doAntiAlias=True)
    rnd = random.Random(21); pts = []
    for _ in range(160):
        px, py = rnd.uniform(-r, r), rnd.uniform(-r, r)
        if all((px - qx) ** 2 + (py - qy) ** 2 > 46 ** 2 for qx, qy in pts): pts.append((px, py))
    for i, (px, py) in enumerate(pts):
        rr = rnd.uniform(16, 20); rbc(c, px, py, rr, pallor=0.55, pale=0.45)
        if i % 3 == 0:
            for j in range(14):
                a = rnd.uniform(0, 6.28); d = rnd.uniform(0, rr * 0.8)
                c.drawCircle(px + d * math.cos(a), py + d * math.sin(a), 2.6, paint(hexc(BL)))
    c.restore(); c.restore()

# ------------------------------------------------------------------ pages
def p1(c, t):
    # full frame from frame one
    text(c, 'LEAD', W / 2 + 4, 445, 210, hexc('#000000', 0.10), 'anton', 'center'); text(c, 'LEAD', W / 2, 440, 210, hexc(PB), 'anton', 'center')
    text(c, 'POISONING', W / 2, 560, 110, hexc(NAVY), 'anton', 'center')
    for x, fn, lab, s in ((200, ic_belly, 'belly pain', 1.0), (540, ic_wristdrop, 'wrist drop', 1.0), (880, ic_stipple, 'dots in RBCs', 0.95)):
        c.save(); c.translate(x, 780); c.scale(s, s); fn(c); c.restore()
        text(c, lab, x, 900, 38, hexc(INK), 'nbl', 'center')
    c.save(); c.translate(W / 2, 1010); c.scale(0.9, 0.9); E6.ic_lead(c); c.restore()
    ts = cue('01', 'Stay to the end')
    kk = back(prog(t, ts, ts + 0.4))
    if kk > 0:
        c.save(); c.translate(W / 2, 1210); c.scale(kk, kk); c.rotate(-3)
        c.drawRoundRect(skia.Rect.MakeLTRB(-370, -58, 370, 58), 20, 20, paint(hexc(YEL)))
        text(c, 'MNEMONIC AT THE END', 0, 22, 62, hexc(NAVY), 'anton', 'center'); c.restore()

def p2(c, t):
    title(c, 'WHERE IT COMES FROM', 330, 92, PB, S0('02') - 0.1, t)
    for i, (fn, lab, ph) in enumerate(((ic_paint, 'old paint', 'old paint'), (ic_pipe, 'pipes', 'pipes'), (ic_battery, 'batteries', 'batteries'))):
        x = 200 + i * 340; tt = cue('02', ph)
        icon(c, fn, x, 500, back(prog(t, tt, tt + 0.35)), 1.0)
        k = eout(prog(t, tt + 0.1, tt + 0.4))
        if k > 0: text(c, lab, x, 610, 38, hexc(INK, k), 'nbl', 'center')
    k = eout(prog(t, cue('02', 'Kids'), cue('02', 'Kids') + 0.4))
    if k > 0: c.drawLine(W / 2, 680, W / 2, 1260, paint(hexc(OUT, 0.18 * k), 'stroke', 4))
    tk, ta = cue('02', 'Kids'), cue('02', 'Adults')
    for x, lab, tt, col in ((280, 'KIDS', tk, '#2E6FB7'), (800, 'ADULTS', ta, '#B5542C')):
        kk = back(prog(t, tt, tt + 0.35))
        if kk > 0: c.save(); c.translate(x, 740); c.scale(kk, kk); R.pill(c, 0, 0, lab, 48, col, '#FFFFFF', 'anton', h=84); c.restore()
    for (x, fn, lab, ph, s) in ((180, ic_belly, 'belly pain', 'belly pain', 0.8), (180, ic_book, 'learning problems', 'learning problems', 0.8),
                                (700, ic_headache, 'headaches', 'headaches', 0.75), (700, ic_wristdrop, 'wrist/foot drop', 'wrist or foot drop', 0.75)):
        tt = cue('02', ph); y = 900 if lab in ('belly pain', 'headaches') else 1110
        icon(c, fn, x, y, back(prog(t, tt, tt + 0.35)), s)
        write(c, [(lab, INK)], x + 80, y + 14, 38 if len(lab) < 12 else 32, tt, t, 'nbl')

def p3(c, t):
    title(c, 'ON THE SMEAR', 330, 120, PB, S0('03') - 0.1, t)
    tb = cue('03', 'basophilic stippling')
    smear(c, 300, 620, 220, back(prog(t, tb - 0.3, tb + 0.2)))
    write(c, [('basophilic', BL)], 560, 580, 52, tb, t, 'nbl'); write(c, [('stippling', BL)], 560, 640, 52, tb + 0.2, t, 'nbl')
    write(c, [('in a ', INK), ('microcytic', RED), (' anemia', INK)], 560, 710, 38, cue('03', 'microcytic anemia'), t, 'nbl')
    tl = cue('03', 'Lead blocks heme synthesis')
    k = eout(prog(t, tl, tl + 0.4))
    if k > 0:
        c.saveLayerAlpha(None, int(255 * k))
        y = 960; steps = [('ALA', 120, 40), ('PBG', 330, 40), ('protoporphyrin', 610, 34), ('HEME', 940, 40)]
        hw = {lab: N.font('anton', sz).measureText(lab) / 2 for lab, _, sz in steps}
        for (lab, x, _), (lab2, x2, _) in zip(steps, steps[1:]):
            xa, xb_ = x + hw[lab] + 14, x2 - hw[lab2] - 14
            c.drawLine(xa, y - 12, xb_, y - 12, paint(hexc(OUT), 'stroke', 5))
            c.drawLine(xb_, y - 12, xb_ - 14, y - 24, paint(hexc(OUT), 'stroke', 5)); c.drawLine(xb_, y - 12, xb_ - 14, y, paint(hexc(OUT), 'stroke', 5))
        for lab, x, sz in steps: text(c, lab, x, y, sz, hexc(RED if lab == 'HEME' else NAVY), 'anton', 'center')
        for xb, nm in ((222, 'ALA dehydratase'), (800, 'ferrochelatase')):
            c.drawLine(xb - 18, y - 34, xb + 18, y + 10, paint(hexc(RED), 'stroke', 8)); c.drawLine(xb + 18, y - 34, xb - 18, y + 10, paint(hexc(RED), 'stroke', 8))
            text(c, nm, xb, y + 52, 26, hexc(RED), 'nbl', 'center')
        c.restore()
    tu = cue('03', 'build up')
    chip(c, 330, 1170, 'PROTOPORPHYRIN', 'HIGH', PB, tu, t, up=True)
    chip(c, 820, 1170, 'ALA', 'HIGH', PB, tu + 0.25, t, up=True)

LEADM = [('L', 'Lead lines', 'gums + long bones', 'lead lines'), ('E', 'Encephalopathy', '+ erythrocyte stippling', 'encephalopathy'),
         ('A', 'Abdominal colic', '+ anemia', 'abdominal colic'), ('D', 'Drops', 'wrist + foot drop', 'drops')]
def p4(c, t):
    title(c, 'THE MNEMONIC', 330, 120, RED, S0('04') - 0.1, t)
    y = 520
    for L, nm, sub, ph in LEADM:
        tt = cue('04', ph); kk = eout(prog(t, tt, tt + 0.3)); kL = eout(prog(t, S0('04'), S0('04') + 0.4))
        if kL > 0: text(c, L, 200, y + 40, 130, hexc(PB if kk > 0.5 else '#C9C1B0', kL), 'anton', 'center')
        if kk > 0: text(c, nm, 300, y + 12, 54, hexc(INK, kk), 'nbl'); text(c, sub, 300, y + 62, 34, hexc(INK, 0.65 * kk), 'nb')
        y += 160
    tc = cue('04', 'Treatments in the caption')
    kk = back(prog(t, tc, tc + 0.4))
    if kk > 0:
        c.save(); c.translate(W / 2, 1230); c.scale(kk, kk); c.rotate(-2)
        c.drawRoundRect(skia.Rect.MakeLTRB(-360, -58, 360, 58), 20, 20, paint(hexc(YEL)))
        text(c, 'TREATMENT: READ THE CAPTION', 0, 20, 50, hexc(NAVY), 'anton', 'center'); c.restore()
        R.arrow_up(c, W / 2, 1320, 46, hexc(RED, clamp(kk)), True)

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
        for ts in sys.argv[2:]: skia.Image.fromarray(frame(float(ts)), colorType=skia.kRGBA_8888_ColorType).save(f'e9_{ts}.png')
    elif sys.argv[1] == 'part':
        k, n = int(sys.argv[2]), int(sys.argv[3]); NF = int(DUR * FPS)
        render_range(NF * k // n, NF * (k + 1) // n, f'e9_part{k}.mp4')
    else: print('DUR', DUR)
