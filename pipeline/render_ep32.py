"""DDx Split ep32 - THYROID, voiced (Tyler), new hook style. Visuals timed to the voice.
Usage: python3 render_ep32.py stills t1 t2 ... | python3 render_ep32.py video out.mp4 | python3 render_ep32.py x"""
import sys, os, json, math, subprocess, skia
import render_thy as T
from render_thy import (W, H, FPS, NAVY, RED, INK, YEL, MUTE, WHITE, BLUE, ICE, FIRE, SNOW, paper, pop_text, k_in,
                        snowflake, flame, tube, dial, gland, arrow, s_hook, text, rich, rrect, tw, hexc, paint, split, K)
from render_light import prog, ease, back, clamp, lerp
import outro as O

D = json.load(open(os.environ.get('EP32_TIMING', 'timing_ep32_voice.json')))
WORDS = D['words']
def cue(sec, phrase, n=0):
    """start time of the n-th occurrence of phrase (first word) inside section sec"""
    ws = [w for w in WORDS if w['sec'] == sec]; toks = phrase.lower().split(); hits = []
    for i in range(len(ws) - len(toks) + 1):
        if all(ws[i + j]['w'].lower().strip('.,:?!').startswith(toks[j].strip('.,:?!')) for j in range(len(toks))): hits.append(ws[i]['t0'])
    if len(hits) <= n: raise KeyError((sec, phrase))
    return hits[n]
SPEECH_END = D['secs'][-1]['t1']
OUTRO_T, DUR = O.timing(SPEECH_END)
PHOTO = (90, 760, 900, 300)

def s_test(c, t):
    paper(c); t0 = cue('01', 'One blood')
    pop_text(c, 'ONE BLOOD TEST', 70, 430, 150, NAVY, t, t0)
    pop_text(c, 'TELLS YOU WHY', 70, 600, 150, INK, t, cue('01', 'tells'))
    k = k_in(t, cue('01', 'blood'))
    if k > 0:
        c.save(); c.translate(540, 1050 + (1 - k) * 600); c.rotate(-8 + 4 * math.sin(t * 6)); tube(c, 0, 0, 1.6); c.restore()
        pop_text(c, 'TSH', 700, 1010, 90, '#7A4FBF', t, cue('01', 'test'))

def s_back(c, t):
    paper(c)
    pop_text(c, "...AND IT WORKS", 70, 520, 140, NAVY, t, cue('01', 'and it'))
    pop_text(c, 'BACKWARDS.', 70, 700, 180, RED, t, cue('01', 'backwards'))
    split(c, 540, 1300, 1.05, 'think', emote='?', emote_k=k_in(t, cue('01', 'backwards')))

def s_dial(c, t):
    paper(c)
    pop_text(c, 'YOUR THYROID', 70, 380, 130, NAVY, t, cue('02', 'Your'))
    pop_text(c, "= YOUR BODY'S SPEED", 70, 520, 92, INK, t, cue('02', 'sets'))
    v = 0.5 + 0.06 * math.sin(t * 5) - 0.36 * ease(prog(t, cue('02', 'speed'), cue('02', 'speed') + 0.7))
    dial(c, 540, 1080, 330, v, '')

def pit_base(c, t, harder, t_line2):
    if harder:
        pop_text(c, 'THYROID LOW?', 70, 380, 130, BLUE, t, cue('02', 'When'))
        pop_text(c, 'IT PUSHES HARDER', 70, 510, 100, RED, t, t_line2)
    else:
        pop_text(c, 'THE PITUITARY', 70, 380, 130, NAVY, t, cue('02', 'The pituitary'))
        pop_text(c, 'PUSHES IT WITH TSH', 70, 510, 92, '#7A4FBF', t, t_line2)
    c.drawOval(skia.Rect.MakeXYWH(420, 640, 240, 170), paint(hexc('#7A4FBF')))
    text(c, 'PITUITARY', 540, 860, 40, '#7A4FBF', 'anton', 'center')
    gland(c, 540, 1300, 1.3 * (0.75 if harder else 1.0), '#E08AA8' if harder else '#C2185B')
    text(c, 'THYROID', 540, 1480, 46, '#C2185B', 'anton', 'center')
    n = 3 if harder else 1
    for i in range(n):
        ph = (t * (2.4 if harder else 1.2) + i / n) % 1.0
        y = lerp(880, 1170, ph); x = 540 + (i - (n - 1) / 2) * 120
        arrow(c, x, y - 60, x, y, '#7A4FBF', 18 if harder else 14); text(c, 'TSH', x + 40, y - 20, 40, '#7A4FBF', 'anton')
    if harder:
        lv = ease(prog(t, cue('02', 'harder'), cue('02', 'harder') + 1.2))
        rrect(c, 880, 650, 960, 1250, 30, WHITE, INK, 5)
        c.drawRoundRect(skia.Rect.MakeLTRB(886, 1244 - 588 * (0.2 + 0.78 * lv), 954, 1244), 26, 26, paint(hexc(RED)))
        text(c, 'TSH', 920, 1310, 50, RED, 'anton', 'center')

