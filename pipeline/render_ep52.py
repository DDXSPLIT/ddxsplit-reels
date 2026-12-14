"""DDx Split ep52 - HFrEF: the four pillars that save lives (drawn pillars)."""
import math, skia
import mapkit as K
from mapkit import hexc, prog, eout, back, paint, text, rrect, chip, NAVY, RED, INK, YEL, WHITE, W
K.setup(52)
cue, S0, S1 = K.cue, K.S0, K.S1
K.keys({'pillars.': K.R.CAP_YEL, 'one.': K.R.CAP_YEL, 'two.': K.R.CAP_YEL, 'three.': K.R.CAP_YEL, 'four.': K.R.CAP_YEL, 'potassium.': '#FF8A7A',
        'lives.': K.R.CAP_YEL, 'map.': K.R.CAP_YEL, 'alive,': K.R.CAP_YEL})
COLS = ['#2E6FB7', '#6A4FB3', '#D9822B', '#3E9B5C']
P = [('02', 'One', ['BETA', 'BLOCKER'], ['carvedilol', 'metoprolol succinate', 'bisoprolol'], None),
     ('03', 'Two', ['ARNI'], ['sacubitril-valsartan', 'or ACE inhibitor / ARB'], None),
     ('04', 'Three', ['MRA'], ['spironolactone · eplerenone', 'watch the potassium!'], None),
     ('05', 'Four', ['SGLT2i'], ['dapagliflozin', 'empagliflozin'], None)]
PX = [200, 420, 660, 880]

def pillars(c, t, y0=600):
    rrect(c, 90, y0, 990, y0 + 90, 16, NAVY); text(c, 'HFrEF: LIVING LONGER', 540, y0 + 64, 50, hexc(WHITE), 'anton', 'center')
    for i, (sec, w0, name, drugs, extra) in enumerate(P):
        t0 = cue(sec, w0); k = back(prog(t, t0, t0 + 0.45)); x = PX[i]
        if t < t0:
            rrect(c, x - 100, y0 + 100, x + 100, y0 + 520, 12, None, '#B9B2A0', 4); text(c, '?', x, y0 + 340, 80, hexc('#B9B2A0'), 'anton', 'center'); continue
        h = 420 * min(1, k)
        rrect(c, x - 100, y0 + 520 - h, x + 100, y0 + 520, 12, COLS[i])
        c.drawRect(skia.Rect.MakeLTRB(x - 110, y0 + 500, x + 110, y0 + 530), paint(hexc(COLS[i])))
        if k > 0.8:
            text(c, str(i + 1), x, y0 + 210, 90, hexc(WHITE, 0.9), 'anton', 'center')
            for j, nm in enumerate(name):
                s = 50; f = K.R.font('anton', s)
                while f.measureText(nm) > 180: s -= 2; f = K.R.font('anton', s)
                text(c, nm, x, y0 + 310 + j * 56, s, hexc(WHITE), 'anton', 'center')

def detail(c, t):
    act = None
    for i, (sec, *_r) in enumerate(P):
        if S0(sec) - 0.3 <= t < (S0(P[i + 1][0]) - 0.3 if i < 3 else S0('06') - 0.3): act = i
    if act is None: return
    sec, w0, name, drugs, extra = P[act]; col = COLS[act]
    k = eout(prog(t, cue(sec, w0), cue(sec, w0) + 0.3))
    if k <= 0: return
    c.saveLayerAlpha(None, int(255 * k))
    rrect(c, 90, 1150, 990, 1150 + 60 + 58 * len(drugs), 22, WHITE, col, 5)
    for j, d in enumerate(drugs): text(c, d, 540, 1200 + 58 * j + 18, 44, hexc(RED if d.startswith('watch') else INK), 'nbl', 'center')
    c.restore()
    if extra: chip(c, t, cue(sec, extra[0]), 540, 1360, extra[1], RED, 54)

def p1(c, t):
    K.title(c, 'HEART FAILURE', 330, 140, NAVY, 0.2, t)
    K.title(c, '4 DRUGS THAT SAVE LIVES', 440, 66, RED, 0.6, t)
    tp = cue('01', 'four pillars')
    k = eout(prog(t, tp, tp + 0.4))
    if k > 0:
        c.saveLayerAlpha(None, int(255 * k))
        for i, x in enumerate(PX): rrect(c, x - 95, 620, x + 95, 960, 12, COLS[i]); text(c, str(i + 1), x, 820, 90, hexc(WHITE), 'anton', 'center')
        rrect(c, 90, 540, 990, 610, 14, NAVY); text(c, 'THE 4 PILLARS', 540, 592, 46, hexc(WHITE), 'anton', 'center')
        c.restore()
    ts = cue('01', '60')
    if t >= ts: K.stamp(c, 540, 1150, back(prog(t, ts, ts + 0.45)), 'UNDER', '60 SEC', rot=-4)

def p2(c, t):
    pillars(c, t); detail(c, t)
    td = cue('06', 'Diuretics')
    k = K.slide_in(c, t, td)
    if k:
        rrect(c, 90, 1150, 990, 1290, 22, '#EEE8D8', '#888888', 4)
        text(c, 'FUROSEMIDE', 540, 1210, 52, hexc('#555555'), 'anton', 'center')
        text(c, 'symptoms only · no survival benefit', 540, 1262, 36, hexc('#555555'), 'nbl', 'center')
        c.restore(); c.restore()
    K.big_stamp(c, t, cue('06', 'Thats the map'), "THAT'S THE MAP", y=1640)

E = K.DUR + 1
K.PAGES = [('p1', 0.0, S0('02') - 0.3, p1), ('p2', S0('02') - 0.3, E, p2)]
if __name__ == '__main__': K.main()
