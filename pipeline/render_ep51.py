"""DDx Split ep51 - murmur maneuvers in under 60 seconds: squat / stand / squeeze, with real AS, MVP and VSD recordings."""
import json, math, skia
import mapkit as K
from mapkit import hexc, prog, eout, back, paint, text, rrect, chip, NAVY, RED, INK, YEL, WHITE, W
import render_ep42 as SND
K.setup(51)
cue, S0, S1 = K.cue, K.S0, K.S1
SND.CL = K.CL; SND.ENV = json.load(open('env_ep51.json'))
CS, CT, CH = K.GREEN, K.ORANGE, K.BLUE
K.ROOT = 'MANEUVER'
K.BR = [('SQUAT', 'more blood in', CS), ('STAND · VALSALVA', 'less blood in', CT), ('HANDGRIP', 'more pressure', CH)]
K.keys({'louder.': K.R.CAP_YEL, 'louder,': K.R.CAP_YEL, 'louder:': K.R.CAP_YEL, 'softer.': K.R.CAP_YEL, 'rule.': K.R.CAP_YEL, 'rule:': K.R.CAP_YEL,
        'squat,': '#8FE3A8', 'stand,': '#FFC07A', 'squeeze.': '#9CC3FF', 'squeeze': '#9CC3FF', 'map.': K.R.CAP_YEL, 'earlier.': K.R.CAP_YEL})
CRED_K = 'Kudriavtsev, Polyshchuk, Roy, CC BY 2.0'

def sound_card(c, t, key, y, col, name, clue, credit, t0):
    if K.card(c, t, t0, y, 300, col, name, clue):
        on = SND.trace(c, t, key, 140, y + 200, 800, 50); SND.listen_badge(c, 850, y + 52, t, on)
        text(c, credit, 960, y + 282, 18, hexc(INK, 0.5), 'nb', 'right')
        c.restore(); c.restore()

def banner(c, t, t0, y, s, col, size=52):
    k = K.slide_in(c, t, t0)
    if not k: return
    rrect(c, 80, y, 1000, y + 110, 24, col); text(c, s, 540, y + 74, size, hexc(WHITE), 'anton', 'center'); c.restore(); c.restore()

def p1(c, t):
    K.title(c, 'MURMUR MANEUVERS', 320, 112, NAVY, 0.2, t)
    K.title(c, '3 MOVES · 1 RULE', 440, 76, RED, 0.6, t)
    playing = SND.trace(c, t, 'hook', 140, 660, 800, 90)
    if playing or t < 0.2:
        s = 1 + 0.05 * math.sin(t * 9)
        c.save(); c.translate(W / 2, 835); c.scale(s, s)
        rrect(c, -170, -40, 170, 40, 40, YEL); text(c, 'SOUND ON', 0, 20, 52, hexc(NAVY), 'anton', 'center'); c.restore()
    for i, (lab, col) in enumerate((('SQUAT', CS), ('STAND', CT), ('SQUEEZE', CH))):
        chip(c, t, cue('01', 'Three moves') + 0.15 * i, 220 + i * 320, 980, lab, col, 56)
    ts = cue('01', '60')
    if t >= ts: K.stamp(c, 540, 1200, back(prog(t, ts, ts + 0.45)), 'UNDER', '60 SEC', rot=-4)

def p2(c, t):
    K.minimap(c, None, t, S0('02') - 0.2)
    k = K.slide_in(c, t, cue('02', 'The rule'))
    if k:
        rrect(c, 80, 600, 1000, 1000, 30, NAVY)
        text(c, 'THE RULE', 540, 690, 56, hexc(YEL), 'anton', 'center')
        text(c, 'MORE BLOOD IN THE HEART', 540, 810, 70, hexc(WHITE), 'anton', 'center')
        text(c, '= LOUDER MURMUR', 540, 920, 84, hexc(WHITE), 'anton', 'center')
        c.restore(); c.restore()
    k2 = eout(prog(t, cue('02', 'most'), cue('02', 'most') + 0.3))
    if k2 > 0: text(c, '(most murmurs)', 540, 1080, 44, hexc(INK, k2), 'nbl', 'center')

def p3(c, t):
    K.minimap(c, 0, t, S0('03') - 0.2)
    banner(c, t, cue('03', 'Squat'), 560, 'SQUAT / LEG RAISE = MORE BLOOD BACK', CS, 46)
    banner(c, t, cue('03', 'louder'), 690, 'MOST MURMURS LOUDER', NAVY, 56)
    sound_card(c, t, 'as', 840, CS, 'AORTIC STENOSIS', 'louder when squatting', CRED_K, cue('03', 'aortic'))

def p4(c, t):
    K.minimap(c, 1, t, S0('04') - 0.2)
    banner(c, t, cue('04', 'Stand up'), 560, 'STAND / VALSALVA = LESS BLOOD', CT, 50)
    banner(c, t, cue('04', 'softer'), 690, 'MOST MURMURS SOFTER', NAVY, 56)
    k = eout(prog(t, cue('04', 'Except two'), cue('04', 'Except two') + 0.3))
    if k > 0: text(c, 'EXCEPT TWO:', 540, 880, 52, hexc(RED, k), 'anton', 'center')
    chip(c, t, cue('04', 'HCM'), 290, 960, 'HCM: LOUDER', RED, 48)
    chip(c, t, cue('04', 'the click'), 790, 960, 'MVP: CLICK EARLIER', RED, 44)
    sound_card(c, t, 'mvp', 1050, CT, 'MITRAL VALVE PROLAPSE', 'click, then murmur', 'EmilyHopeS, CC BY-SA 4.0', cue('04', 'mitral valve'))

def p5(c, t):
    K.minimap(c, 2, t, S0('05') - 0.2)
    banner(c, t, cue('05', 'Squeeze'), 560, 'HANDGRIP = MORE AFTERLOAD', CH, 52)
    banner(c, t, cue('05', 'backward-flowing'), 690, 'BACKFLOW MURMURS LOUDER', NAVY, 54)
    for i, (lab, w0) in enumerate((('MR', 'mitral regurgitation'), ('VSD', 'VSD'), ('AR', 'aortic regurgitation'))):
        chip(c, t, cue('05', w0), 250 + i * 290, 900, lab, CH, 64)
    sound_card(c, t, 'vsd', 1000, CH, 'VSD', 'holosystolic, louder with handgrip', 'Emmadon3, CC BY-SA 4.0', cue('05', 'VSD'))

def p6(c, t):
    K.summary(c, t, K.PAGES[5][1], [['most louder', 'not HCM / MVP'], ['most softer', 'HCM louder', 'MVP click earlier'], ['MR · VSD · AR', 'louder']], y0=600, size=36, gap=50)
    K.maptag(c, t, '06')

E = K.DUR + 1
cl = K.CL
K.PAGES = [('p1', 0.0, S0('02') - 0.3, p1), ('p2', S0('02') - 0.3, S0('03') - 0.3, p2), ('p3', S0('03') - 0.3, cl['as']['t0'] + cl['as']['d'] + 0.1, p3),
           ('p4', cl['as']['t0'] + cl['as']['d'] + 0.1, cl['mvp']['t0'] + cl['mvp']['d'] + 0.1, p4), ('p5', cl['mvp']['t0'] + cl['mvp']['d'] + 0.1, cl['vsd']['t0'] + cl['vsd']['d'] + 0.1, p5),
           ('p6', cl['vsd']['t0'] + cl['vsd']['d'] + 0.1, E, p6)]
if __name__ == '__main__': K.main()
