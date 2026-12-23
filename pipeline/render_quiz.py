"""Name That Sound quiz reel: real clip plays first with 4 options, comment prompt, replay, hint, countdown, reveal, follow."""
import os, json, math, skia
import mapkit as K
from mapkit import hexc, prog, eout, back, paint, text, rrect, chip, NAVY, RED, INK, YEL, WHITE, W
import render_ep42 as SND
import quiz_eps as Q
N = int(os.environ['QN']); E = Q.EPS[N]
K.setup(N, tail=0.9)
cue, S0, S1 = K.cue, K.S0, K.S1
D = json.load(open(f'timing_ep{N}_voice.json'))
SND.CL = K.CL; ENV = json.load(open('env_quiz.json')); SND.ENV = dict(ENV, hook=ENV[E['clip']])
CRED = {'pert': 'Dougjenkinson · CC BY-SA 4.0', 'stridor': 'James Heilman, MD · CC BY-SA 3.0', 'crackles': 'James Heilman, MD · CC BY-SA 3.0',
        'wheeze': 'James Heilman, MD; Natural Phi · CC BY-SA 3.0', 'afib': 'James Heilman, MD · CC BY-SA 3.0',
        'as': 'Kudriavtsev, Polyshchuk, Roy · CC BY 2.0', 'still': 'Kudriavtsev, Polyshchuk, Roy · CC BY 2.0',
        'infant': 'Huckelberry A. Finne · public domain', 'sbo': 'James Heilman, MD · CC BY-SA 3.0', 'brady': 'Athletearrhythmia · CC0',
        'normal': 'James Heilman, MD · CC0', 'bruit': 'James Heilman, MD · CC BY-SA 3.0', 'tachy': 'ezwa · public domain', 'mvp': 'EmilyHopeS · CC BY-SA 4.0'}
GREEN = K.GREEN; LET = 'ABCD'; COLS = ['#2E6FB7', '#D9822B', '#6A4FB3', '#C8322B']
PZ = D['pause']; T_REV = S0('03'); T_END4 = S0('04')
K.keys({'a,': K.R.CAP_YEL, 'b,': K.R.CAP_YEL, 'c,': K.R.CAP_YEL, 'd.': K.R.CAP_YEL, 'hint:': K.R.CAP_YEL, 'comment': K.R.CAP_YEL})
for w in E['answer'].lower().split(): K.keys({w: '#8FE3A8', w + '.': '#8FE3A8', w + ',': '#8FE3A8'})

def header(c, t):
    rrect(c, 300, 250, 780, 330, 40, NAVY)
    text(c, f'NAME THAT SOUND #{E["n"]}', 540, 306, 48, hexc(WHITE), 'anton', 'center')
    sub = E.get('sub') or ('HARMLESS OR DANGEROUS?' if N == 59 else 'CAN YOU NAME IT IN 3 SECONDS?')
    text(c, sub, 540, 410, 66, hexc(RED), 'anton', 'center')

def trace_panel(c, t):
    y = 470
    rrect(c, 90, y, 990, y + 260, 30, '#0F1B3D')
    key = 'hook' if t < K.CL[E['clip']]['t0'] - 0.3 else E['clip']
    in_pause = PZ['t0'] <= t < PZ['t0'] + PZ['d']
    on = False if in_pause else SND.trace(c, t, key, 140, y + 140, 800, 70)
    if t < 0.3 or on:
        s = 1 + 0.05 * math.sin(t * 9)
        c.save(); c.translate(W / 2, y + 40); c.scale(s, s); rrect(c, -150, -30, 150, 30, 30, YEL)
        text(c, 'SOUND ON' if key == 'hook' else 'LISTEN AGAIN', 0, 15, 40, hexc(NAVY), 'anton', 'center'); c.restore()
    text(c, CRED[E['clip']] + ' · Wikimedia Commons', 960, y + 245, 19, hexc(WHITE, 0.55), 'nb', 'right')
    if t >= T_REV:
        k = back(prog(t, T_REV, T_REV + 0.45))
        if k > 1e-3:
            c.save(); c.translate(W / 2, y + 130); c.scale(k, k); c.rotate(-3)
            f = K.R.font('anton', 92); s = 92
            while f.measureText(E['answer']) > 820: s -= 4; f = K.R.font('anton', s)
            w = f.measureText(E['answer']) / 2 + 50
            rrect(c, -w, -s * 0.85, w, s * 0.85, 26, GREEN); text(c, E['answer'], 0, s * 0.36, s, hexc(WHITE), 'anton', 'center'); c.restore()

