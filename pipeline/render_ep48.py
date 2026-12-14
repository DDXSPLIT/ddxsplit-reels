"""DDx Split ep48 - HCM vs aortic stenosis in under 60 seconds: real AS recording + maneuver map."""
import json, math, skia
import mapkit as K
from mapkit import hexc, prog, eout, back, paint, text, rrect, chip, NAVY, RED, INK, YEL, WHITE, W
import render_ep42 as SND
K.setup(48)
cue, S0, S1 = K.cue, K.S0, K.S1
SND.CL = K.CL; SND.ENV = json.load(open('env_ep48.json'))
CA, CH = '#C8322B', '#2E6FB7'
K.ROOT = 'SYSTOLIC MURMUR'
K.BR = [('AORTIC STENOSIS', 'louder with squatting', CA), ('HCM', 'louder with standing', CH)]
K.keys({'squats.': K.R.CAP_YEL, 'louder.': K.R.CAP_YEL, 'louder,': K.R.CAP_YEL, 'softer.': K.R.CAP_YEL, 'opposite.': '#9CC3FF', 'hcm': '#9CC3FF', 'hcm.': '#9CC3FF',
        'stenosis.': '#FF8A7A', 'map.': K.R.CAP_YEL, 'athlete': K.R.CAP_YEL})

def arrow(c, x, y, up, col, s=46):
    p = skia.Path()
    if up: p.moveTo(x, y - s); p.lineTo(x + s * 0.8, y); p.lineTo(x + s * 0.3, y); p.lineTo(x + s * 0.3, y + s); p.lineTo(x - s * 0.3, y + s); p.lineTo(x - s * 0.3, y); p.lineTo(x - s * 0.8, y)
    else: p.moveTo(x, y + s); p.lineTo(x + s * 0.8, y); p.lineTo(x + s * 0.3, y); p.lineTo(x + s * 0.3, y - s); p.lineTo(x - s * 0.3, y - s); p.lineTo(x - s * 0.3, y); p.lineTo(x - s * 0.8, y)
    p.close(); c.drawPath(p, paint(hexc(col)))

def man_row(c, t, t0, y, label, up, col):
    k = K.slide_in(c, t, t0)
    if not k: return
    rrect(c, 80, y, 1000, y + 120, 24, WHITE, col, 4)
    text(c, label, 130, y + 78, 52, hexc(INK), 'anton')
    arrow(c, 800, y + 60, up, K.GREEN if up else '#888888')
    text(c, 'LOUDER' if up else 'SOFTER', 870, y + 78, 40, hexc(K.GREEN if up else '#777777'), 'anton')
    c.restore(); c.restore()

def logic(c, t, t0, s, col, y=1310):
    k = eout(prog(t, t0, t0 + 0.4))
    if k > 0: text(c, s, 540, y, 44, hexc(col, k), 'nbl', 'center')

def p1(c, t):
    K.title(c, 'HCM vs AS', 330, 160, NAVY, 0.2, t)
    K.title(c, 'THE SQUAT TRICK', 440, 70, RED, 0.6, t)
    playing = SND.trace(c, t, 'hook', 140, 660, 800, 90)
    if playing or t < 0.2:
        s = 1 + 0.05 * math.sin(t * 9)
        c.save(); c.translate(W / 2, 835); c.scale(s, s)
        rrect(c, -170, -40, 170, 40, 40, YEL); text(c, 'SOUND ON', 0, 20, 52, hexc(NAVY), 'anton', 'center'); c.restore()
    chip(c, t, cue('01', 'squats'), 540, 980, 'SQUAT = ?', NAVY, 64)
    ts = cue('01', '60')
    if t >= ts: K.stamp(c, 540, 1200, back(prog(t, ts, ts + 0.45)), 'UNDER', '60 SEC', rot=-4)

def p2(c, t):
    K.minimap(c, 0, t, S0('02') - 0.2)
    t0 = cue('02', 'Aortic stenosis')
    if K.card(c, t, t0, 560, 250, CA, 'AORTIC STENOSIS', 'harsh, crescendo-decrescendo, to the carotids'):
        on = SND.trace(c, t, 'as', 140, 730, 800, 36); SND.listen_badge(c, 850, 612, t, on)
        text(c, 'Kudriavtsev, Polyshchuk, Roy, CC BY 2.0', 960, 790, 18, hexc(INK, 0.5), 'nb', 'right')
        c.restore(); c.restore()
    logic(c, t, cue('02', 'More blood'), 'more blood in the heart = louder', CA, 880)
    man_row(c, t, cue('02', 'squatting'), 930, 'SQUAT', True, CA)
    man_row(c, t, cue('02', 'standing'), 1070, 'STAND · VALSALVA', False, CA)

def p3(c, t):
    K.minimap(c, 1, t, S0('03') - 0.2)
    t0 = cue('03', 'Hypertrophic')
    if K.card(c, t, t0, 560, 200, CH, 'HCM · THE OPPOSITE', 'thick septum blocks the outflow'):
        c.restore(); c.restore()
    logic(c, t, cue('03', 'Less blood'), 'less blood in the heart = worse obstruction', CH, 830)
    man_row(c, t, cue('03', 'standing'), 900, 'STAND · VALSALVA', True, CH)
    man_row(c, t, cue('03', 'squatting'), 1040, 'SQUAT', False, CH)

def p4(c, t):
    K.minimap(c, 1, t, S0('04') - 0.2)
    t0 = cue('04', 'young athlete')
    k = K.slide_in(c, t, t0)
    if k:
        rrect(c, 80, 600, 1000, 900, 26, NAVY)
        text(c, 'YOUNG ATHLETE', 540, 700, 84, hexc(WHITE), 'anton', 'center')
        text(c, 'COLLAPSES ON THE FIELD', 540, 800, 64, hexc(YEL), 'anton', 'center')
        c.restore(); c.restore()
    K.big_stamp(c, t, cue('04', 'HCM'), 'HCM UNTIL PROVEN OTHERWISE', y=1060, size=60, col='#FFC0B8')

def p5(c, t):
    K.summary(c, t, K.PAGES[4][1], [['SQUAT = louder', 'more blood, louder'], ['STAND = louder', 'less blood, worse']], y0=600, size=40, gap=58)
    K.maptag(c, t, '05')

E = K.DUR + 1
cl = K.CL['as']
K.PAGES = [('p1', 0.0, S0('02') - 0.3, p1), ('p2', S0('02') - 0.3, S0('03') - 0.3, p2), ('p3', S0('03') - 0.3, S0('04') - 0.3, p3),
           ('p4', S0('04') - 0.3, S0('05') - 0.3, p4), ('p5', S0('05') - 0.3, E, p5)]
if __name__ == '__main__': K.main()
