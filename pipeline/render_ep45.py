"""DDx Split ep45 - every heart murmur in under 60 seconds: anemia-map format with real heart sounds (systolic / diastolic / innocent)."""
import os, sys, json, math, subprocess, skia
import render_ep6 as E6x
E5, E3, E2, N, M, R = E6x.E5, E6x.E3, E6x.E2, E6x.N, E6x.M, E6x.R
from render_light import hexc, clamp, prog, ease, eout, back, lerp, paint, text
import render_ep42 as SND   # waveform trace, speaker and LISTEN badge (reads CL/ENV from this module, set below)

W, H, FPS = 1080, 1920, 30
D = json.load(open(os.environ.get('EP45_TIMING', 'timing_ep45_voice.json')))
M.WORDS = D['words']; M.SECS = {s['sec']: s for s in D['secs']}; M.CHUNKS = M.make_chunks()
SY, DI, IN_ = '#C8322B', '#2E6FB7', '#3E9B5C'
M.KEY.update({'systolic,': '#FF8A7A', 'systolic.': '#FF8A7A', 'diastolic?': '#9CC3FF', 'diastolic': '#9CC3FF', 'diastolic,': '#9CC3FF',
              'innocent.': '#8FE3A8', 'harmless:': '#8FE3A8', 'stills': '#8FE3A8', "still's": '#8FE3A8', 'map.': R.CAP_YEL, 'holosystolic.': R.CAP_YEL,
              'crescendo-decrescendo,': R.CAP_YEL, 'snap,': R.CAP_YEL, 'rumble.': R.CAP_YEL, 'blowing': R.CAP_YEL, 'click,': R.CAP_YEL})
cue, S0, S1 = M.cue, M.S0, M.S1
CL = {c['k']: c for c in D['clips']}
SND.CL = CL; SND.ENV = json.load(open('env_ep45.json'))
T_END = S1('05') + 0.3; DUR = round(T_END + 0.8, 2)
M.T_END = N.T_END = T_END; M.DUR = N.DUR = DUR
NAVY, RED, INK, YEL = N.NAVY, N.RED, N.INK, N.YEL
OUT = '#2B2B33'; WHITE = '#FFFFFF'
write, title = N.write, N.title
PAGES = [('p1', 0.0, S0('02') - 0.3), ('p2', S0('02') - 0.3, CL['mvp']['t0'] + CL['mvp']['d'] + 0.1), ('p3', CL['mvp']['t0'] + CL['mvp']['d'] + 0.1, S0('04') - 0.3),
         ('p4', S0('04') - 0.3, CL['still']['t0'] + CL['still']['d'] + 0.05), ('p5', CL['still']['t0'] + CL['still']['d'] + 0.05, DUR + 1)]
XF = 0.4
BR = [('SYSTOLIC', 'heart squeezes', SY, 200), ('DIASTOLIC', 'heart fills', DI, 540), ('INNOCENT', 'harmless', IN_, 880)]

def rrect(c, l, t_, r, b, rad, fill, stroke=None, sw=5):
    rc = skia.Rect.MakeLTRB(l, t_, r, b)
    c.drawRoundRect(rc, rad, rad, paint(hexc(fill) if isinstance(fill, str) else fill))
    if stroke: c.drawRoundRect(rc, rad, rad, paint(hexc(stroke), 'stroke', sw))
def root(c):
    r = skia.Rect.MakeLTRB(400, 285, 680, 355); c.drawRoundRect(r, 18, 18, paint(hexc(NAVY))); text(c, 'MURMUR', 540, 336, 46, hexc(WHITE), 'anton', 'center')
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

def sound_row(c, t, y, key, col, name, clue, credit, t0, h=250):
    k = eout(prog(t, t0, t0 + 0.35))
    if k <= 0: return
    c.save(); c.translate((1 - k) * 70, 0); c.saveLayerAlpha(None, int(255 * k))
    rrect(c, 80, y, 1000, y + h - 16, 26, WHITE, col, 5)
    text(c, name, 115, y + 62, 48, hexc(col), 'anton')
    text(c, clue, 115, y + 104, 32, hexc(INK), 'nbl')
    on = SND.trace(c, t, key, 140, y + 170, 800, 36)
    SND.listen_badge(c, 850, y + 52, t, on)
    text(c, credit, 960, y + h - 26, 18, hexc(INK, 0.5), 'nb', 'right')
    c.restore(); c.restore()

