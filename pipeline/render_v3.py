import skia, json, math, subprocess, sys, re, os
import render_light as R
from render_light import (hexc, clamp, prog, ease, eout, back, lerp, paint, font, tw, text, pop, arrow_up,
                          card, pill, box, vline, adh_badge, gate, drop, header)
import render_v2 as V

W, H, FPS = 1080, 1920, 30
PAPER, BG, NEU, TEAL, CORAL, YEL, YEL_T = R.PAPER, R.BG, R.NEU, R.TEAL, R.CORAL, R.YEL, R.YEL_T
PP = '#5B57D1'
SHORT = os.environ.get('DDX_SHORT') == '1'
D = json.load(open('timing_short.json' if SHORT else 'timing_v3.json'))
WORDS, SECS = D['words'], {s['sec']: s for s in D['secs']}
def S0(s): return SECS[s]['t0']
def S1(s): return SECS[s]['t1']
def norm(w): return re.sub(r"[^a-z0-9-]", '', w.lower())
ALIAS = {('01', 'every exam'): ('mix up', 0.5), ('02', 'ADH tells'): ('ADH adds', 0), ('02', 'aquaporin-2'): ('water channels', 0.5),
         ('02', 'each of these'): ('pulled back', 0.15), ('03', 'low sodium'): ('Sodium is low', 0), ('03', 'usually above 100'): ('above 100', 0),
         ('04', 'usually under 300'): ('under 300', 0), ('04', 'isnt being made'): ('missing', 0), ('05', 'works perfectly'): ('works fine', 0),
         ('05', 'drinking too much'): ('drinks too much', 0), ('05', 'dilute urine'): ('urine is dilute', 0), ('05', 'ADH switches off'): ('ADH shuts off', 0),
         ('06', 'gate stuck open'): ('gate is stuck open', 0), ('06', 'gate stuck shut'): ('stuck shut', 0), ('06', 'working gate'): ('or the tap', 0),
         ('06', 'tap left on'): ('left on', 0), ('06', 'And heres a trick'): ('Heres a trick', 0),
         ('06', 'Primary polydipsia breaks'): ('In primary polydipsia', 0), ('06', 'breaks'): ('In primary polydipsia', 0)}
def cue(sec, phrase, off=0.0):
    if SHORT and (sec, phrase) in ALIAS: phrase, o2 = ALIAS[(sec, phrase)]; off += o2
    toks = [norm(x) for x in phrase.split()]
    ws = [w for w in WORDS if w['sec'] == sec]
    for i in range(len(ws) - len(toks) + 1):
        if all(norm(ws[i + j]['w']) == toks[j] for j in range(len(toks))): return ws[i]['t0'] + off
    raise KeyError(f'{sec}: {phrase}')

# ---- key times
LAST = '06' if SHORT else '10'
T_END = S1(LAST) + (0.6 if SHORT else 1.2)
DUR = round(T_END + (2.7 if SHORT else 3.6), 2)
T_LENS = cue('02', 'collecting duct')
T_ZOOM = cue('02', 'ADH tells')
T_WIDE = cue('02', 'water channels')
T_GATE = cue('02', 'aquaporin-2')
T_SPLIT3 = cue('02', 'each of these')
T_FREEZE = S0('06')
T_CHIME = cue('06', 'split')
T_MIRROR = cue('06', 'And heres a trick')
# patch the shared lane module so drops / gates follow this timeline
V.P = {'k3': {'t0': T_GATE + 0.2}, 'k2': {'t0': T_LANS if False else T_LENS + 0.4}}
V.T_SHUT_D = cue('04', 'stuck shut', 0.5)
V.T_TAP = cue('05', 'drinking too much', 0.3)
V.T_CLOSE_P = cue('05', 'ADH switches off', 0.4)
T_ADH_ON, T_DI_OFF, T_PP_OFF = cue('03', 'too much ADH'), cue('04', 'isnt being made'), cue('05', 'ADH switches off')
if SHORT:   # every lane shows its end state as soon as the three lanes split apart
    V.T_SHUT_D = T_SPLIT3 + 0.95; V.T_CLOSE_P = T_SPLIT3 + 0.95; V.T_TAP = T_SPLIT3 + 1.25
    T_ADH_ON = T_DI_OFF = T_PP_OFF = T_SPLIT3 + 0.95
SCENES = [('intro', 0.0, S0('02') - 0.3), ('kidney', S0('02') - 0.3, T_WIDE - 0.1), ('lanes', T_WIDE - 0.55, T_MIRROR - 0.3),
          ('mirror', T_MIRROR - 0.3, S0('07') - 0.3), ('test', S0('07') - 0.3, S0('08') - 0.3), ('stems', S0('08') - 0.3, S0('09') - 0.3),
          ('treat', S0('09') - 0.3, S0('10') - 0.3), ('case', S0('10') - 0.3, T_END), ('end', T_END, DUR + 1)] if not SHORT else \
         [('intro', 0.0, S0('02') - 0.3), ('kidney', S0('02') - 0.3, T_WIDE - 0.1), ('lanes', T_WIDE - 0.55, T_MIRROR - 0.3),
          ('mirror', T_MIRROR - 0.3, T_END), ('end', T_END, DUR + 1)]
XF = 0.35
COLS = V.COLS
ICON = skia.Image.open('icon_ddx_split.png')
SAMP = skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear)
def bk(t, tt, d=0.4): return back(prog(t, tt, tt + d))
def ek(t, tt, d=0.35): return eout(prog(t, tt, tt + d))