def s_pit(c, t): paper(c); pit_base(c, t, False, cue('02', 'pushes it'))
def s_harder(c, t): paper(c); pit_base(c, t, True, cue('02', 'pushes harder'))
def s_stamp(c, t):
    paper(c); pit_base(c, t, True, 0)
    k = k_in(t, cue('02', 'low'), 0.3)
    if k > 0:
        c.save(); c.translate(500, 1000); c.rotate(-8); s = 2.2 - 1.2 * k; c.scale(s, s)
        rrect(c, -420, -150, 420, 150, 30, WHITE, RED, 12)
        text(c, 'LOW THYROID', 0, -20, 110, BLUE, 'anton', 'center'); text(c, '= HIGH TSH', 0, 105, 110, RED, 'anton', 'center'); c.restore()

def card(c, t, hypo):
    c.clear(hexc(ICE if hypo else FIRE))
    if hypo:
        for x, y, r, v in SNOW[:30]: snowflake(c, x, (y + v * t * 0.6) % H, r, '#B9D6F2', 0.8)
    col = BLUE if hypo else RED
    pop_text(c, 'HYPOTHYROID' if hypo else 'HYPERTHYROID', 70, 330, 140, col, t, cue('03', 'Hypothyroid' if hypo else 'Hyperthyroid'))
    items = ([('Cold', 'cold'), ('Tired', 'tired'), ('Weight ↑', 'weight'), ('Constipated', 'constipation'), ('Dry skin', 'dry')] if hypo else
             [('Hot', 'hot'), ('Shaky', 'shaky'), ('Weight ↓', 'weight'), ('Racing heart', 'racing'), ('Anxious', 'anxious')])
    for i, (it, w) in enumerate(items):
        k = k_in(t, cue('03', w, 1 if (w == 'weight' and not hypo) else 0))
        if k <= 0: continue
        c.save(); c.translate(70, 480 + i * 120); c.scale(k, k)
        rrect(c, 0, 0, 560, 96, 48, WHITE, col, 5); text(c, it, 40, 66, 56, INK, 'nbl'); c.restore()
    kk = k_in(t, cue('03', 'TSH', 0 if hypo else 1))
    if kk > 0:
        c.save(); c.translate(820, 760); c.scale(kk, kk)
        c.drawCircle(0, 0, 160, paint(hexc(col))); text(c, 'TSH', 0, -20, 80, WHITE, 'anton', 'center')
        text(c, '↑' if hypo else '↓', 0, 110, 130, YEL, 'anton', 'center'); c.restore()
    pop_text(c, "usually Hashimoto's" if hypo else 'usually Graves', 70, 1200, 84, NAVY, t, cue('03', 'Usually', 0 if hypo else 1))
    if hypo: snowflake(c, 900, 420, 60, BLUE)
    else: flame(c, 900, 420, 1.3)

def s_hypo(c, t): card(c, t, True)
def s_hyper(c, t): card(c, t, False)

def s_sign(c, t):
    paper(c); t0 = cue('03', 'And one')
    pop_text(c, 'ONE SIGN', 70, 420, 170, NAVY, t, cue('03', 'one sign'))
    pop_text(c, 'GIVES GRAVES', 70, 600, 150, RED, t, cue('03', 'gives'))
    pop_text(c, 'AWAY...', 70, 770, 150, RED, t, cue('03', 'away'))
    split(c, 540, 1300, 1.35, 'shock', emote='!', emote_k=k_in(t, cue('03', 'gives')), sweat=True, hop=18 * abs(math.sin((t - t0) * 5)))

def s_treat(c, t):
    c.clear(hexc(NAVY)); t0 = cue('04', 'For')
    pop_text(c, 'TREATMENT?', 540, 760, 150, WHITE, t, t0, 'anton', 'center')
    pop_text(c, 'READ THE CAPTION ↓', 540, 940, 96, YEL, t, cue('04', 'read'), 'anton', 'center')
    split(c, 540, 1320, 1.1, 'wink', emote='*', emote_k=k_in(t, cue('04', 'read')), arm=195)

