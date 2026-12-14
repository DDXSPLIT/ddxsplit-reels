"""DDx Split long video 1 (16:9): Every Heart Murmur, Explained Properly."""
import os, sys, json, math, re, subprocess, skia
import render_ep6 as E6x
N, M, R = E6x.N, E6x.M, E6x.R
from render_light import hexc, clamp, prog, ease, eout, back, lerp, paint, text
import render_ep42 as SND

W, H, FPS = 1920, 1080, 30
D = json.load(open('timing_L1.json'))
WORDS = D['words']; CL = {c['k']: c for c in D['clips']}; CARDS = D['cards']; PAUSES = D['pauses']
SND.CL = CL; SND.ENV = json.load(open('env_L1.json'))
DUR = round(D['total'] + 1.5, 2)
PAPERC, LINE, MARGIN = '#F6F0DA', '#BFC9D6', '#E3A3A3'
NAVY, RED, INK, YEL, WHITE = N.NAVY, N.RED, N.INK, N.YEL, '#FFFFFF'
SY, DI, IN_, GR = '#C8322B', '#2E6FB7', '#3E9B5C', '#6A4FB3'
font = R.font

def norm(s): return re.sub(r"[^a-z0-9]", '', s.lower())
SECW = {}
for i, w in enumerate(WORDS): SECW.setdefault(w['sec'], []).append(i)
def cue(sec, phrase):
    toks = [norm(p) for p in phrase.split()]; idx = SECW.get(sec, [])
    for j in range(len(idx)):
        if all(j + k < len(idx) and norm(WORDS[idx[j + k]]['w']) == toks[k] for k in range(len(toks))): return WORDS[idx[j]]['t0']
    raise KeyError((sec, phrase))
def S0(sec): return WORDS[SECW[sec][0]]['t0']
def chap_of(t):
    cur = 'c00'
    for c in CARDS:
        if t >= c['t0']: cur = c['ch']
    return cur