# ------------------------------------------------------------------ intro
def scene_intro(c, t):
    k1, k2, k3 = bk(t, cue('01', 'SIADH')), bk(t, cue('01', 'DI')), bk(t, cue('01', 'primary'))
    shake = 0.0
    sp = prog(t, cue('01', 'mix up'), cue('01', 'mix up') + 0.6)
    if 0 < sp < 1: shake = math.sin(sp * math.pi * 6) * 10 * (1 - sp)
    pop(c, W / 2 + shake, 330, k1, lambda: text(c, 'SIADH', 0, 0, 120, hexc(TEAL), 'sg', 'center'))
    pop(c, W / 2 - shake, 450, k2, lambda: (text(c, 'vs', -110, 0, 64, hexc(NEU), 'sg', 'center'), text(c, 'DI', 40, 0, 110, hexc(CORAL), 'sg', 'center')))
    pop(c, W / 2 + shake, 560, k3, lambda: (text(c, 'vs Primary', 0, 0, 70, hexc(PP), 'sg', 'center'), text(c, 'Polydipsia', 0, 76, 70, hexc(PP), 'sg', 'center')))
    kk = bk(t, 0.15, 0.5)
    if kk > 0:
        c.save(); c.translate(540, 1000); c.scale(0.58 * kk, 0.58 * kk); c.translate(-560, -900)
        bounce = math.sin(max(0, t - cue('01', 'sort them')) * 9) * 14 * max(0, 1 - (t - cue('01', 'sort them')) / 0.7) if t > cue('01', 'sort them') else 0
        c.translate(0, -abs(bounce)); V.draw_kidney(c, t, 1.0); c.restore()
    tg = ek(t, cue('01', 'every exam'))
    if tg > 0:
        c.saveLayerAlpha(None, int(255 * tg)); pill(c, W / 2, 1290, 'STEP 1  ·  STEP 2 CK  ·  SHELF', 28, YEL, PAPER); c.restore()
    if SHORT:
        sk = bk(t, cue('01', '60 seconds'), 0.45)
        def stamp():
            c.rotate(-9)
            c.drawRoundRect(skia.Rect.MakeLTRB(-150, -78, 150, 78), 22, 22, paint(hexc(CORAL)))
            c.drawRoundRect(skia.Rect.MakeLTRB(-138, -66, 138, 66), 16, 16, paint(hexc('#FFFFFF', 0.9), 'stroke', 4))
            text(c, 'UNDER', 0, -18, 30, hexc('#FFFFFF'), 'ins', 'center', spacing=6)
            text(c, '60 SEC', 0, 42, 62, hexc('#FFFFFF'), 'sg', 'center')
        pop(c, 850, 900, sk, stamp)

# ------------------------------------------------------------------ kidney zoom
def scene_kidney(c, t):
    lens = eout(prog(t, T_LENS - 0.2, T_LENS + 0.7))
    zoom = ease(prog(t, T_ZOOM, T_WIDE + 0.05))
    kin = bk(t, S0('02') - 0.3, 0.45)
    c.save(); c.translate(560, 900); s = kin * lerp(1.0, 0.85, lens); c.scale(s, s); c.translate(-560, -900)
    V.draw_kidney(c, t, (1 - 0.65 * lens) * (1 - zoom)); c.restore()
    ka = 1 - lens
    if ka > 0:
        c.saveLayerAlpha(None, int(255 * ka)); pill(c, 560, 520, 'KIDNEY', 36, CORAL); c.restore()
    if lens > 0:
        LC, LR = V.LENS_C, V.LENS_R
        cx = lerp(720, LC[0], lens); cy = lerp(760, LC[1], lens); r = lerp(20, LR, lens)
        c.save(); c.clipRect(skia.Rect.MakeLTRB(0, 180, W, H))
        if zoom > 0:
            fx, fy = LC[0] + 150, LC[1] + 40; z = lerp(1, 3.2, zoom)
            c.translate(fx, fy); c.scale(z, z); c.translate(-fx, -fy)
        c.saveLayerAlpha(None, int(255 * (1 - ease(prog(t, T_WIDE - 0.7, T_WIDE - 0.05)))))
        c.drawCircle(cx, cy, r + 10, paint(hexc('#14213A', 0.18), blur=14)); c.drawCircle(cx, cy, r, paint(hexc('#FFFFFF')))
        c.save(); clip = skia.Path(); clip.addCircle(cx, cy, r); c.clipPath(clip, doAntiAlias=True)
        c.translate(cx, cy); c.scale(r / LR, r / LR)
        hl = ease(prog(t, T_LENS + 0.4, T_LENS + 0.8)) * (1 - ease(prog(zoom, 0, 0.25)))
        V.nephron(c, t, hl); c.restore()
        c.drawCircle(cx, cy, r, paint(hexc(PAPER), 'stroke', 8)); c.restore(); c.restore()
        la = lens * (1 - zoom)
        if la > 0:
            c.saveLayerAlpha(None, int(255 * la)); pill(c, 540, 430, 'ONE NEPHRON', 32, YEL, PAPER); c.restore()

# ------------------------------------------------------------------ lanes
READ = [
    [('Gate stuck OPEN', cue('03', 'stuck open'), TEAL, 28, 'sg'), ('Serum Na: LOW', cue('03', 'low sodium'), TEAL, 23, 'inb'),
     ('Urine osm > 100', cue('03', 'usually above 100'), PAPER, 23, 'ins'), ('Urine Na > 30', cue('03', 'urine sodium'), PAPER, 23, 'ins'),
     ('Euvolemic', cue('03', 'euvolemic'), PAPER, 23, 'ins')],
    [('Gate stuck SHUT', cue('04', 'stuck shut'), CORAL, 28, 'sg'), ('Central: no ADH made', cue('04', 'thats central'), PAPER, 23, 'ins'),
     ('Nephro: ADH ignored', cue('04', 'thats nephrogenic'), PAPER, 23, 'ins'), ('Urine osm < 300', cue('04', 'usually under 300'), PAPER, 23, 'ins'),
     ('Na: high-normal', cue('04', 'high-normal'), CORAL, 23, 'inb')],
    [('Gate works fine', cue('05', 'works perfectly'), PP, 28, 'sg'), ('Drinks too much', cue('05', 'drinking too much'), PAPER, 23, 'ins'),
     ('Urine: dilute, litres', cue('05', 'dilute urine'), PAPER, 23, 'ins'), ('Na: low-normal', cue('05', 'low-normal'), PP, 23, 'inb')]]