def schematic(c, x, y, w, kind, col):
    """drawn phonocardiogram: S1 and S2 bars plus the murmur shape (no recording available)"""
    rrect(c, x - 16, y - 70, x + w + 16, y + 70, 18, '#0F1B3D')
    c.drawLine(x, y, x + w, y, paint(hexc('#3A5299'), 'stroke', 2))
    def bar(px, hh): c.drawRect(skia.Rect.MakeLTRB(px - 5, y - hh, px + 5, y + hh), paint(hexc('#E8E8E8')))
    s1, s2 = x + 0.12 * w, x + 0.48 * w
    bar(s1, 52); bar(s2, 44); bar(x + 0.12 * w + w * 0.98, 0)
    text(c, 'S1', s1, y + 66, 22, hexc('#9AA4C0'), 'nbl', 'center'); text(c, 'S2', s2, y + 66, 22, hexc('#9AA4C0'), 'nbl', 'center')
    p = skia.Path()
    if kind == 'AR':   # decrescendo right after S2
        a, b = s2 + 10, x + 0.9 * w
        p.moveTo(a, y); p.lineTo(a, y - 40); p.lineTo(b, y - 4); p.lineTo(b, y + 4); p.lineTo(a, y + 40); p.close()
    else:              # opening snap, then a low rumble
        sn = s2 + 0.08 * w; bar(sn, 30); text(c, 'OS', sn, y - 40, 20, hexc(YEL), 'anton', 'center')
        a, b = sn + 14, x + 0.9 * w
        p.moveTo(a, y)
        for i in range(25): xx = a + (b - a) * i / 24; p.lineTo(xx, y - (12 + 6 * math.sin(i * 1.7)) * (0.6 + 0.4 * i / 24))
        for i in range(24, -1, -1): xx = a + (b - a) * i / 24; p.lineTo(xx, y + (12 + 6 * math.sin(i * 1.3)) * (0.6 + 0.4 * i / 24))
        p.close()
    c.drawPath(p, paint(hexc(col, 0.85)))

def text_card(c, t, y, col, name, clue, t0, kind):
    k = eout(prog(t, t0, t0 + 0.35))
    if k <= 0: return
    c.save(); c.translate((1 - k) * 70, 0); c.saveLayerAlpha(None, int(255 * k))
    rrect(c, 80, y, 1000, y + 300, 26, WHITE, col, 5)
    text(c, name, 115, y + 62, 48, hexc(col), 'anton'); text(c, clue, 115, y + 106, 32, hexc(INK), 'nbl')
    schematic(c, 160, y + 200, 760, kind, '#9CC3FF')
    c.restore(); c.restore()

# ------------------------------------------------------------------ pages
def p1(c, t):
    title(c, 'HEART MURMURS', 330, 150, NAVY, 0.2, t)
    title(c, 'EVERY ONE · ONE MAP', 440, 70, RED, 0.6, t)
    playing = SND.trace(c, t, 'hook', 140, 660, 800, 90)
    if playing or t < 0.2:
        s = 1 + 0.05 * math.sin(t * 9)
        c.save(); c.translate(W / 2, 835); c.scale(s, s)
        rrect(c, -170, -40, 170, 40, 40, YEL); text(c, 'SOUND ON', 0, 20, 52, hexc(NAVY), 'anton', 'center'); c.restore()
    for i, (lab, col, w0) in enumerate((('SYSTOLIC?', SY, 'systolic'), ('DIASTOLIC?', DI, 'diastolic'))):
        tt = cue('01', w0); k = back(prog(t, tt, tt + 0.4))
        if t >= tt and k > 0: c.save(); c.translate(300 + i * 480, 960); c.scale(k, k); R.pill(c, 0, 0, lab, 62, col, WHITE, 'anton', h=104); c.restore()
    ts = cue('01', '60')
    if t >= ts: N.stamp(c, 540, 1190, back(prog(t, ts, ts + 0.45)), 'UNDER', '60 SEC', rot=-4)