# ------------------------------------------------------------------ chapter specs
SPEC = {
 'c01': dict(name='THE FRAMEWORK', col=NAVY, kind='frame', b=[
   ('c0101', 'S1', 'S1 = mitral + tricuspid close'), ('c0101', 'S2 is', 'S2 = aortic + pulmonic close'),
   ('c0102', 'systole', 'S1 to S2 = systole (squeeze)'), ('c0102', 'diastole', 'S2 to S1 = diastole (fill)'),
   ('c0103', 'four questions', '4 questions: timing · location ·'), ('c0103', 'spread', '   radiation · maneuvers'),
   ('c0104', 'always abnormal', 'diastolic = ALWAYS abnormal')]),
 'c02': dict(name='AORTIC STENOSIS', col=SY, kind='cd', pos='A', rad='carotids', b=[
   ('c0201', 'narrowed', 'narrow valve, forced flow in systole'), ('c0202', 'harsh', 'harsh crescendo-decrescendo'),
   ('c0202', 'right upper', 'RUSB to carotids'), ('c0203', 'agerelated', 'old: calcified · young: bicuspid'),
   ('c0203', 'syncope', 'syncope · angina · heart failure'), ('c0203', 'pulsus', 'pulsus parvus et tardus'),
   ('c0204', 'replace', 'Rx: valve replacement (TAVR / surgery)')]),
 'c03': dict(name='MITRAL REGURGITATION', col=SY, kind='holo', pos='M', rad='axilla', b=[
   ('c0301', 'leaks', 'leaks back into the left atrium'), ('c0302', 'holosystolic', 'holosystolic, flat, blowing'),
   ('c0302', 'apex', 'apex to left axilla'), ('c0303', 'prolapse', 'MVP · papillary rupture (MI)'),
   ('c0303', 'rheumatic', 'rheumatic · dilated LV'), ('c0303', 'Handgrip', 'handgrip = louder'),
   ('c0304', 'repaired', 'Rx: repair > replace')]),
 'c04': dict(name='VSD', col=SY, kind='holo', pos='T', rad=None, b=[
   ('c0401', 'hole', 'hole between ventricles, L to R'), ('c0402', 'holosystolic', 'holosystolic, harsh'),
   ('c0402', 'left lower', 'left lower sternal border'), ('c0402', 'Smaller', 'smaller hole = louder'),
   ('c0403', 'most common', '#1 congenital heart defect'), ('c0403', 'Eisenmenger', 'untreated to Eisenmenger (cyanosis)'),
   ('c0403', 'closed surgically', 'Rx: small close alone · large = surgery')]),
 'c05': dict(name='MITRAL VALVE PROLAPSE', col=SY, kind='click', pos='M', rad=None, b=[
   ('c0501', 'floppy', 'floppy leaflets bulge back'), ('c0502', 'midsystolic click', 'mid-systolic click'),
   ('c0502', 'late systolic', '+ late systolic murmur'), ('c0503', 'standing', 'stand / Valsalva to click EARLIER'),
   ('c0503', 'Squatting', 'squat to click later'), ('c0503', 'Marfan', 'Marfan · Ehlers-Danlos · ADPKD'),
   ('c0503', 'reassurance', 'Rx: reassurance')]),
 'c06': dict(name='HYPERTROPHIC CARDIOMYOPATHY', col=SY, kind='cd', pos='T', rad=None, b=[
   ('c0601', 'septum', 'thick septum blocks outflow'), ('c0602', 'harsh', 'harsh systolic, left lower sternal border'),
   ('c0602', 'doesnt spread', 'NO radiation to carotids'), ('c0603', 'standing', 'stand / Valsalva to LOUDER'),
   ('c0603', 'squatting', 'squat / leg raise to softer'), ('c0604', 'sudden death', 'sudden death in young athletes'),
   ('c0604', 'beta blocker', 'Rx: beta blocker · fluids · ICD')]),
 'c07': dict(name='AORTIC REGURGITATION', col=DI, kind='decres', pos='P', rad=None, b=[
   ('c0701', 'always abnormal', 'diastolic = always abnormal'), ('c0701', 'leaks', 'aortic valve leaks back after S2'),
   ('c0702', 'high pitched', 'high-pitched, blowing, decrescendo'), ('c0702', 'leaning forward', 'sitting up, leaning forward, LSB'),
   ('c0703', 'wide', 'wide pulse pressure · water hammer'), ('c0703', 'head', 'head bobbing (de Musset)'),
   ('c0703', 'dilated', 'aortic root · endocarditis · bicuspid'), ('c0703', 'replacement', 'Rx: valve replacement')]),
 'c08': dict(name='MITRAL STENOSIS', col=DI, kind='osr', pos='M', rad=None, b=[
   ('c0801', 'narrowed', 'tight valve, LV can\'t fill'), ('c0802', 'opening snap', 'opening snap after S2'),
   ('c0802', 'rumbling', 'low-pitched diastolic rumble, apex'), ('c0802', 'tighter', 'tighter = snap closer to S2'),
   ('c0803', 'rheumatic', 'cause: rheumatic fever'), ('c0803', 'atrial fibrillation', 'big LA to A-fib · clots · hoarseness'),
   ('c0803', 'balloon', 'Rx: balloon valvotomy · anticoagulate')]),
 'c09': dict(name='RIGHT SIDE & SHUNTS', col=GR, kind='ej', pos='P', rad=None, b=[
   ('c0901', 'Pulmonic stenosis', 'PS: ejection murmur, LUSB, click'), ('c0901', 'Noonan', '   Noonan syndrome'),
   ('c0902', 'atrial septal', 'ASD: flow murmur + FIXED split S2'), ('c0903', 'continuous', 'PDA: continuous "machine" murmur'),
   ('c0903', 'rubella', '   congenital rubella'), ('c0903', 'Indomethacin', '   indomethacin closes · PGE keeps open')]),
 'c10': dict(name="STILL'S MURMUR", col=IN_, kind='still', pos='T', rad=None, b=[
   ('c1001', 'harmless', 'the harmless one'), ('c1001', 'musical', 'short, musical, vibratory'),
   ('c1001', 'healthy child', 'healthy child, left lower sternal border'), ('c1001', 'softer', 'softer when standing'),
   ('c1002', 'No symptoms', 'no symptoms · normal S2 · no diastolic part'), ('c1002', 'reassurance', 'Rx: reassurance, no echo')]),
}
MAN = [('SQUAT / LEG RAISE', 'more blood in', ['LOUDER', 'softer', 'later', 'louder'], IN_, 'c1102'),
       ('STAND / VALSALVA', 'less blood in', ['softer', 'LOUDER', 'earlier', 'softer'], '#D9822B', 'c1103'),
       ('HANDGRIP', 'more afterload', ['MR · VSD · AR louder', 'softer', 'later', 'AS softer'], DI, 'c1104')]