def readout(c, x0, rows, t):
    y = 1170
    for i, (s, tt, colr, size, face) in enumerate(rows):
        k = ek(t, tt)
        if k > 0: text(c, s, x0 + 18 + (1 - k) * 14, y, size, hexc(colr, k), face)
        y += 40 if i == 0 else 33

def lane_title(c, t):
    k = ek(t, T_WIDE - 0.3, 0.45)
    if t < T_SPLIT3:
        text(c, 'Where it all happens', W / 2, 330, 52, hexc(PAPER, k), 'sg', 'center')
        text(c, 'ADH  >  V2 receptor  >  aquaporin-2 gate', W / 2, 392, 30, hexc(NEU, k), 'ins', 'center')
    else:
        k2 = ek(t, T_SPLIT3)
        text(c, 'One gate.', W / 2, 320, 54, hexc(PAPER, k2), 'sg', 'center')
        f = font('sg', 44); segs = [('Three ', PAPER), ('ways ', PAPER), ('to break it.', CORAL)]
        x = W / 2 - sum(f.measureText(s) for s, _ in segs) / 2
        for s, cc in segs: c.drawString(s, x, 385, f, paint(hexc(cc, k2))); x += f.measureText(s)

def scene_lanes(c, t):
    tf = min(t, T_FREEZE); frozen = t >= T_FREEZE
    if not frozen: lane_title(c, t)
    sp = ease(prog(t, T_SPLIT3, T_SPLIT3 + 0.9))
    gate_open = ease(prog(t, T_GATE, T_GATE + 0.5))
    if sp <= 0:
        x0, x1 = V.WIDE['x0'], V.WIDE['x1']
        cx = V.lane(c, x0, x1, YEL_T, t, tf, gate_open, 3, False)
        adh_in = ease(prog(t, T_ZOOM + 0.6, T_GATE - 0.1))
        if adh_in > 0: adh_badge(c, lerp(x1 + 80, x1 - 60, adh_in), (V.CEL1 + V.VES1) / 2, YEL, glow=0.5, s=0.75)
        gate(c, cx, gate_open)
        k = ek(t, cue('02', 'pulled back'))
        if k > 0:
            text(c, 'ADH opens the water gate', 540, 1190, 32, hexc(PAPER, k), 'sg', 'center')
            text(c, 'water returns to the blood', 540, 1240, 28, hexc(NEU, k), 'ins', 'center')
        return
    sec_now = '03' if t < S0('04') - 0.3 else '04' if t < S0('05') - 0.3 else '05' if t < S0('06') - 0.3 else '06'
    if t < S0('03') - 0.3: acts = [1, 1, 1]
    elif sec_now == '06': acts = [1, 1, 1]
    else: acts = [1.0 if j == int(sec_now) - 3 else 0.55 for j in range(3)]
    opens = [gate_open, gate_open if t < V.T_SHUT_D else 1 - ease(prog(t, V.T_SHUT_D, V.T_SHUT_D + 0.25)),
             gate_open if t < V.T_CLOSE_P else 1 - ease(prog(t, V.T_CLOSE_P, V.T_CLOSE_P + 0.8))]
    pp_ = prog(t, V.T_SHUT_D, V.T_SHUT_D + 0.4); pulse = 1 + 0.18 * math.sin(pp_ * math.pi) if 0 < pp_ < 1 else 1.0
    for j in (1, 0, 2):
        col = COLS[j]
        x0 = lerp(V.WIDE['x0'], col['x0'], sp); x1 = lerp(V.WIDE['x1'], col['x1'], sp)
        a = (1.0 if j == 1 else ease(prog(t, T_SPLIT3, T_SPLIT3 + 0.4))) * (0.5 + 0.5 * acts[j] if not frozen else 1)
        c.saveLayerAlpha(None, int(255 * a))
        hl = 0.0 if frozen or acts[j] < 1 or sec_now == '06' or t < S0('03') - 0.3 else 1.0
        cx = V.lane(c, x0, x1, col['col'] if sp > 0.5 else YEL_T, t, tf, opens[j], j, frozen, hl=hl, label=sp > 0.6)
        bx, by = x1 - 42, (V.CEL1 + V.VES1) / 2
        if j == 0:
            on = ease(prog(t, T_ADH_ON, T_ADH_ON + 0.4))
            adh_badge(c, bx, by, TEAL, glow=on * ((0.6 + 0.4 * math.sin(tf * 6)) if not frozen else 1), s=0.6)
            if on > 0: text(c, 'ADH stuck ON', x1 - 14, V.CEL1 - 18, 20, hexc(TEAL, on), 'ins', 'right')
        elif j == 1:
            off = ease(prog(t, T_DI_OFF, T_DI_OFF + 0.4))
            adh_badge(c, bx, by, CORAL, off=off, s=0.6)
            if off > 0: text(c, 'no ADH effect', x1 - 14, V.CEL1 - 18, 20, hexc(CORAL, off), 'ins', 'right')
        else:
            off = ease(prog(t, T_PP_OFF, T_PP_OFF + 0.5))
            c.saveLayerAlpha(None, int(255 * (1 - 0.55 * off)))
            adh_badge(c, bx, by, R.lerp_col(PP, '#9AA5B8', off), s=0.6); c.restore()
            if off > 0: text(c, 'ADH off, correctly', x1 - 14, V.CEL1 - 18, 19, hexc(PP, off), 'ins', 'right')
            tk = back(prog(t, V.T_TAP - 0.3, V.T_TAP))
            if tk > 0: V.tap(c, x0 + 84, 930, tk)
        if not frozen: gate(c, cx, opens[j], pulse if j == 1 else 1.0)
        readout(c, x0, READ[j], t)
        c.restore()
    if frozen:
        k = ease(prog(t, T_FREEZE, T_FREEZE + 0.3))
        c.drawRect(skia.Rect.MakeLTRB(0, 450, W, 1350), paint(hexc(BG, 0.74 * k)))
        hcues = [cue('06', 'gate stuck open'), cue('06', 'gate stuck shut'), cue('06', 'working gate')]
        for j, (st, lab) in enumerate(((1.0, 'OPEN'), (0.0, 'SHUT'), (0.0, 'WORKS'))):
            hl = ease(prog(t, hcues[j], hcues[j] + 0.3)); sc = lerp(1.0, 1.22, eout(hl)); cxj = COLS[j]['x0'] + 160
            gate(c, cxj, st, sc, hl)
            text(c, lab, cxj, V.GATE_Y - 100, 32, hexc(COLS[j]['col'], hl), 'sg', 'center')
        V.tap(c, COLS[2]['x0'] + 84, 930, 1.0)
        tk = ease(prog(t, cue('06', 'tap left on'), cue('06', 'tap left on') + 0.3))
        r = skia.Rect.MakeLTRB(COLS[2]['x0'] + 4, 870, COLS[2]['x0'] + 124, 990)
        c.drawRoundRect(r, 20, 20, paint(hexc(YEL, 0.35 * tk), blur=16)); c.drawRoundRect(r, 20, 20, paint(hexc(YEL, tk), 'stroke', 5))
        text(c, 'TAP ON', COLS[2]['x0'] + 64, 1030, 28, hexc(PP, tk), 'sg', 'center')
        e = ease(prog(t, cue('06', 'tap left on'), T_CHIME - 0.03))
        ys, yb, gy = 1290, 1010, V.GATE_Y + 64
        paths = []
        stem = skia.Path(); stem.moveTo(W / 2, ys); stem.lineTo(W / 2, yb); paths.append((stem, clamp(e / 0.4)))
        for j in range(3):
            cxj = COLS[j]['x0'] + 160; p = skia.Path(); p.moveTo(W / 2, yb)
            if j == 1: p.lineTo(W / 2, gy + 10)
            else:
                ex = cxj + (40 if j == 0 else -40); p.cubicTo(W / 2, yb - 60, ex + (60 if j == 0 else -60), gy + 70, ex, gy)
            paths.append((p, clamp((e - 0.4) / 0.6)))
        for pth, frac in paths:
            if frac <= 0: continue
            pm = skia.PathMeasure(pth, False); out = skia.Path(); pm.getSegment(0, pm.getLength() * frac, out, True)
            c.drawPath(out, paint(hexc(YEL, 0.5), 'stroke', 18, blur=10)); c.drawPath(out, paint(hexc(YEL), 'stroke', 9))
        if e > 0.4: c.drawCircle(W / 2, yb, 15, paint(hexc(YEL)))
        tp = back(prog(t, T_CHIME, T_CHIME + 0.3))
        if t >= T_CHIME:
            c.save(); c.translate(W / 2, 350); c.scale(tp, tp)
            text(c, 'THE SPLIT', 0, 0, 96, hexc(YEL_T), 'sg', 'center', spacing=3); c.restore()
            text(c, 'Gate open  ·  Gate shut  ·  Tap on', W / 2, 415, 34, hexc(PAPER, ease(prog(t, T_CHIME + 0.2, T_CHIME + 0.5))), 'ins', 'center')
        else:
            text(c, 'So, which one is it?', W / 2, 340, 48, hexc(PAPER, k), 'sg', 'center')
        if T_CHIME <= t < T_CHIME + 0.12:
            c.drawRect(skia.Rect.MakeLTRB(0, 0, W, H), paint(hexc(YEL, 0.10 * (1 - (t - T_CHIME) / 0.12))))