def p2(c, t):
    minimap(c, 0, t, S0('02') - 0.2)
    sound_row(c, t, 540, 'as', SY, 'AORTIC STENOSIS', 'harsh, crescendo-decrescendo, to the carotids', 'Kudriavtsev, Polyshchuk, Roy, CC BY 2.0', cue('02', 'Aortic stenosis'))
    sound_row(c, t, 800, 'vsd', SY, 'MR + VSD: HOLOSYSTOLIC', 'the whole squeeze (VSD recording)', 'Emmadon3, CC BY-SA 4.0', cue('02', 'Mitral regurgitation'))
    sound_row(c, t, 1060, 'mvp', SY, 'MITRAL VALVE PROLAPSE', 'a click, then a late murmur', 'EmilyHopeS, CC BY-SA 4.0', cue('02', 'click'))

def p3(c, t):
    minimap(c, 1, t, S0('03') - 0.2)
    k = eout(prog(t, cue('03', 'always'), cue('03', 'always') + 0.4))
    if k > 0: text(c, 'always abnormal', W / 2, 590, 46, hexc(DI, k), 'nbl', 'center')
    text_card(c, t, 640, DI, 'AORTIC REGURGITATION', 'blowing, right after S2 · bounding pulses', cue('03', 'Aortic regurgitation'), 'AR')
    text_card(c, t, 970, DI, 'MITRAL STENOSIS', 'opening snap, then a low rumble', cue('03', 'Mitral stenosis'), 'MS')

def p4(c, t):
    minimap(c, 2, t, S0('04') - 0.2)
    k = eout(prog(t, cue('04', 'harmless'), cue('04', 'harmless') + 0.4))
    if k > 0: text(c, 'harmless', W / 2, 590, 46, hexc(IN_, k), 'nbl', 'center')
    sound_row(c, t, 650, 'still', IN_, 'MUSICAL, VIBRATING', 'a healthy child', 'Kudriavtsev, Polyshchuk, Roy, CC BY 2.0', cue('04', 'musical'))
    ts = cue('04', 'Stills')
    kk = back(prog(t, ts, ts + 0.45))
    if t >= ts and kk > 0:
        c.save(); c.translate(W / 2, 1040); c.scale(kk, kk); c.rotate(-3)
        rrect(c, -330, -66, 330, 66, 26, NAVY, YEL, 7); text(c, "STILL'S MURMUR", 0, 28, 84, hexc(YEL), 'anton', 'center'); c.restore()

def p5(c, t):
    k0 = eout(prog(t, PAGES[4][1], PAGES[4][1] + 0.5))
    if k0 <= 0: return
    c.saveLayerAlpha(None, int(255 * k0)); root(c); branches(c)
    lists = [['aortic stenosis', 'MR + VSD (holosystolic)', 'MVP (click)'], ['aortic regurgitation', 'mitral stenosis', 'always abnormal'], ["Still's murmur", 'healthy child']]
    for i, (nm, sub, col, x) in enumerate(BR):
        for j, s_ in enumerate(lists[i]): text(c, s_, x, 570 + j * 46, 30, hexc(INK), 'nbl', 'center')
    c.restore()
    tm = cue('05', 'Thats the map')
    if t >= tm:
        kk = back(prog(t, tm, tm + 0.35))
        c.save(); c.translate(W / 2, 1000); c.scale(kk, kk); c.rotate(-4)
        c.drawRoundRect(skia.Rect.MakeLTRB(-320, -70, 320, 70), 20, 20, paint(hexc(YEL)))
        text(c, "THAT'S THE MAP", 0, 30, 84, hexc(NAVY), 'anton', 'center', spacing=2); c.restore()
    write(c, [('Deep dive on each murmur ', INK), ('next', RED)], 170, 1200, 46, cue('05', 'Follow'), t, 'nbl')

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
        for ts in sys.argv[2:]: skia.Image.fromarray(frame(float(ts)), colorType=skia.kRGBA_8888_ColorType).save(f'e45_{ts}.png')
    elif sys.argv[1] == 'part':
        k, n = int(sys.argv[2]), int(sys.argv[3]); NF = int(DUR * FPS)
        render_range(NF * k // n, NF * (k + 1) // n, f'e45_part{k}.mp4')
    else: print('DUR', DUR)
