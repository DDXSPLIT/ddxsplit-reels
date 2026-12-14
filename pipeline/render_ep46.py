"""DDx Split ep46 - S2 splitting in under 60 seconds: map with drawn A2/P2 strips for breathing in vs out."""
import math, skia
import mapkit as K
from mapkit import hexc, prog, eout, back, paint, text, rrect, chip, NAVY, RED, INK, YEL, WHITE, W
K.setup(46)
cue, S0, S1 = K.cue, K.S0, K.S1
K.ROOT = 'WHEN DOES S2 SPLIT?'
K.BR = [('PHYSIOLOGIC', 'on breathing in', K.GREEN), ('WIDE', 'always split', K.ORANGE), ('FIXED', 'never changes', K.BLUE), ('PARADOXICAL', 'on breathing out', K.CRIM)]
K.keys({'physiologic.': '#8FE3A8', 'normal.': '#8FE3A8', 'wide.': '#FFC07A', 'wide,': '#FFC07A', 'fixed.': '#9CC3FF', 'fixed,': '#9CC3FF', 'paradoxical.': '#FF8A7A', 'paradoxical.': '#FF8A7A',
        'map.': K.R.CAP_YEL, 'in,': K.R.CAP_YEL, 'out.': K.R.CAP_YEL, 'out,': K.R.CAP_YEL, 'in.': K.R.CAP_YEL, 'defect.': K.R.CAP_YEL})
A2C, P2C = '#E0473C', '#3D7FD6'

def strip(c, t, x, y, w, gap, p2first=False, label='', t0=0.0, col=INK):
    """phonocardiogram strip: S1, then A2 + P2 (gap px apart). A cursor sweeps once per 1.4 s."""
    rrect(c, x - 16, y - 120, x + w + 16, y + 84, 18, '#0F1B3D')
    text(c, label, x + 4, y - 78, 36, hexc(YEL), 'anton')
    c.drawLine(x, y, x + w, y, paint(hexc('#3A5299'), 'stroke', 2))
    def bar(px, hh, cc): c.drawRect(skia.Rect.MakeLTRB(px - 6, y - hh, px + 6, y + hh), paint(hexc(cc)))
    s1 = x + 0.16 * w; s2 = x + 0.58 * w
    bar(s1, 54, '#E8E8E8'); text(c, 'S1', s1, y + 66, 28, hexc('#9AA4C0'), 'nbl', 'center')
    if gap <= 2:
        bar(s2, 48, '#E8E8E8'); text(c, 'single S2', s2, y + 66, 28, hexc('#9AA4C0'), 'nbl', 'center')
    else:
        a, p = (s2 + gap, s2) if p2first else (s2, s2 + gap)
        bar(a, 48, A2C); bar(p, 40, P2C)
        text(c, 'A2', a, y + 68, 30, hexc(A2C), 'anton', 'center'); text(c, 'P2', p, y + 68, 30, hexc(P2C), 'anton', 'center')
        l, r = min(a, p), max(a, p)
        c.drawLine(l, y - 62, r, y - 62, paint(hexc(YEL), 'stroke', 4)); c.drawLine(l, y - 68, l, y - 56, paint(hexc(YEL), 'stroke', 4)); c.drawLine(r, y - 68, r, y - 56, paint(hexc(YEL), 'stroke', 4))
    ph = ((t - t0) % 1.4) / 1.4
    cx = x + w * ph
    c.drawLine(cx, y - 70, cx, y + 44, paint(hexc(WHITE, 0.35), 'stroke', 3))

def branch_page(i, sec, gin, gout, p2first, notes, chips, in_cue, out_cue, order='inout'):
    nm, sub, col = K.BR[i]
    def page(c, t):
        K.minimap(c, i, t, S0(sec) - 0.2)
        t0 = cue(sec, nm.capitalize())
        if K.card(c, t, t0, 560, 660, col, nm, notes[0]):
            rows = [('BREATHE IN', gin, in_cue), ('BREATHE OUT', gout, out_cue)]
            if order == 'outin': rows = rows[::-1]
            for j, (lab, g, tc) in enumerate(rows):
                k = eout(prog(t, tc, tc + 0.35))
                if k > 0:
                    c.saveLayerAlpha(None, int(255 * k)); strip(c, t, 150, 820 + j * 260, 780, g, p2first, lab, tc, col); c.restore()
            c.restore(); c.restore()
        for j, (lab, tc) in enumerate(chips):
            chip(c, t, tc, 540 if len(chips) == 1 else 300 + j * 480, 1330, lab, col, 56)
    return page

def p1(c, t):
    K.title(c, 'S2 SPLITTING', 330, 150, NAVY, 0.2, t)
    K.title(c, '4 PATTERNS · ONE MAP', 440, 70, RED, 0.6, t)
    strip(c, t, 150, 740, 780, 70, False, 'S2 = A2 + P2', 0.0)
    tq = cue('01', 'when')
    k = back(prog(t, tq, tq + 0.4))
    if t >= tq and k > 1e-3:
        c.save(); c.translate(W / 2, 1000); c.scale(k, k); K.R.pill(c, 0, 0, 'WHEN DOES IT SPLIT?', 62, NAVY, WHITE, 'anton', h=104); c.restore()
    ts = cue('01', '60')
    if t >= ts: K.stamp(c, 540, 1230, back(prog(t, ts, ts + 0.45)), 'UNDER', '60 SEC', rot=-4)

p2 = branch_page(0, '02', 70, 0, False, ['splits in, closes out · normal'], [('NORMAL', cue('02', 'Totally'))], cue('02', 'breathe in'), cue('02', 'breathe out'))
p3 = branch_page(1, '03', 115, 60, False, ['split all the time · wider in'], [('RBBB', cue('03', 'right bundle')), ('PULMONIC STENOSIS', cue('03', 'pulmonic'))],
                 cue('03', 'even wider'), cue('03', 'split all'), order='inout')
p4 = branch_page(2, '04', 80, 80, False, ['same split in and out'], [('ASD', cue('04', 'atrial septal'))], cue('04', 'Fixed') + 0.5, cue('04', 'Fixed') + 0.9)
p5 = branch_page(3, '05', 0, 75, True, ['splits out, closes in · P2 first'], [('LBBB', cue('05', 'left bundle')), ('AORTIC STENOSIS', cue('05', 'aortic'))],
                 cue('05', 'closes'), cue('05', 'breathe out'), order='outin')

def p6(c, t):
    K.summary(c, t, K.PAGES[5][1], [['breathe in', 'normal'], ['always', 'RBBB · PS'], ['never changes', 'ASD'], ['breathe out', 'LBBB · AS']], y0=590, size=36, gap=52)
    K.maptag(c, t, '06')

E = K.DUR + 1
K.PAGES = [('p1', 0.0, S0('02') - 0.3, p1), ('p2', S0('02') - 0.3, S0('03') - 0.3, p2), ('p3', S0('03') - 0.3, S0('04') - 0.3, p3),
           ('p4', S0('04') - 0.3, S0('05') - 0.3, p4), ('p5', S0('05') - 0.3, S0('06') - 0.3, p5), ('p6', S0('06') - 0.3, E, p6)]
if __name__ == '__main__': K.main()