# ------------------------------------------------------------------ mirror rule
def col_pill(c, j, y=534):
    col = COLS[j]; cx = col['x0'] + 160
    if j == 2: pill(c, cx, y, 'PRIMARY POLYDIPSIA', 21, col['col'], h=54, padx=16)
    else: pill(c, cx, y, col['name'], 40, col['col'])

def three_cards(c, k, acts=(1, 1, 1), y0=470, y1=1290):
    for j, col in enumerate(COLS):
        card(c, col['x0'], y0, col['x1'], y1, col['col'], a=k * (0.45 + 0.55 * acts[j]))
        if k > 0:
            c.saveLayerAlpha(None, int(255 * k * (0.5 + 0.5 * acts[j]))); col_pill(c, j, y0 + 64); c.restore()

def scene_mirror(c, t):
    s = T_MIRROR - 0.3
    header(c, t, s, 'THE MIRROR RULE', 'Read the urine, predict the blood')
    k = ek(t, s + 0.1, 0.4)
    t_pair = cue('06', 'In SIADH and DI'); t_pp = cue('06', 'Primary polydipsia breaks')
    three_cards(c, k, acts=(1, 1, 0.4 + 0.6 * ease(prog(t, t_pp - 0.2, t_pp + 0.2))))
    data = [(0, ('concentrated', False), ('diluted', 'Na low', True), t_pair), (1, ('dilute', True), ('concentrated', 'Na high', False), t_pair + 0.8),
            (2, ('dilute', True), ('diluted', 'Na low-normal', True), t_pp + 0.6)]
    for j, (uw, ud), (bw, bs, bd), tt in data:
        col = COLS[j]; cc = col['col']; cx = col['x0'] + 160
        for (label, y, word, sub, down, delay) in (('URINE', 720, uw, None, ud, 0), ('BLOOD', 1000, bw, bs, bd, 0.5)):
            kk = bk(t, tt + delay)
            def draw(label=label, word=word, sub=sub, down=down, cc=cc):
                text(c, label, 0, -70, 24, hexc(NEU), 'ins', 'center', spacing=3)
                arrow_up(c, 0, 20, 84, hexc(cc), down)
                text(c, word, 0, 126, 32, hexc(PAPER), 'sg', 'center')
                if sub: text(c, sub, 0, 166, 27, hexc(cc), 'ins', 'center')
            pop(c, cx, y, kk, draw)
    ml = ease(prog(t, cue('06', 'opposite'), cue('06', 'opposite') + 0.6))
    if ml > 0: c.drawLine(365, 520, 365, 520 + 740 * ml, paint(hexc(YEL), 'stroke', 5))
    bkk = ease(prog(t, cue('06', 'breaks'), cue('06', 'breaks') + 0.6))
    if bkk > 0:
        p = skia.Path(); p.moveTo(715, 520)
        for x, y in [(715, 700), (703, 760), (727, 820), (705, 880), (725, 940), (715, 1000), (715, 1260)]: p.lineTo(x, y)
        pm = skia.PathMeasure(p, False); out = skia.Path(); pm.getSegment(0, pm.getLength() * bkk, out, True)
        pn = paint(hexc(YEL), 'stroke', 5); pn.setPathEffect(skia.DashPathEffect.Make([18, 12], 0)); c.drawPath(out, pn)
    fk = bk(t, cue('06', 'both are dilute'))
    if fk > 0: pop(c, COLS[2]['x0'] + 160, 1232, fk, lambda: pill(c, 0, 0, 'BOTH DILUTE', 28, PP))
    if ml > 0.9:
        a = ease(prog(t, cue('06', 'opposite') + 0.7, cue('06', 'opposite') + 1.1))
        c.drawRoundRect(skia.Rect.MakeLTRB(130, 1206, 600, 1258), 26, 26, paint(hexc(YEL, a)))
        text(c, 'mirror images', 365, 1242, 28, hexc(PAPER, a), 'sg', 'center')