QUIZ = [('c1202', 'A 75-year-old faints on exertion. Harsh systolic murmur spreading to the neck.', 'AORTIC STENOSIS'),
        ('c1203', 'A young athlete collapses. The murmur gets louder when he stands up.', 'HCM'),
        ('c1204', 'Rheumatic fever history. Opening snap and a diastolic rumble.', 'MITRAL STENOSIS'),
        ('c1205', 'A healthy 4-year-old with a musical murmur that softens on standing.', "STILL'S MURMUR"),
        ('c1206', 'A fixed split S2.', 'ATRIAL SEPTAL DEFECT')]

# ------------------------------------------------------------------ drawing helpers
def rrect(c, l, t_, r, b, rad, fill, stroke=None, sw=5):
    rc = skia.Rect.MakeLTRB(l, t_, r, b)
    if fill: c.drawRoundRect(rc, rad, rad, paint(hexc(fill) if isinstance(fill, str) else fill))
    if stroke: c.drawRoundRect(rc, rad, rad, paint(hexc(stroke), 'stroke', sw))

def paper(c):
    c.clear(hexc(PAPERC))
    for y in range(160, H, 60): c.drawLine(0, y, W, y, paint(hexc(LINE, 0.45), 'stroke', 2, cap=False))
    c.drawLine(110, 0, 110, H, paint(hexc(MARGIN, 0.6), 'stroke', 3, cap=False))

def header(c, t):
    c.drawImageRect(M.ICON, skia.Rect.MakeXYWH(40, 30, 64, 64), M.SAMP)
    text(c, 'DDx SPLIT', 118, 82, 46, hexc(NAVY), 'anton', spacing=2)
    ch = chap_of(t); nm = SPEC.get(ch, {}).get('name') or {'c00': 'INTRO', 'c11': 'MANEUVERS', 'c12': 'QUIZ'}[ch]
    f = font('anton', 36); w = f.measureText(nm) + 50
    rrect(c, W - 40 - w, 36, W - 40, 92, 28, NAVY); text(c, nm, W - 40 - w / 2, 77, 36, hexc(WHITE), 'anton', 'center')
    c.drawRoundRect(skia.Rect.MakeLTRB(40, 112, W - 40, 120), 4, 4, paint(hexc(NAVY, 0.12)))
    c.drawRoundRect(skia.Rect.MakeLTRB(40, 112, 40 + (W - 80) * clamp(t / D['total']), 120), 4, 4, paint(hexc(YEL)))
    for cd in CARDS: x = 40 + (W - 80) * cd['t0'] / D['total']; c.drawRect(skia.Rect.MakeLTRB(x - 2, 108, x + 2, 124), paint(hexc(NAVY, 0.5)))

# captions: chunks of <= 9 words broken at punctuation
CHUNKS = []
cur = []
for i, w in enumerate(WORDS):
    cur.append(i)
    nxt = WORDS[i + 1] if i + 1 < len(WORDS) else None
    if len(cur) >= 9 or w['w'][-1] in '.?!:' or (w['w'][-1] == ',' and len(cur) >= 5) or not nxt or nxt['sec'] != w['sec']:
        CHUNKS.append(cur); cur = []
