"""DDx Split ep50 - hear A-fib: real normal heart vs real A-fib recording, drawn ECG, 3-step treatment."""
import json, math, random, skia
import mapkit as K
from mapkit import hexc, prog, eout, back, paint, text, rrect, chip, NAVY, RED, INK, YEL, WHITE, W
import render_ep42 as SND
K.setup(50)
cue, S0, S1 = K.cue, K.S0, K.S1
SND.CL = K.CL; SND.ENV = json.load(open('env_ep50.json'))
CN, CA = K.GREEN, K.CRIM
K.ROOT = 'IS IT REGULAR?'
K.BR = [('NORMAL', 'even · regular', CN), ('A-FIB', 'irregularly irregular', CA)]
K.keys({'regular.': '#8FE3A8', 'irregular.': '#FF8A7A', 'a-fib.': '#FF8A7A', 'blocker.': K.R.CAP_YEL, 'anticoagulation,': K.R.CAP_YEL, 'shock': K.R.CAP_YEL})

def sound_card(c, t, key, y, col, name, clue, credit, t0):
    if K.card(c, t, t0, y, 300, col, name, clue):
        on = SND.trace(c, t, key, 140, y + 200, 800, 50); SND.listen_badge(c, 850, y + 52, t, on)
        text(c, credit, 960, y + 282, 18, hexc(INK, 0.5), 'nb', 'right')
        c.restore(); c.restore()

def ecg(c, x, y, w, afib, t, t0, col):
    rrect(c, x - 16, y - 90, x + w + 16, y + 90, 18, '#FFF7F7', '#E7B9B9', 2)
    for gx in range(int(x), int(x + w), 24): c.drawLine(gx, y - 80, gx, y + 80, paint(hexc('#F2C9C9', 0.6), 'stroke', 1))
    k = eout(prog(t, t0, t0 + 1.6)); p = skia.Path(); p.moveTo(x, y)
    rnd = random.Random(4); beats = []
    if afib:
        bx = x + 30
        while bx < x + w - 30: beats.append(bx); bx += rnd.uniform(55, 150)
    else: beats = [x + 60 + i * 150 for i in range(int((w - 60) / 150) + 1)]
    N = 600
    for i in range(N + 1):
        xx = x + w * i / N; yy = y
        if afib: yy += 5 * math.sin(xx * 0.35) + 3 * math.sin(xx * 0.9 + 1)
        for b in beats:
            d = xx - b
            if not afib and -46 < d < -24: yy -= 10 * math.sin(math.pi * (d + 46) / 22)
            if -6 < d < 0: yy += 10 * (d + 6) / 6
            elif 0 <= d < 6: yy -= 70 * (d / 6)
            elif 6 <= d < 12: yy -= 70 * (1 - (d - 6) / 6) - 16 * (d - 6) / 6
            elif 12 <= d < 18: yy += 16 * (1 - (d - 12) / 6)
            if 40 < d < 80: yy -= 14 * math.sin(math.pi * (d - 40) / 40)
        p.lineTo(xx, yy)
    c.save(); c.clipRect(skia.Rect.MakeLTRB(x - 4, y - 90, x + w * k + 4, y + 90)); c.drawPath(p, paint(hexc(col), 'stroke', 4)); c.restore()

def p1(c, t):
    K.title(c, 'HEAR A-FIB', 330, 150, NAVY, 0.2, t)
    K.title(c, 'NORMAL vs IRREGULAR', 440, 70, RED, 0.6, t)
    playing = SND.trace(c, t, 'hook', 140, 660, 800, 90)
    if playing or t < 0.2:
        s = 1 + 0.05 * math.sin(t * 9)
        c.save(); c.translate(W / 2, 835); c.scale(s, s)
        rrect(c, -170, -40, 170, 40, 40, YEL); text(c, 'SOUND ON', 0, 20, 52, hexc(NAVY), 'anton', 'center'); c.restore()
    ts = cue('01', '60')
    if t >= ts: K.stamp(c, 540, 1100, back(prog(t, ts, ts + 0.45)), 'UNDER', '60 SEC', rot=-4)