# ------------------------------------------------------------------ water deprivation test
def scene_test(c, t):
    s = S0('07') - 0.3
    header(c, t, s, 'DI OR POLYDIPSIA?', 'Both make dilute urine')
    box(c, W / 2, 540, 560, 100, 'Water deprivation test', None, YEL_T, bk(t, cue('07', 'water deprivation test')), fill='#FFF4D6')
    tp, td = cue('07', 'In primary polydipsia it'), cue('07', 'In DI it stays')
    lk = ease(prog(t, tp - 0.1, tp + 0.2))
    if lk > 0:
        p = skia.Path(); p.moveTo(W / 2, 590); p.lineTo(W / 2, 620); p.lineTo(270, 620); p.lineTo(270, 680); c.drawPath(p, paint(hexc(PP, lk), 'stroke', 4))
    box(c, 270, 740, 420, 110, 'Concentrates', 'urine osm rises', PP, bk(t, tp))
    vline(c, 270, 795, 850, PP, ease(prog(t, tp + 0.5, tp + 0.7)))
    box(c, 270, 915, 420, 120, 'PRIMARY', 'polydipsia', PP, bk(t, tp + 0.6), fill='#ECEBFB', tcol=PP)
    rk = ease(prog(t, td - 0.1, td + 0.2))
    if rk > 0:
        p = skia.Path(); p.moveTo(W / 2, 620); p.lineTo(810, 620); p.lineTo(810, 680); c.drawPath(p, paint(hexc(CORAL, rk), 'stroke', 4))
    box(c, 810, 740, 420, 110, 'Stays dilute', 'no concentration', CORAL, bk(t, td))
    tdz = cue('07', 'Then give desmopressin')
    vline(c, 810, 795, 850, CORAL, ease(prog(t, td + 0.5, td + 0.7)))
    box(c, 810, 915, 420, 120, 'DI', 'now give desmopressin', CORAL, bk(t, td + 0.6), fill='#FDECEA', tcol=CORAL)
    tc, tn = cue('07', 'thats central'), cue('07', 'thats nephrogenic')
    bkk = ease(prog(t, tdz, tdz + 0.3))
    if bkk > 0:
        p = skia.Path(); p.moveTo(810, 975); p.lineTo(810, 1010); p.lineTo(690, 1010); p.lineTo(690, 1060); c.drawPath(p, paint(hexc(TEAL, bkk), 'stroke', 4))
        q = skia.Path(); q.moveTo(810, 1010); q.lineTo(930, 1010); q.lineTo(930, 1060); c.drawPath(q, paint(hexc(CORAL, bkk), 'stroke', 4))
    for cx, tt, l1, l2, cc in ((690, tc - 1.2, 'Concentrates', 'CENTRAL', TEAL), (930, tn - 1.0, 'No change', 'NEPHROGENIC', CORAL)):
        kk = bk(t, tt)
        if kk > 0:
            c.saveLayerAlpha(None, int(255 * clamp(kk)))
            card(c, cx - 114, 1060, cx + 114, 1200, cc, fill='#FFFFFF', rr=18, sw=3)
            text(c, l1, cx, 1112, 25, hexc(PAPER), 'ins', 'center')
            text(c, l2, cx, 1164, 27 if l2 == 'CENTRAL' else 24, hexc(cc), 'sg', 'center'); c.restore()
    fk = ek(t, tn + 0.8)
    if fk > 0: text(c, 'Deprivation finds polydipsia. Desmopressin localizes DI.', W / 2, 1290, 25, hexc(NEU, fk), 'ins', 'center')