def captions(c, t):
    for k, ch in enumerate(CHUNKS):
        a = WORDS[ch[0]]['t0'] - 0.08; b = WORDS[CHUNKS[k + 1][0]]['t0'] - 0.08 if k + 1 < len(CHUNKS) else WORDS[ch[-1]]['t1'] + 0.6
        b = min(b, WORDS[ch[-1]]['t1'] + 0.6)
        if not (a <= t < b): continue
        f = font('nbl', 42); sp = f.measureText(' ')
        ws = [WORDS[i]['w'] for i in ch]; widths = [f.measureText(s) for s in ws]
        tw = sum(widths) + sp * (len(ws) - 1); x = W / 2 - tw / 2
        rrect(c, x - 30, 968, x + tw + 30, 1046, 20, '#1B2440', None)
        for i, s, wd in zip(ch, ws, widths):
            on = WORDS[i]['t0'] - 0.03 <= t < WORDS[i]['t1'] + 0.05
            if on: rrect(c, x - 6, 978, x + wd + 6, 1036, 10, YEL)
            c.drawString(s, x, 1022, f, paint(hexc(NAVY if on else WHITE, 1 if t >= WORDS[i]['t0'] - 0.03 else 0.55))); x += wd + sp
        return

def phono(c, x, y, w, h, kind, col, t, t0):
    """drawn phonocardiogram: two cycles of S1/S2 plus the murmur shape"""
    rrect(c, x, y, x + w, y + h, 24, '#0F1B3D')
    cy = y + h * 0.55; c.drawLine(x + 30, cy, x + w - 30, cy, paint(hexc('#3A5299'), 'stroke', 2))
    cyc = (w - 60) / 2
    for n in range(2):
        bx = x + 30 + n * cyc
        s1, s2 = bx + cyc * 0.1, bx + cyc * 0.5
        def bar(px, hh, cc='#E8E8E8', lab=None):
            c.drawRect(skia.Rect.MakeLTRB(px - 6, cy - hh, px + 6, cy + hh), paint(hexc(cc)))
            if lab and n == 0: text(c, lab, px, cy + hh + 34, 26, hexc('#9AA4C0'), 'nbl', 'center')
        bar(s1, 70, lab='S1')
        if kind == 'split': bar(s2, 60, lab='A2'); bar(s2 + 22, 48, '#9CC3FF', lab='P2')
        else: bar(s2, 60, lab='S2')
        p = skia.Path(); m = paint(hexc(col, 0.9))
        if kind == 'cd':
            a, b = s1 + 16, s2 - 16; mid = (a + b) / 2
            p.moveTo(a, cy); p.lineTo(mid, cy - 55); p.lineTo(b, cy); p.lineTo(mid, cy + 55); p.close()
        elif kind == 'holo':
            a, b = s1 + 10, s2 - 10; p.addRect(skia.Rect.MakeLTRB(a, cy - 40, b, cy + 40))
        elif kind == 'click':
            ck = s1 + (s2 - s1) * 0.5; bar(ck, 40, YEL, 'click'); a, b = ck + 14, s2 - 10
            p.moveTo(a, cy - 10); p.lineTo(b, cy - 42); p.lineTo(b, cy + 42); p.lineTo(a, cy + 10); p.close()
        elif kind == 'ej':
            ck = s1 + 30; bar(ck, 34, YEL, 'click'); a, b = ck + 12, s2 - 24; mid = (a + b) / 2
            p.moveTo(a, cy); p.lineTo(mid, cy - 50); p.lineTo(b, cy); p.lineTo(mid, cy + 50); p.close()
        elif kind == 'decres':
            a, b = s2 + 14, bx + cyc * 0.98
            p.moveTo(a, cy - 50); p.lineTo(b, cy - 3); p.lineTo(b, cy + 3); p.lineTo(a, cy + 50); p.close()
        elif kind == 'osr':
            sn = s2 + 40; bar(sn, 36, YEL, 'OS'); a, b = sn + 16, bx + cyc * 0.96
            p.moveTo(a, cy)
            for i in range(31): xx = a + (b - a) * i / 30; p.lineTo(xx, cy - (14 + 7 * math.sin(i * 1.7)) * (0.6 + 0.4 * i / 30))
            for i in range(30, -1, -1): xx = a + (b - a) * i / 30; p.lineTo(xx, cy + (14 + 7 * math.sin(i * 1.3)) * (0.6 + 0.4 * i / 30))
            p.close()
        elif kind == 'still':
            a, b = s1 + 30, s1 + (s2 - s1) * 0.6
            p.moveTo(a, cy)
            for i in range(41): xx = a + (b - a) * i / 40; p.lineTo(xx, cy - 34 * math.sin(math.pi * i / 40) * (0.7 + 0.3 * math.sin(i * 2.2)))
            for i in range(40, -1, -1): xx = a + (b - a) * i / 40; p.lineTo(xx, cy + 34 * math.sin(math.pi * i / 40) * (0.7 + 0.3 * math.sin(i * 2.0)))
            p.close()
        if kind not in ('frame', 'split'): c.drawPath(p, m)
        if kind == 'frame' and n == 0:
            text(c, 'SYSTOLE', (s1 + s2) / 2, y + 60, 30, hexc(SY), 'anton', 'center'); text(c, 'DIASTOLE', (s2 + bx + cyc) / 2, y + 60, 30, hexc('#9CC3FF'), 'anton', 'center')
    ph = ((t - t0) % 2.4) / 2.4; cx = x + 30 + (w - 60) * ph
    c.drawLine(cx, y + 20, cx, y + h - 20, paint(hexc(WHITE, 0.3), 'stroke', 3))

