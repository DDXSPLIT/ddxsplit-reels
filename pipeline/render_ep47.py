"""DDx Split ep47 - S3 vs S4 in under 60 seconds: drawn heart-sound strips with Kentucky / Tennessee cadence."""
import skia
import mapkit as K
from mapkit import hexc, prog, eout, back, paint, text, rrect, chip, NAVY, RED, INK, YEL, WHITE, W
K.setup(47)
cue, S0, S1 = K.cue, K.S0, K.S1
K.ROOT = 'EXTRA HEART SOUND'
C3, C4 = '#2E6FB7', '#C8322B'
K.BR = [('S3 · AFTER S2', 'overfilled ventricle', C3), ('S4 · BEFORE S1', 'stiff ventricle', C4)]
K.keys({'kentucky.': '#9CC3FF', 'tennessee.': '#FF8A7A', 'overfilled.': K.R.CAP_YEL, 'overfilled,': K.R.CAP_YEL, 'stiff': K.R.CAP_YEL, 'stiff,': K.R.CAP_YEL,
        'abnormal,': K.R.CAP_YEL, 'map.': K.R.CAP_YEL})

def strip(c, t, x, y, w, bars, label='', t0=0.0, syll=None, hl=None):
    """bars: [(frac, height, colour, name)]; syll: syllables under bars; hl: index of the bar to pulse"""
    rrect(c, x - 16, y - 120, x + w + 16, y + 96, 18, '#0F1B3D')
    if label and not syll: text(c, label, x + 4, y - 78, 36, hexc(YEL), 'anton')
    c.drawLine(x, y, x + w, y, paint(hexc('#3A5299'), 'stroke', 2))
    ph = ((t - t0) % 1.6) / 1.6
    for i, (f, hh, col, nm) in enumerate(bars):
        px = x + f * w
        s = 1.0 + (0.25 if hl == i and abs(ph - f) < 0.08 else 0)
        c.drawRect(skia.Rect.MakeLTRB(px - 7 * s, y - hh * s, px + 7 * s, y + hh * s), paint(hexc(col)))
        text(c, nm, px, y + 70, 30, hexc(col), 'anton', 'center')
        if syll: text(c, syll[i], px, y - 72, 34 if i != hl else 40, hexc(WHITE if i != hl else YEL), 'anton', 'center')
    cx = x + w * ph
    c.drawLine(cx, y - 60, cx, y + 44, paint(hexc(WHITE, 0.3), 'stroke', 3))

GR, WH = '#9AA4C0', '#E8E8E8'
def p1(c, t):
    K.title(c, 'S3 vs S4', 330, 160, NAVY, 0.2, t)
    K.title(c, 'ONE QUESTION · ONE MAP', 440, 66, RED, 0.6, t)
    strip(c, t, 150, 760, 780, [(0.12, 26, '#FFC857', '?'), (0.3, 54, WH, 'S1'), (0.62, 48, WH, 'S2'), (0.8, 26, '#FFC857', '?')], 'WHERE IS THE EXTRA SOUND?', 0)
    for i, (lab, col, w0) in enumerate((('AFTER S2?', C3, 'after'), ('BEFORE S1?', C4, 'before'))):
        chip(c, t, cue('01', w0), 300 + i * 480, 1000, lab, col, 58)
    ts = cue('01', '60')
    if t >= ts: K.stamp(c, 540, 1220, back(prog(t, ts, ts + 0.45)), 'UNDER', '60 SEC', rot=-4)

def p2(c, t):
    K.minimap(c, 0, t, S0('02') - 0.2)
    t0 = cue('02', 'After S2')
    if K.card(c, t, t0, 560, 640, C3, 'S3 · RIGHT AFTER S2', 'blood rushes into an overfilled ventricle'):
        tk = cue('02', 'Kentucky')
        strip(c, t, 150, 830, 780, [(0.2, 54, WH, 'S1'), (0.55, 48, WH, 'S2'), (0.72, 30, C3, 'S3')], 'S1 · S2 · S3', t0,
              syll=['KEN', 'TUCK', 'Y'] if t >= tk else None, hl=2)
        if t >= tk:
            k = back(prog(t, tk, tk + 0.4))
            if k > 1e-3: c.save(); c.translate(540, 1080); c.scale(k, k); text(c, '"KEN-TUCK-Y"', 0, 0, 80, hexc(C3), 'anton', 'center'); c.restore()
        c.restore(); c.restore()
    chip(c, t, cue('02', 'heart failure'), 300, 1290, 'HEART FAILURE', C3, 50)
    chip(c, t, cue('02', 'volume'), 780, 1290, 'VOLUME OVERLOAD', C3, 50)
    tn = cue('02', 'normal')
    k = eout(prog(t, tn, tn + 0.4))
    if k > 0: text(c, 'can be normal: kids · athletes · pregnancy', 540, 1400, 38, hexc(K.GREEN, k), 'nbl', 'center')

def p3(c, t):
    K.minimap(c, 1, t, S0('03') - 0.2)
    t0 = cue('03', 'Before S1')
    if K.card(c, t, t0, 560, 640, C4, 'S4 · RIGHT BEFORE S1', 'atrium kicks blood into a stiff ventricle'):
        tk = cue('03', 'Tennessee')
        strip(c, t, 150, 830, 780, [(0.18, 30, C4, 'S4'), (0.32, 54, WH, 'S1'), (0.68, 48, WH, 'S2')], 'S4 · S1 · S2', t0,
              syll=['TEN', 'NES', 'SEE'] if t >= tk else None, hl=0)
        if t >= tk:
            k = back(prog(t, tk, tk + 0.4))
            if k > 1e-3: c.save(); c.translate(540, 1080); c.scale(k, k); text(c, '"TEN-NES-SEE"', 0, 0, 80, hexc(C4), 'anton', 'center'); c.restore()
        c.restore(); c.restore()
    chip(c, t, cue('03', 'hypertension'), 230, 1290, 'HTN', C4, 50)
    chip(c, t, cue('03', 'aortic stenosis'), 520, 1290, 'AORTIC STENOSIS', C4, 50)
    chip(c, t, cue('03', 'hypertrophic'), 880, 1290, 'HCM', C4, 50)
    tn = cue('03', 'always abnormal')
    k = eout(prog(t, tn, tn + 0.4))
    if k > 0: text(c, 'always abnormal · gone in A-fib (no atrial kick)', 540, 1400, 36, hexc(C4, k), 'nbl', 'center')

def p4(c, t):
    K.summary(c, t, K.PAGES[3][1], [['"Kentucky"', 'overfilled', 'HF · volume overload'], ['"Tennessee"', 'stiff', 'HTN · AS · HCM']], y0=600, size=40, gap=58)
    K.maptag(c, t, '04')

E = K.DUR + 1
K.PAGES = [('p1', 0.0, S0('02') - 0.3, p1), ('p2', S0('02') - 0.3, S0('03') - 0.3, p2), ('p3', S0('03') - 0.3, S0('04') - 0.3, p3), ('p4', S0('04') - 0.3, E, p4)]
if __name__ == '__main__': K.main()