# ------------------------------------------------------------------ stems + treatment
def wrap(s, size, face, maxw):
    words, lines, line = s.split(' '), [], []
    for w in words:
        tst = ' '.join(line + [w])
        if tw(tst, size, face) > maxw and line: lines.append(' '.join(line)); line = [w]
        else: line.append(w)
    lines.append(' '.join(line)); return lines

def item_list(c, col, items, t, act, y=600, size=27):
    for tt, name, tag in items:
        kk = ek(t, tt - 0.05)
        lines = wrap(name, size, 'sg', 260); hgt = 46 + 31 * len(lines)
        if kk > 0:
            c.saveLayerAlpha(None, int(255 * kk * (0.6 + 0.4 * act)))
            card(c, col['x0'] + 16, y, col['x1'] - 16, y + hgt, None, fill='#EEF2F8', rr=18)
            for li, ln in enumerate(lines): text(c, ln, col['x0'] + 34, y + 36 + li * 31, size, hexc(PAPER), 'sg')
            text(c, tag, col['x0'] + 34, y + 34 + len(lines) * 31, 21, hexc(col['col']), 'ins'); c.restore()
        y += hgt + 12

def scene_stems(c, t):
    s = S0('08') - 0.3
    header(c, t, s, 'STEM CLUES', 'What the question will mention')
    ta, tb, tcc = cue('08', 'For SIADH'), cue('08', 'For DI'), cue('08', 'And for primary')
    act = [1.0 if t < tb - 0.2 else 0.5, 1.0 if tb - 0.2 <= t < tcc - 0.2 else 0.5, 1.0 if t >= tcc - 0.2 else 0.5]
    if t < ta - 0.2: act = [1, 1, 1]
    three_cards(c, ek(t, s + 0.1, 0.4), act)
    item_list(c, COLS[0], [(cue('08', 'small cell'), 'Small cell lung cancer', 'smoker · ectopic ADH'), (cue('08', 'SSRI'), 'New SSRI', 'drug'),
                           (cue('08', 'carbamazepine'), 'Carbamazepine', 'drug'), (cue('08', 'head injury'), 'Head injury', 'CNS'),
                           (cue('08', 'pneumonia'), 'Pneumonia', 'lung')], t, act[0])
    item_list(c, COLS[1], [(cue('08', 'long-term lithium'), 'Long-term lithium', 'nephrogenic'), (cue('08', 'high calcium'), 'High calcium', 'nephrogenic'),
                           (cue('08', 'pituitary surgery'), 'Pituitary surgery', 'central')], t, act[1])
    item_list(c, COLS[2], [(cue('08', 'schizophrenia'), 'Schizophrenia', 'psychogenic'), (cue('08', 'cant stop'), "Can't stop drinking water", 'compulsive')], t, act[2])

def scene_treat(c, t):
    s = S0('09') - 0.3
    header(c, t, s, 'NEXT BEST STEP', 'What the answer choices want')
    three_cards(c, ek(t, s + 0.1, 0.4))
    cx0, cx1, cx2 = (COLS[j]['x0'] + 160 for j in range(3))
    box(c, cx0, 680, 286, 110, 'Fluid', 'restriction · first line', TEAL, bk(t, cue('09', 'fluid restriction')))
    th = cue('09', 'hypertonic saline')
    vline(c, cx0, 740, 820, TEAL, ease(prog(t, th - 0.3, th)))
    box(c, cx0, 890, 286, 120, 'Seizing?', 'hypertonic saline', TEAL, bk(t, th))
    wk = bk(t, cue('09', 'correct the sodium'))
    if wk > 0:
        def warn():
            card(c, -143, -66, 143, 66, YEL_T, fill='#FFF4D6', rr=18)
            text(c, 'Correct Na', 0, -14, 28, hexc(YEL_T), 'sg', 'center'); text(c, 'slowly', 0, 18, 28, hexc(YEL_T), 'sg', 'center')
            text(c, 'osmotic demyelination', 0, 50, 19, hexc(PAPER, 0.8), 'ins', 'center')
        pop(c, cx0, 1080, wk, warn)
    box(c, cx1, 680, 286, 110, 'Central', 'desmopressin', CORAL, bk(t, cue('09', 'For central')))
    box(c, cx1, 830, 286, 120, 'Nephrogenic', 'thiazide + treat cause', CORAL, bk(t, cue('09', 'use a thiazide')))
    box(c, cx1, 980, 286, 110, 'On lithium?', 'add amiloride', CORAL, bk(t, cue('09', 'amiloride')))
    box(c, cx2, 680, 286, 110, 'Cut water', 'intake · treat cause', PP, bk(t, cue('09', 'cut back')))
    nk = bk(t, cue('09', 'avoid desmopressin'))
    if nk > 0:
        def avoid():
            card(c, -143, -60, 143, 60, CORAL, fill='#FDECEA', rr=18)
            text(c, 'Avoid', 0, -14, 26, hexc(CORAL), 'sg', 'center'); text(c, 'desmopressin', 0, 16, 26, hexc(CORAL), 'sg', 'center')
            text(c, 'hyponatremia risk', 0, 44, 20, hexc(PAPER, 0.8), 'ins', 'center')
        pop(c, cx2, 840, nk, avoid)