PTS = {'A': (-55, -120), 'P': (55, -120), 'T': (45, 30), 'M': (150, 110)}
NAMES = {'A': 'aortic area', 'P': 'pulmonic area', 'T': 'left lower sternal border', 'M': 'apex'}
def chest(c, x, y, pos, rad, col, t):
    rrect(c, x, y, x + 760, y + 380, 24, WHITE, '#D8CFB8', 3)
    cx, cy = x + 300, y + 210
    p = skia.Path(); p.moveTo(cx - 220, cy + 170); p.cubicTo(cx - 230, cy - 60, cx - 200, cy - 150, cx - 90, cy - 175); p.lineTo(cx - 40, cy - 190)
    p.lineTo(cx + 40, cy - 190); p.lineTo(cx + 90, cy - 175); p.cubicTo(cx + 200, cy - 150, cx + 230, cy - 60, cx + 220, cy + 170)
    c.drawPath(p, paint(hexc('#B9A98A'), 'stroke', 5))
    c.drawLine(cx, cy - 160, cx, cy + 60, paint(hexc('#B9A98A'), 'stroke', 6))
    for k, (dx, dy) in PTS.items(): c.drawCircle(cx + dx, cy + dy, 10, paint(hexc('#B9A98A')))
    dx, dy = PTS[pos]; px, py = cx + dx, cy + dy
    r = 22 + 6 * math.sin(t * 5)
    c.drawCircle(px, py, r + 10, paint(hexc(col, 0.25))); c.drawCircle(px, py, r, paint(hexc(col)))
    if rad == 'carotids':
        q = skia.Path(); q.moveTo(px, py - 30); q.cubicTo(px - 10, py - 80, cx - 40, cy - 190, cx - 30, cy - 230)
        c.drawPath(q, paint(hexc(col), 'stroke', 7)); text(c, 'to carotids', cx + 30, y + 52, 30, hexc(col), 'anton')
    if rad == 'axilla':
        q = skia.Path(); q.moveTo(px + 26, py); q.cubicTo(px + 90, py - 10, cx + 230, cy + 40, cx + 250, cy + 10)
        c.drawPath(q, paint(hexc(col), 'stroke', 7)); text(c, 'to axilla', cx + 240, cy - 20, 30, hexc(col), 'anton')
    text(c, NAMES[pos].upper(), x + 740, y + 360, 30, hexc(col), 'anton', 'right')
    text(c, "patient's chest", x + 24, y + 360, 22, hexc('#9A917A'), 'nb')