def p2(c, t):
    K.minimap(c, 0, t, cue('01', 'First') - 0.2)
    sound_card(c, t, 'normal', 560, CN, 'NORMAL HEART', 'lub-dub · lub-dub · even spacing', 'Benboncan via Wikimedia, CC BY 3.0', cue('01', 'normal heart'))
    chip(c, t, cue('02', 'Even'), 300, 960, 'EVEN', CN, 60); chip(c, t, cue('02', 'regular'), 780, 960, 'REGULAR', CN, 60)

def p3(c, t):
    K.minimap(c, 1, t, cue('02', 'Now') - 0.2)
    sound_card(c, t, 'afib', 560, CA, 'A-FIB', 'no rhythm at all', 'James Heilman, MD via Wikimedia, CC BY-SA 3.0', cue('02', 'Now'))
    K.big_stamp(c, t, cue('03', 'Irregularly'), 'IRREGULARLY IRREGULAR', y=950, size=64, col='#FFC0B8')
    te = cue('03', 'On the ECG')
    k = eout(prog(t, te, te + 0.3))
    if k > 0:
        c.saveLayerAlpha(None, int(255 * k))
        text(c, 'ECG', 90, 1060, 40, hexc(CA), 'anton')
        ecg(c, 90, 1160, 900, True, t, te, CA)
        c.restore()
    chip(c, t, cue('03', 'no P waves'), 330, 1310, 'NO P WAVES', CA, 46)
    chip(c, t, cue('03', 'wobbly'), 770, 1310, 'WOBBLY BASELINE', CA, 46)

def step(c, t, t0, y, n, head, sub, col):
    k = K.slide_in(c, t, t0)
    if not k: return
    rrect(c, 80, y, 1000, y + 190, 24, WHITE, col, 5)
    c.drawCircle(160, y + 95, 52, paint(hexc(col))); text(c, str(n), 160, y + 122, 74, hexc(WHITE), 'anton', 'center')
    text(c, head, 240, y + 88, 54, hexc(col), 'anton'); text(c, sub, 240, y + 140, 32, hexc(INK), 'nbl')
    c.restore(); c.restore()

def p4(c, t):
    K.minimap(c, 1, t, S0('04') - 0.2)
    k = eout(prog(t, cue('04', 'three steps'), cue('04', 'three steps') + 0.3))
    if k > 0: text(c, 'TREAT IN 3 STEPS', 540, 600, 60, hexc(NAVY, k), 'anton', 'center')
    step(c, t, cue('04', 'Control'), 650, 1, 'RATE CONTROL', 'beta blocker (or diltiazem)', K.BLUE)
    step(c, t, cue('04', 'Prevent'), 860, 2, 'STOP STROKES', 'anticoagulate · CHA2DS2-VASc score', K.ORANGE)
    step(c, t, cue('04', 'unstable'), 1070, 3, 'UNSTABLE? SHOCK', 'synchronized cardioversion', CA)

def p5(c, t):
    K.summary(c, t, K.PAGES[4][1], [['even', 'regular'], ['irregularly', 'irregular']], y0=600, size=44, gap=60)
    tm = cue('05', 'Thats A-fib')
    K.big_stamp(c, t, tm, "THAT'S A-FIB", y=1000, col='#FFC0B8')
    K.write(c, [('Follow for ', INK), ('more', RED)], 300, 1200, 50, cue('05', 'Follow'), t, 'nbl')

E = K.DUR + 1
a2 = cue('01', 'First') - 0.3; a3 = cue('02', 'Now') - 0.3
K.PAGES = [('p1', 0.0, a2, p1), ('p2', a2, a3, p2), ('p3', a3, S0('04') - 0.3, p3), ('p4', S0('04') - 0.3, S0('05') - 0.3, p4), ('p5', S0('05') - 0.3, E, p5)]
if __name__ == '__main__': K.main()