# ------------------------------------------------------------------ case + end
def scene_case(c, t):
    s = S0('10') - 0.3
    k = ek(t, s, 0.45)
    if k > 0:
        c.saveLayerAlpha(None, int(255 * k))
        pill(c, W / 2, 300, 'YOUR TURN', 40, YEL, PAPER)
        card(c, 90, 390, 990, 1000, PAPER, fill='#FFFFFF', sw=2)
        text(c, 'CASE', 140, 455, 26, hexc(NEU), 'ins', spacing=4); c.restore()
    rows = [(cue('10', 'schizophrenia'), 'History', 'schizophrenia', PAPER), (cue('10', '6 litres'), 'Urine output', '6 L/day', R.WATER),
            (cue('10', 'Urine osmolality is'), 'Urine osm', '90 mOsm/kg', R.WATER), (cue('10', 'sodium is'), 'Serum Na', '133 mEq/L', PP),
            (cue('10', 'climbs'), 'After deprivation', 'Uosm 600', YEL_T)]
    y = 545
    for tt, a, bb, cc in rows:
        rk = ek(t, tt - 0.05, 0.3)
        if rk > 0:
            c.saveLayerAlpha(None, int(255 * rk))
            text(c, a, 140 + (1 - rk) * 20, y, 36, hexc(PAPER), 'ins')
            text(c, bb, 940, y, 38 if a != 'History' else 32, hexc(cc), 'mono' if a != 'History' else 'ins', 'right')
            c.drawLine(140, y + 34, 940, y + 34, paint(hexc(PAPER, 0.1), 'stroke', 2, cap=False)); c.restore()
        y += 96
    qk = bk(t, cue('10', 'which one'))
    if qk > 0:
        def qq():
            for j, (s_, cc) in enumerate((('SIADH', TEAL), ('DI', CORAL), ('POLYDIPSIA', PP))):
                x = -320 + j * 320; w = 140 if j < 2 else 150
                c.drawRoundRect(skia.Rect.MakeLTRB(x - w, -46, x + w, 46), 46, 46, paint(hexc(cc), 'stroke', 4))
                text(c, s_, x, 14, 36 if j < 2 else 30, hexc(cc), 'sg', 'center')
        pop(c, W / 2, 1100, qk, qq)
    ak = ek(t, cue('10', 'Drop your answer'))
    if ak > 0:
        text(c, 'Comment your answer', W / 2, 1240, 40, hexc(YEL_T, ak), 'sg', 'center')
        arrow_up(c, W / 2, 1310, 44, hexc(YEL_T, ak), True)

def scene_end(c, t):
    k = back(prog(t, T_END, T_END + 0.45))
    def endcard():
        c.drawImageRect(ICON, skia.Rect.MakeXYWH(-180, -330, 360, 360), SAMP)
        text(c, 'DDx Split', 0, 120, 80, hexc(PAPER), 'sg', 'center', spacing=2)
        text(c, 'Look-alike diagnoses, split.', 0, 180, 34, hexc(NEU), 'ins', 'center')
        if SHORT:
            c.drawRoundRect(skia.Rect.MakeLTRB(-400, 245, 400, 520), 34, 34, paint(hexc('#EEF2F8')))
            text(c, 'NEXT TIME', 0, 296, 26, hexc(YEL_T), 'ins', 'center', spacing=4)
            text(c, 'How the vignettes ask', 0, 352, 40, hexc(PAPER), 'sg', 'center')
            text(c, 'about all 3', 0, 400, 40, hexc(PAPER), 'sg', 'center')
            text(c, 'How to tell them apart  +  a practice question', 0, 470, 27, hexc(NEU), 'ins', 'center')
        else:
            c.drawRoundRect(skia.Rect.MakeLTRB(-330, 250, 330, 350), 30, 30, paint(hexc('#EEF2F8')))
            text(c, 'NEXT SPLIT', 0, 290, 24, hexc(YEL_T), 'ins', 'center', spacing=3)
            text(c, 'Central vs nephrogenic DI', 0, 332, 34, hexc(PAPER), 'sg', 'center')
    pop(c, W / 2, 760 if SHORT else 820, k, endcard)

FN = {'intro': scene_intro, 'kidney': scene_kidney, 'lanes': scene_lanes, 'mirror': scene_mirror, 'test': scene_test,
      'stems': scene_stems, 'treat': scene_treat, 'case': scene_case, 'end': scene_end}

# ------------------------------------------------------------------ kinetic captions
KEY = {'siadh': R.CAP_TEAL, 'di': R.CAP_CORAL, 'polydipsia': '#B3B0FF', 'primary': '#B3B0FF', 'split': R.CAP_YEL, 'adh': '#FFD98A',
       'central': R.CAP_TEAL, 'nephrogenic': R.CAP_CORAL}
def make_chunks():
    chunks, cur = [], []
    for w in WORDS:
        if cur and (w['sec'] != cur[-1]['sec']): chunks.append(cur); cur = []
        cur.append(w)
        end = w['w'].endswith(('.', '?', '!', ':')) or (w['w'].endswith(',') and len(cur) >= 3)
        if len(cur) >= 6 or end: chunks.append(cur); cur = []
    if cur: chunks.append(cur)
    merged = []   # fold one- or two-word leftovers into the previous chunk of the same section
    for ch in chunks:
        if merged and len(ch) <= 2 and ch[0]['sec'] == merged[-1][-1]['sec'] and len(merged[-1]) + len(ch) <= 8: merged[-1] = merged[-1] + ch
        else: merged.append(ch)
    return merged
CHUNKS = make_chunks()
CF = font('inb', 54); CSP = CF.measureText(' ')