def s_eyes(c, t):
    paper(c); x, y, w, h = PHOTO
    pop_text(c, 'BULGING EYES', 70, 400, 150, RED, t, cue('04', 'bulging'))
    pop_text(c, 'exophthalmos', 70, 560, 70, NAVY, t, cue('04', 'eyes'), 'nbl')
    rrect(c, x - 10, y - 10, x + w + 10, y + h + 10, 24, WHITE, RED, 8)
    c.drawRect(skia.Rect.MakeXYWH(x, y, w, h), paint(hexc('#E9E1D6')))
    text(c, 'Jonathan Trobe MD, CC BY 3.0', x + w / 2, y + h + 50, 26, MUTE, 'nb', 'center')
    if t > cue('04', 'Antibodies'):
        rich(c, [('Antibodies swell the tissue ', INK), ('behind the eyes.', RED)], 90, 1240, 52, 880, 'nbl')
    if t > cue('04', 'no other'):
        rich(c, [('No other cause of hyperthyroidism does this.', NAVY)], 90, 1400, 52, 880, 'nbl')
    split(c, 900, 1640, 0.8, 'shock', emote='!', emote_k=1.0)

def s_send(c, t):
    c.clear(hexc(YEL))
    pop_text(c, 'SEND THIS TO', 70, 420, 150, NAVY, t, cue('04', 'Send'))
    pop_text(c, 'YOUR FRIEND', 70, 590, 150, NAVY, t, cue('04', 'your friend'))
    pop_text(c, "WHO'S ALWAYS", 70, 760, 150, RED, t, cue('04', "who's"))
    pop_text(c, 'COLD', 70, 930, 150, BLUE, t, cue('04', 'always cold'))
    if t > cue('04', 'always cold'): snowflake(c, 560, 870, 60, BLUE)
    split(c, 840, 1420, 1.0, 'wink', emote='*', emote_k=k_in(t, cue('04', 'friend')), arm=195)

def s_end(c, t):
    c.clear(hexc(NAVY))
    pop_text(c, 'FOLLOW FOR', 540, 560, 140, WHITE, t, OUTRO_T, 'anton', 'center')
    pop_text(c, 'ONE SPLIT A DAY', 540, 720, 120, YEL, t, OUTRO_T + 0.25, 'anton', 'center')
    c.drawImageRect(K.ICON, skia.Rect.MakeXYWH(440, 820, 200, 200), K.SAMP)
    split(c, 540, 1350, 1.2, 'wink', emote='*', emote_k=1.0, arm=195, hop=14 * abs(math.sin((t - OUTRO_T) * 5)))

SCENES = [(0.0, lambda c, t: s_hook(c, t)), (cue('01', 'One'), s_test), (cue('01', 'and it'), s_back), (cue('02', 'Your'), s_dial),
          (cue('02', 'The pituitary'), s_pit), (cue('02', 'When'), s_harder), (cue('02', 'So'), s_stamp),
          (cue('03', 'Hypothyroid'), s_hypo), (cue('03', 'Hyperthyroid'), s_hyper), (cue('03', 'And one'), s_sign),
          (cue('04', 'For'), s_treat), (cue('04', 'The sign'), s_eyes), (cue('04', 'Send'), s_send), (OUTRO_T, s_end)]
CUTS = [a for a, _ in SCENES]

def chrome(c, t):
    if t < CUTS[1]: return
    c.drawImageRect(K.ICON, skia.Rect.MakeXYWH(40, 60, 60, 60), K.SAMP)
    text(c, 'DDx SPLIT', 112, 104, 34, NAVY if t < OUTRO_T else WHITE, 'anton')
    c.drawRect(skia.Rect.MakeLTRB(0, 0, W, 10), paint(hexc('#E6DFC8')))
    c.drawRect(skia.Rect.MakeLTRB(0, 0, W * clamp(t / DUR), 10), paint(hexc(YEL)))

def frame(t):
    s = skia.Surface(W, H); c = s.getCanvas()
    i = max(j for j in range(len(SCENES)) if SCENES[j][0] <= t); t0, fn = SCENES[i]
    fn(c, t); chrome(c, t)
    if i > 0 and t - t0 < 0.08: c.drawRect(skia.Rect.MakeWH(W, H), paint(hexc(WHITE, 0.45 * (1 - (t - t0) / 0.08))))
    return s.makeImageSnapshot()

if __name__ == '__main__':
    if sys.argv[1] == 'stills':
        for ts in sys.argv[2:]: frame(float(ts)).save(f'e32_{ts}.png')
    elif sys.argv[1] == 'video':
        NF = int(DUR * FPS)
        p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                              '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', sys.argv[2]], stdin=subprocess.PIPE)
        for f in range(NF): p.stdin.write(frame(f / FPS).toarray(colorType=skia.kRGBA_8888_ColorType).tobytes())
        p.stdin.close(); p.wait(); print('wrote', sys.argv[2], DUR)
    else:
        print('DUR', DUR, 'OUTRO', OUTRO_T, 'CUTS', [round(x, 2) for x in CUTS])