CRED = {'as': 'Kudriavtsev, Polyshchuk, Roy · CC BY 2.0', 'mr': 'EmilyHopeS · CC BY-SA 4.0', 'vsd': 'Emmadon3 · CC BY-SA 4.0',
        'mvp': 'EmilyHopeS · CC BY-SA 4.0', 'ps': 'Kudriavtsev, Polyshchuk, Roy · CC BY 2.0', 'still': 'Kudriavtsev, Polyshchuk, Roy · CC BY 2.0'}
CLIPNAME = {'as': 'AORTIC STENOSIS', 'mr': 'MITRAL REGURGITATION (with MVP)', 'vsd': 'VSD', 'mvp': 'MITRAL VALVE PROLAPSE', 'ps': 'PULMONIC STENOSIS', 'still': "STILL'S MURMUR"}
def clip_panel(c, t, x, y, w, h):
    for k, cl in CL.items():
        if k == 'hook': continue
        a, b = cl['t0'] - 0.5, cl['t0'] + cl['d'] + 0.4
        if a <= t < b:
            kk = eout(prog(t, a, a + 0.3)) * (1 - eout(prog(t, b - 0.3, b)))
            c.saveLayerAlpha(None, int(255 * kk))
            rrect(c, x, y, x + w, y + h, 24, '#0F1B3D', YEL, 5)
            text(c, 'REAL RECORDING · ' + CLIPNAME[k], x + 34, y + 64, 36, hexc(YEL), 'anton')
            on = SND.trace(c, t, k, x + 40, y + h * 0.58, w - 80, 90); SND.listen_badge(c, x + w - 150, y + 50, t, on)
            text(c, CRED[k] + ' · via Wikimedia Commons', x + w - 30, y + h - 24, 22, hexc(WHITE, 0.6), 'nb', 'right')
            c.restore(); return True
    return False

def bullets(c, t, spec, ch):
    y = 300
    for sec, ph, s in spec['b']:
        try: tt = cue(sec, ph)
        except KeyError: tt = S0(sec)
        if t < tt - 0.05: break
        k = eout(prog(t, tt - 0.05, tt + 0.3))
        c.save(); c.translate((1 - k) * 40, 0)
        c.saveLayerAlpha(None, int(255 * k))
        if not s.startswith('   '): c.drawCircle(160, y - 14, 9, paint(hexc(spec['col'])))
        text(c, s.strip(), 186 if not s.startswith('   ') else 186, y, 40, hexc(INK), 'nbl')
        c.restore(); c.restore(); y += 78

def chapter_page(c, t, ch):
    sp = SPEC[ch]
    text(c, sp['name'], 150, 230, 76, hexc(sp['col']), 'anton')
    bullets(c, t, sp, ch)
    t0 = [cd['t0'] for cd in CARDS if cd['ch'] == ch][0] + 2.2
    if not clip_panel(c, t, 1060, 170, 820, 380):
        phono(c, 1060, 170, 820, 380, 'frame' if sp['kind'] == 'frame' else sp['kind'], sp['col'], t, t0)
    if sp.get('pos'): chest(c, 1100, 575, sp['pos'], sp['rad'], sp['col'], t)
    elif ch == 'c01':
        rrect(c, 1060, 575, 1880, 955, 24, WHITE, '#D8CFB8', 3)
        text(c, 'SYSTOLIC', 1160, 650, 44, hexc(SY), 'anton'); text(c, 'DIASTOLIC', 1500, 650, 44, hexc(DI), 'anton')
        for j, s in enumerate(['tight outflow (AS, PS)', 'leaky inflow (MR, TR)', 'VSD · HCM · MVP']): text(c, s, 1160, 720 + j * 56, 30, hexc(INK), 'nbl')
        for j, s in enumerate(['leaky outflow (AR)', 'tight inflow (MS)', 'always abnormal']): text(c, s, 1500, 720 + j * 56, 30, hexc(INK), 'nbl')
    if ch == 'c09':
        try:
            ta = cue('c0902', 'fixed split')
            if t >= ta and t < cue('c0903', 'patent'): phono(c, 1060, 575, 820, 300, 'split', GR, t, ta); text(c, 'ASD: SAME SPLIT IN AND OUT', 1470, 930, 34, hexc(GR), 'anton', 'center')
        except KeyError: pass