def options(c, t):
    y0 = 780
    for i, o in enumerate(E['options']):
        k = eout(prog(t, 0.15 + i * 0.12, 0.5 + i * 0.12))
        if k <= 0: continue
        y = y0 + i * 118; right = i == E['correct']
        rev = eout(prog(t, T_REV + 0.2, T_REV + 0.6))
        a = 1 - rev * (0 if right else 0.7)
        c.save(); c.translate((1 - k) * 60, 0); c.saveLayerAlpha(None, int(255 * k * a))
        fill = GREEN if (right and rev > 0) else WHITE
        rrect(c, 110, y, 970, y + 98, 49, fill, GREEN if (right and rev > 0) else COLS[i], 5)
        c.drawCircle(170, y + 49, 36, paint(hexc(WHITE if (right and rev > 0) else COLS[i])))
        text(c, LET[i], 170, y + 66, 46, hexc(GREEN if (right and rev > 0) else WHITE), 'anton', 'center')
        text(c, o, 230, y + 66, 46, hexc(WHITE if (right and rev > 0) else INK), 'anton')
        if right and rev > 0.5:
            pth = skia.Path(); pth.moveTo(905, y + 50); pth.lineTo(925, y + 70); pth.lineTo(955, y + 30); c.drawPath(pth, paint(hexc(WHITE), 'stroke', 9))
        c.restore(); c.restore()

def lower(c, t):
    y = 1290
    # comment prompt during sec 01 + replay
    tc = cue('01', 'Comment')
    if tc <= t < S0('02') - 0.2:
        k = back(prog(t, tc, tc + 0.4))
        if k > 1e-3: c.save(); c.translate(W / 2, y + 40); c.scale(k, k); rrect(c, -330, -45, 330, 45, 45, YEL); text(c, 'COMMENT A, B, C OR D', 0, 17, 46, hexc(NAVY), 'anton', 'center'); c.restore()
    if S0('02') - 0.2 <= t < PZ['t0']:
        k = eout(prog(t, S0('02') - 0.2, S0('02') + 0.2))
        c.saveLayerAlpha(None, int(255 * k)); rrect(c, 110, y, 970, y + 90, 24, '#FFF4CC', '#E0B400', 4)
        text(c, 'HINT: ' + E['hint'][0] + ' · ' + E['hint'][1], 540, y + 58, 36, hexc(INK), 'nbl', 'center'); c.restore()
    if PZ['t0'] <= t < PZ['t0'] + PZ['d']:
        left = PZ['t0'] + PZ['d'] - t; n = max(1, math.ceil(left / (PZ['d'] / 3)))
        c.drawCircle(540, 600, 90, paint(hexc(RED))); text(c, str(n), 540, 645, 126, hexc(WHITE), 'anton', 'center')
        rrect(c, 190, y - 5, 890, y + 80, 40, RED); text(c, 'LOCK IN YOUR ANSWER', 540, y + 56, 48, hexc(WHITE), 'anton', 'center')
    if T_REV <= t < T_END4 - 0.1:
        for j, p in enumerate(E['points']):
            tj = T_REV + 0.9 + j * 1.4; k = eout(prog(t, tj, tj + 0.3))
            if k > 0: c.saveLayerAlpha(None, int(255 * k)); text(c, '• ' + p, 540, y - 8 + j * 44, 34, hexc(INK), 'nbl', 'center'); c.restore()
    if t >= T_END4:
        nxt = 'MORE' if (N == 59 or E.get('last')) else f'#{E["n"] + 1}'
        K.big_stamp(c, t, T_END4, f'FOLLOW FOR {nxt}', y=y + 60, size=70)

def page(c, t):
    header(c, t); trace_panel(c, t); options(c, t); lower(c, t)

K.PAGES = [('p', 0.0, K.DUR + 1, page)]
if __name__ == '__main__': K.main()
