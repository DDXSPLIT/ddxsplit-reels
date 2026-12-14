"""DDx Split ep49 - cyanotic heart disease: the five Ts, with a real tetralogy of Fallot recording."""
import json, math, skia
import mapkit as K
from mapkit import hexc, prog, eout, back, paint, text, rrect, chip, NAVY, RED, INK, YEL, WHITE, W
import render_ep42 as SND
K.setup(49)
cue, S0, S1 = K.cue, K.S0, K.S1
SND.CL = K.CL; SND.ENV = json.load(open('env_ep49.json'))
K.keys({'ts.': K.R.CAP_YEL, 'one.': K.R.CAP_YEL, 'two.': K.R.CAP_YEL, 'three.': K.R.CAP_YEL, 'four.': K.R.CAP_YEL, 'five.': K.R.CAP_YEL,
        'x-ray.': '#9CC3FF', 'squats.': K.R.CAP_YEL, 'map.': K.R.CAP_YEL})
COLS = ['#6A4FB3', '#2E6FB7', '#3E9B5C', '#C8322B', '#D9822B']
ROWS = [('02', 'One', 'TRUNCUS ARTERIOSUS', 'one big vessel instead of two', None),
        ('03', 'Two', 'TRANSPOSITION (TGA)', 'two vessels, swapped', ('Two vessels', '"egg on a string"')),
        ('04', 'Three', 'TRICUSPID ATRESIA', 'three leaflets, no opening', None),
        ('05', 'Four', 'TETRALOGY OF FALLOT', 'four defects · boot-shaped heart', ('tet spells', 'squatting helps')),
        ('06', 'Five', 'TAPVR', 'five words: total anomalous pulm. venous return', ('Snowman', '"snowman"'))]
Y0, RH = 470, 182

def row(c, t, i):
    sec, w0, name, clue, extra = ROWS[i]
    t0 = cue(sec, w0)
    k = eout(prog(t, t0, t0 + 0.35))
    if k <= 0: return
    y = Y0 + i * RH; col = COLS[i]
    active = S0(sec) - 0.3 <= t < (S0(ROWS[i + 1][0]) - 0.3 if i < 4 else S0('07') - 0.3)
    dim = 1.0 if active or t >= S0('07') - 0.3 else 0.55
    c.save(); c.translate((1 - k) * 80, 0); c.saveLayerAlpha(None, int(255 * k * dim))
    rrect(c, 60, y, 1020, y + RH - 18, 24, WHITE, col, 6 if active else 3)
    c.drawCircle(130, y + (RH - 18) / 2, 50, paint(hexc(col)))
    text(c, str(i + 1), 130, y + (RH - 18) / 2 + 26, 74, hexc(WHITE), 'anton', 'center')
    text(c, 'T', 168, y + (RH - 18) / 2 + 40, 34, hexc(col), 'anton', 'center')
    text(c, name, 205, y + 66, 54, hexc(col), 'anton')
    text(c, clue, 205, y + 112, 30, hexc(INK), 'nbl')
    if extra:
        te = cue(sec, extra[0]); kk = back(prog(t, te, te + 0.4))
        if t >= te and kk > 1e-3:
            c.save(); c.translate(820, y + 140); c.scale(kk, kk); c.rotate(-3)
            f = K.R.font('anton', 30); ww = f.measureText(extra[1]) / 2 + 18
            rrect(c, -ww, -26, ww, 22, 12, YEL); text(c, extra[1], 0, 9, 30, hexc(NAVY), 'anton', 'center'); c.restore()
    c.restore(); c.restore()

def p1(c, t):
    K.title(c, 'CYANOTIC HEART', 300, 120, NAVY, 0.2, t)
    K.title(c, 'COUNT THE 5 Ts', 420, 80, RED, 0.6, t)
    playing = SND.trace(c, t, 'hook', 140, 640, 800, 90)
    if playing or t < 0.2:
        s = 1 + 0.05 * math.sin(t * 9)
        c.save(); c.translate(W / 2, 815); c.scale(s, s)
        rrect(c, -170, -40, 170, 40, 40, YEL); text(c, 'SOUND ON', 0, 20, 52, hexc(NAVY), 'anton', 'center'); c.restore()
    for i in range(5):
        chip(c, t, cue('01', 'five') + 0.12 * i, 160 + i * 190, 980, f'{i + 1} T', COLS[i], 54)
    ts = cue('01', '60')
    if t >= ts: K.stamp(c, 540, 1200, back(prog(t, ts, ts + 0.45)), 'UNDER', '60 SEC', rot=-4)

def p2(c, t):
    k = eout(prog(t, S0('02') - 0.3, S0('02')))
    if k > 0:
        c.saveLayerAlpha(None, int(255 * k)); K.rrect(c, 340, 290, 740, 380, 20, NAVY); text(c, 'THE 5 Ts', 540, 362, 64, hexc(WHITE), 'anton', 'center'); c.restore()
    for i in range(5): row(c, t, i)
    cl = K.CL['tof']
    if cl['t0'] - 0.4 <= t < cl['t0'] + cl['d'] + 0.3:
        kk = eout(prog(t, cl['t0'] - 0.4, cl['t0'] - 0.1)) * (1 - eout(prog(t, cl['t0'] + cl['d'], cl['t0'] + cl['d'] + 0.3)))
        y = Y0 + 4 * RH
        c.saveLayerAlpha(None, int(255 * kk))
        rrect(c, 60, y, 1020, y + RH - 18, 24, '#0F1B3D')
        on = SND.trace(c, t, 'tof', 110, y + 96, 760, 50); SND.listen_badge(c, 920, y + 52, t, on)
        text(c, 'tetralogy of Fallot · Kudriavtsev, Polyshchuk, Roy, CC BY 2.0', 540, y + 152, 20, hexc(WHITE, 0.6), 'nb', 'center')
        c.restore()
    K.big_stamp(c, t, cue('07', 'Thats the map'), "THAT'S THE MAP", y=1640)

E = K.DUR + 1
K.PAGES = [('p1', 0.0, S0('02') - 0.3, p1), ('p2', S0('02') - 0.3, E, p2)]
if __name__ == '__main__': K.main()