def intro_page(c, t):
    k = eout(prog(t, 0.1, 0.6))
    text(c, 'EVERY HEART MURMUR', W / 2, 330, 120, hexc(NAVY, k), 'anton', 'center')
    text(c, 'EXPLAINED PROPERLY', W / 2, 450, 84, hexc(RED, k), 'anton', 'center')
    playing = SND.trace(c, t, 'hook', 360, 640, 1200, 120)
    if playing or t < 0.2:
        s = 1 + 0.05 * math.sin(t * 9); c.save(); c.translate(W / 2, 840); c.scale(s, s)
        rrect(c, -190, -44, 190, 44, 44, YEL); text(c, 'SOUND ON', 0, 22, 58, hexc(NAVY), 'anton', 'center'); c.restore()
    else:
        items = ['AS', 'MR', 'VSD', 'MVP', 'HCM', 'AR', 'MS', 'PS', 'ASD', 'PDA', "STILL'S"]
        cols = [SY] * 5 + [DI] * 2 + [GR] * 3 + [IN_]
        for i, (s, col) in enumerate(zip(items, cols)):
            tt = 3.4 + i * 0.25; kk = back(prog(t, tt, tt + 0.4))
            if t >= tt and kk > 1e-3:
                x = 250 + i * 142; c.save(); c.translate(x, 840); c.scale(kk, kk); R.pill(c, 0, 0, s, 40, col, WHITE, 'anton', h=70); c.restore()
    text(c, 'real heart sounds · maneuvers · treatment · quiz', W / 2, 560, 40, hexc(INK, k), 'nbl', 'center')

def maneuver_page(c, t):
    text(c, 'MANEUVERS: ONE RULE', 150, 230, 76, hexc(NAVY), 'anton')
    try: tr = cue('c1101', 'more blood')
    except KeyError: tr = S0('c1101')
    k = eout(prog(t, tr, tr + 0.4))
    if k > 0: text(c, 'more blood in the heart = most murmurs louder', 150, 300, 44, hexc(RED, k), 'nbl')
    hx = [700, 1010, 1300, 1600]; heads = ['MOST MURMURS', 'HCM', 'MVP CLICK', 'MR · VSD · AR / AS']
    for x, s in zip(hx, heads): text(c, s, x, 400, 32, hexc(INK, 0.7), 'anton', 'center')
    for j, (nm, sub, vals, col, sec) in enumerate(MAN):
        tt = S0(sec); kk = eout(prog(t, tt - 0.1, tt + 0.3))
        if kk <= 0: continue
        y = 430 + j * 170
        c.saveLayerAlpha(None, int(255 * kk))
        rrect(c, 140, y, 1800, y + 150, 24, WHITE, col, 5)
        text(c, nm, 170, y + 70, 44, hexc(col), 'anton'); text(c, sub, 170, y + 116, 28, hexc(INK), 'nbl')
        for x, v in zip(hx, vals): text(c, v, x, y + 90, 38 if len(v) < 12 else 28, hexc(RED if v.isupper() and len(v) < 10 else INK), 'anton' if v.isupper() else 'nbl', 'center')
        c.restore()