def captions(c, t):
    if t >= T_END - 0.2: return
    cur = None
    for i, ch in enumerate(CHUNKS):
        nxt = CHUNKS[i + 1][0]['t0'] if i + 1 < len(CHUNKS) else ch[-1]['t1'] + 0.6
        end = min(nxt, ch[-1]['t1'] + 0.9)
        if ch[0]['t0'] - 0.05 <= t < end: cur = ch; break
    if not cur: return
    # lay out in up to 2 lines within 900 px
    lines, line, wsum = [], [], 0
    for w in cur:
        ww = CF.measureText(w['w'])
        if line and wsum + CSP + ww > 900: lines.append(line); line, wsum = [], 0
        line.append((w, ww)); wsum += ww + (CSP if len(line) > 1 else 0)
    lines.append(line)
    k = eout(prog(t, cur[0]['t0'] - 0.05, cur[0]['t0'] + 0.12))
    y0 = 1395; hgt = 72 * len(lines) + 34
    c.save(); c.translate(W / 2, y0 + hgt / 2); s = lerp(0.92, 1.0, k); c.scale(s, s); c.translate(-W / 2, -(y0 + hgt / 2))
    c.drawRoundRect(skia.Rect.MakeLTRB(60, y0, 1020, y0 + hgt), 30, 30, paint(hexc(R.CAP_BG, 0.94 * k)))
    nxt_t = {id(w): (cur[i + 1]['t0'] if i + 1 < len(cur) else w['t1'] + 0.25) for i, w in enumerate(cur)}
    for li, ln in enumerate(lines):
        total = sum(ww for _, ww in ln) + CSP * (len(ln) - 1)
        x = W / 2 - total / 2; y = y0 + 70 + li * 72
        for w, ww in ln:
            n = norm(w['w'])
            spoken = t >= w['t0']; active = w['t0'] <= t < nxt_t[id(w)]
            col = KEY.get(n, '#FFFFFF')
            a = k * (1.0 if spoken else 0.42)
            if active:
                c.drawRoundRect(skia.Rect.MakeLTRB(x - 8, y - 50, x + ww + 8, y + 14), 12, 12, paint(hexc(R.CAP_YEL, 0.95 * k)))
                c.drawString(w['w'], x, y, CF, paint(hexc('#14213A', k)))
            else:
                c.drawString(w['w'], x, y, CF, paint(hexc(col, a)))
            x += ww + CSP
    c.restore()

def frame(t):
    surf = skia.Surface(W, H); c = surf.getCanvas(); c.clear(hexc(BG))
    gp = paint(hexc('#14213A', 0.045), 'stroke', 1, cap=False)
    for x in range(0, W, 40): c.drawLine(x, 0, x, H, gp)
    for y in range(0, H, 40): c.drawLine(0, y, W, y, gp)
    c.drawImageRect(ICON, skia.Rect.MakeXYWH(48, 78, 64, 64), SAMP)
    text(c, 'DDx SPLIT', 126, 124, 32, hexc(PAPER), 'sg', spacing=3)
    if SHORT:
        el = min(t, T_END); cx, cy = 838, 110
        c.drawRoundRect(skia.Rect.MakeLTRB(800, 76, 1020, 144), 34, 34, paint(hexc(PAPER)))
        c.drawCircle(cx, cy, 20, paint(hexc('#FFFFFF'), 'stroke', 4))
        c.drawRect(skia.Rect.MakeLTRB(cx - 6, cy - 31, cx + 6, cy - 25), paint(hexc('#FFFFFF')))
        ang = el / 60 * 2 * math.pi
        c.drawLine(cx, cy, cx + 14 * math.sin(ang), cy - 14 * math.cos(ang), paint(hexc(YEL), 'stroke', 4))
        text(c, f'0:{int(el):02d}', 990, 124, 38, hexc('#FFFFFF'), 'mono', 'right')
    else:
        text(c, 'SIADH · DI · POLYDIPSIA', W - 60, 122, 22, hexc(NEU), 'ins', 'right', spacing=1)
    c.drawRect(skia.Rect.MakeLTRB(60, 166, 60 + 960 * clamp(t / DUR), 170), paint(hexc(YEL, 0.85)))
    c.drawRect(skia.Rect.MakeLTRB(60 + 960 * clamp(t / DUR), 166, 1020, 170), paint(hexc(PAPER, 0.10)))
    for name, a, b in SCENES:
        if t < a - 1e-6 or t >= b + XF: continue
        alpha = (ease(prog(t, a, a + XF)) if a > 0 else 1.0) * (1 - ease(prog(t, b, b + XF)))
        if alpha <= 0: continue
        c.saveLayerAlpha(None, int(255 * alpha)); FN[name](c, t); c.restore()
    captions(c, t)
    return surf.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType)

def render_range(i0, i1, path):
    tmp = path + '.part.mp4'
    ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', f'{W}x{H}', '-r', str(FPS),
                           '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', tmp], stdin=subprocess.PIPE)
    for i in range(i0, i1): ff.stdin.write(frame(i / FPS).tobytes())
    ff.stdin.close()
    if ff.wait() == 0: os.replace(tmp, path)

if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'stills':
        for ts in sys.argv[2:]:
            skia.Image.fromarray(frame(float(ts)), colorType=skia.kRGBA_8888_ColorType).save(f"{'sh' if SHORT else 'v3'}_{ts}.png")
        sys.exit()
    if len(sys.argv) > 1 and sys.argv[1] == 'part':   # part k of n
        k, n = int(sys.argv[2]), int(sys.argv[3]); N = int(DUR * FPS)
        render_range(N * k // n, N * (k + 1) // n, f"{'sh' if SHORT else 'v3'}_part{k}.mp4"); sys.exit()
    print('DUR', DUR)