def quiz_page(c, t):
    text(c, 'QUICK QUIZ', 150, 230, 76, hexc(NAVY), 'anton')
    cur = None
    for i, (sec, q, a) in enumerate(QUIZ):
        if t >= S0(sec) - 0.3: cur = i
    if cur is None:
        text(c, 'pause after each question', 150, 300, 44, hexc(RED), 'nbl'); return
    sec, q, a = QUIZ[cur]
    text(c, f'QUESTION {cur + 1} / 5', 150, 330, 40, hexc(RED), 'anton')
    f = font('nbl', 54); words = q.split(); lines, ln = [], ''
    for w in words:
        if f.measureText(ln + ' ' + w) > 1600: lines.append(ln); ln = w
        else: ln = (ln + ' ' + w).strip()
    lines.append(ln)
    for j, l in enumerate(lines): text(c, l, 150, 440 + j * 80, 54, hexc(INK), 'nbl')
    pz = [p for p in PAUSES if p['sec'] == sec]
    if pz:
        p = pz[0]
        if p['t0'] <= t < p['t0'] + p['d']:
            kk = (t - p['t0']) / p['d']
            rrect(c, 150, 700, 1770, 740, 20, '#E9E2CF'); rrect(c, 150, 700, 150 + 1620 * (1 - kk), 740, 20, YEL)
            text(c, f'PAUSE · {math.ceil(p["d"] * (1 - kk))}', W / 2, 820, 56, hexc(NAVY), 'anton', 'center')
        elif t >= p['t0'] + p['d']:
            kk = back(prog(t, p['t0'] + p['d'], p['t0'] + p['d'] + 0.4))
            if kk > 1e-3:
                c.save(); c.translate(W / 2, 780); c.scale(kk, kk); c.rotate(-2)
                fa = font('anton', 90); w = fa.measureText(a) / 2 + 60
                rrect(c, -w, -80, w, 80, 24, YEL); text(c, a, 0, 32, 90, hexc(NAVY), 'anton', 'center'); c.restore()
    if t >= S0('c1207') - 0.2:
        kk = eout(prog(t, S0('c1207') - 0.2, S0('c1207') + 0.3))
        c.drawRect(skia.Rect.MakeLTRB(0, 130, W, 950), paint(hexc(PAPERC, kk)))
        text(c, 'SAVE IT FOR EXAM DAY', W / 2, 480, 110, hexc(NAVY, kk), 'anton', 'center')
        text(c, 'new deep dive every Friday', W / 2, 600, 56, hexc(RED, kk), 'nbl', 'center')

def card(c, t, cd):
    k = clamp(min(prog(t, cd['t0'], cd['t0'] + 0.35), 1 - prog(t, cd['t0'] + cd['d'] - 0.35, cd['t0'] + cd['d'])))
    if k <= 0: return
    num = int(cd['ch'][1:])
    c.saveLayerAlpha(None, int(255 * ease(k)))
    c.drawRect(skia.Rect.MakeWH(W, H), paint(hexc(NAVY)))
    text(c, f'CHAPTER {num:02d}', W / 2, 430, 56, hexc(YEL), 'anton', 'center', spacing=4)
    nm = SPEC.get(cd['ch'], {}).get('name') or {'c11': 'MANEUVERS', 'c12': 'QUIZ'}[cd['ch']]
    s = 130; f = font('anton', s)
    while f.measureText(nm) > 1700: s -= 6; f = font('anton', s)
    text(c, nm, W / 2, 600, s, hexc(WHITE), 'anton', 'center')
    c.restore()

def frame(t):
    surf = skia.Surface(W, H); c = surf.getCanvas(); paper(c)
    ch = chap_of(t)
    if ch == 'c00': intro_page(c, t)
    elif ch == 'c11': maneuver_page(c, t)
    elif ch == 'c12': quiz_page(c, t)
    else: chapter_page(c, t, ch)
    header(c, t); captions(c, t)
    for cd in CARDS:
        if cd['t0'] - 0.01 <= t < cd['t0'] + cd['d']: card(c, t, cd)
    return surf.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType)

def render_range(i0, i1, path):
    tmp = path + '.part.mp4'
    ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', f'{W}x{H}', '-r', str(FPS),
                           '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p', tmp], stdin=subprocess.PIPE)
    for i in range(i0, i1): ff.stdin.write(frame(i / FPS).tobytes())
    ff.stdin.close()
    if ff.wait() == 0: os.replace(tmp, path)

if __name__ == '__main__':
    if sys.argv[1] == 'stills':
        for ts in sys.argv[2:]: skia.Image.fromarray(frame(float(ts)), colorType=skia.kRGBA_8888_ColorType).save(f'L1_{ts}.png')
    elif sys.argv[1] == 'part':
        k, n = int(sys.argv[2]), int(sys.argv[3]); NF = int(DUR * FPS)
        render_range(NF * k // n, NF * (k + 1) // n, f'L1_part{k:02d}.mp4')
    else: print('DUR', DUR)
