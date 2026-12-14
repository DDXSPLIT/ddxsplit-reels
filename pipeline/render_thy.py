"""DDx Split ep32 trial - THYROID, text + music format (no voiceover). 1080x1920 @30.
Usage: python3 render_thy.py stills t1 t2 ... | python3 render_thy.py video out.mp4"""
import sys, math, random, subprocess, skia
import carousel as K
from carousel import text, rich, rrect, tw, hexc, paint, split
from render_light import prog, ease, eout, back, clamp, lerp

W, H, FPS = 1080, 1920, 30
NAVY, RED, INK, YEL, MUTE, WHITE = '#22397A', '#B8332F', '#1E1E24', '#F5B400', '#5F5A66', '#FFFFFF'
BLUE, ICE, FIRE, PAPERC, LINE = '#2E6FB7', '#DCEBFA', '#FCE3D6', '#F6F0DA', '#BFC9D6'
BEAT = 0.6                       # 100 BPM
B = lambda n: n * BEAT           # beat -> seconds
CUTS = [0, 4, 8, 12, 16, 20, 24, 28, 36, 44, 48, 56, 60, 64]   # beat index of each scene start
SC = [B(x) for x in CUTS]
DUR = SC[-1] + 0.6
PHOTO = (90, 760, 900, 300)      # eyes strip slot, filled in post (sandbox overlay)
random.seed(4)
SNOW = [(random.uniform(0, W), random.uniform(0, H), random.uniform(6, 16), random.uniform(60, 160)) for _ in range(60)]

def k_in(t, t0, d=0.35): return back(prog(t, t0, t0 + d))
def alpha_out(t, t1, d=0.18): return 1 - clamp(prog(t, t1 - d, t1))

def paper(c):
    c.clear(hexc(PAPERC))
    for y in range(250, H, 66): c.drawLine(0, y, W, y, paint(hexc(LINE, 0.5), 'stroke', 2, cap=False))
    c.drawLine(84, 0, 84, H, paint(hexc('#E3A3A3', 0.6), 'stroke', 3, cap=False))

def chrome(c, t):
    if t < SC[1]: return            # hook: no chrome at all
    a = clamp(prog(t, SC[1], SC[1] + 0.3))
    c.drawImageRect(K.ICON, skia.Rect.MakeXYWH(40, 60, 60, 60), K.SAMP)
    text(c, 'DDx SPLIT', 112, 104, 34, hexc(NAVY, a) if False else NAVY, 'anton')
    p = clamp(t / DUR)
    c.drawRect(skia.Rect.MakeLTRB(0, 0, W, 10), paint(hexc('#E6DFC8')))
    c.drawRect(skia.Rect.MakeLTRB(0, 0, W * p, 10), paint(hexc(YEL)))

def pop_text(c, s, x, y, size, col, t, t0, face='anton', align='left', rot=0):
    k = k_in(t, t0)
    if k <= 0: return
    w = tw(s, size, face); cx = x + (w / 2 if align == 'left' else 0 if align == 'center' else -w / 2)
    c.save(); c.translate(cx, y - size * 0.35); c.scale(k, k); c.rotate(rot)
    text(c, s, 0, size * 0.35, size, col, face, 'center'); c.restore()

def snowflake(c, x, y, r, col, a=1.0):
    p = paint(hexc(col, a), 'stroke', max(2, r / 5))
    for i in range(3):
        ang = math.pi / 3 * i; dx, dy = math.cos(ang) * r, math.sin(ang) * r
        c.drawLine(x - dx, y - dy, x + dx, y + dy, p)

def flame(c, x, y, s, col='#E5533F'):
    p = skia.Path(); p.moveTo(x, y - 60 * s)
    p.cubicTo(x + 40 * s, y - 20 * s, x + 38 * s, y + 30 * s, x, y + 36 * s)
    p.cubicTo(x - 38 * s, y + 30 * s, x - 40 * s, y - 10 * s, x - 10 * s, y - 30 * s)
    p.cubicTo(x - 6 * s, y - 10 * s, x + 4 * s, y - 40 * s, x, y - 60 * s)
    c.drawPath(p, paint(hexc(col))); c.drawCircle(x, y + 14 * s, 14 * s, paint(hexc(YEL)))

def tube(c, x, y, s=1.0):
    rrect(c, x - 34 * s, y - 150 * s, x + 34 * s, y + 110 * s, 34 * s, WHITE, INK, 6)
    c.drawRoundRect(skia.Rect.MakeLTRB(x - 28 * s, y - 20 * s, x + 28 * s, y + 104 * s), 28 * s, 28 * s, paint(hexc('#B3122E')))
    rrect(c, x - 44 * s, y - 182 * s, x + 44 * s, y - 140 * s, 10 * s, '#7A4FBF')

# ------------------------------------------------------------------ scenes
def s_hook(c, t):            # 0: ALWAYS COLD / ALWAYS TIRED (fully visible at frame 0)
    c.clear(hexc('#E9F2FB'))
    for x, y, r, v in SNOW:
        yy = (y + v * t) % (H + 40) - 20; snowflake(c, x + 18 * math.sin(t * 2 + y), yy, r, '#9CC3EA', 0.9)
    sh = 7 * math.sin(t * 38)  # shiver
    text(c, 'ALWAYS', 70, 430, 190, NAVY, 'anton'); text(c, 'COLD.', 70 + sh, 610, 190, BLUE, 'anton')
    text(c, 'ALWAYS', 70, 820, 190, NAVY, 'anton'); text(c, 'TIRED.', 70, 1000, 190, RED, 'anton')
    c.save(); c.translate(820 + sh * 0.6, 1320)
    split(c, 0, 0, 1.25, 'think' if (t % 2.4) < 1.6 else 'shock', sweat=False)
    rrect(c, -150, -120, 150, -70, 25, '#C8322B')     # scarf
    rrect(c, 60, -95, 110, 60, 20, '#C8322B')
    c.restore()
    if t % 2.4 > 1.5:
        text(c, 'z', 960, 1080 - 40 * ((t % 2.4) - 1.5), 70, MUTE, 'anton'); text(c, 'z', 1000, 1010 - 40 * ((t % 2.4) - 1.5), 50, MUTE, 'anton')

def s_test(c, t, t0):        # 1: ONE BLOOD TEST TELLS YOU WHY
    paper(c)
    pop_text(c, 'ONE BLOOD TEST', 70, 430, 150, NAVY, t, t0)
    pop_text(c, 'TELLS YOU WHY', 70, 600, 150, INK, t, t0 + B(1))
    k = k_in(t, t0 + B(2));
    if k > 0:
        c.save(); c.translate(540, 1050 + (1 - k) * 600); c.rotate(-8 + 4 * math.sin(t * 6)); tube(c, 0, 0, 1.6); c.restore()
        pop_text(c, 'TSH', 700, 1010, 90, '#7A4FBF', t, t0 + B(2.5))

def s_back(c, t, t0):        # 2: ...AND IT'S BACKWARDS.
    paper(c)
    pop_text(c, '...AND IT\'S', 70, 520, 150, NAVY, t, t0)
    f = ease(prog(t, t0 + B(1), t0 + B(2.2)))
    c.save(); c.translate(540, 720); c.rotate(180 * f)
    text(c, 'BACKWARDS.', 0, 60, 170, RED, 'anton', 'center'); c.restore()
    split(c, 540, 1300, 1.05, 'think', emote='?', emote_k=k_in(t, t0 + B(2)))

def dial(c, cx, cy, r, val, label):
    arc = skia.Path(); arc.addArc(skia.Rect.MakeLTRB(cx - r, cy - r, cx + r, cy + r), 180, 180)
    c.drawPath(arc, paint(hexc('#E6DFC8'), 'stroke', 46))
    for a0, a1, col in ((180, 60, BLUE), (240, 60, '#2F7D4F'), (300, 60, RED)):
        p = skia.Path(); p.addArc(skia.Rect.MakeLTRB(cx - r, cy - r, cx + r, cy + r), a0, a1); c.drawPath(p, paint(hexc(col), 'stroke', 40))
    ang = math.radians(180 + 180 * val)
    c.drawLine(cx, cy, cx + math.cos(ang) * (r - 30), cy + math.sin(ang) * (r - 30), paint(hexc(INK), 'stroke', 14))
    c.drawCircle(cx, cy, 22, paint(hexc(INK)))
    text(c, 'SLOW', cx - r, cy + 80, 44, BLUE, 'anton', 'center'); text(c, 'FAST', cx + r, cy + 80, 44, RED, 'anton', 'center')

def s_dial(c, t, t0):        # 3: thyroid = speed dial
    paper(c)
    pop_text(c, 'YOUR THYROID', 70, 380, 130, NAVY, t, t0)
    pop_text(c, "= YOUR BODY'S SPEED", 70, 520, 92, INK, t, t0 + B(1))
    v = 0.5 + 0.06 * math.sin(t * 5) - 0.36 * ease(prog(t, t0 + B(2.5), t0 + B(3.6)))
    dial(c, 540, 1080, 330, v, '')

def gland(c, x, y, s, col='#C2185B'):
    for dx in (-1, 1):
        c.drawOval(skia.Rect.MakeXYWH(x + dx * 70 * s - 55 * s, y - 80 * s, 110 * s, 170 * s), paint(hexc(col)))
    c.drawRect(skia.Rect.MakeLTRB(x - 40 * s, y - 10 * s, x + 40 * s, y + 30 * s), paint(hexc(col)))

def arrow(c, x0, y0, x1, y1, col, w=16):
    c.drawLine(x0, y0, x1, y1, paint(hexc(col), 'stroke', w)); ang = math.atan2(y1 - y0, x1 - x0)
    p = skia.Path(); p.moveTo(x1 + math.cos(ang) * 30, y1 + math.sin(ang) * 30)
    for da in (2.5, -2.5): p.lineTo(x1 + math.cos(ang + da) * 40, y1 + math.sin(ang + da) * 40)
    p.close(); c.drawPath(p, paint(hexc(col)))

def s_pit(c, t, t0, harder=False):   # 4/5: pituitary pushes with TSH
    paper(c)
    if not harder:
        pop_text(c, 'THE PITUITARY', 70, 380, 130, NAVY, t, t0)
        pop_text(c, 'PUSHES IT WITH TSH', 70, 510, 92, '#7A4FBF', t, t0 + B(1))
    else:
        pop_text(c, 'THYROID LOW?', 70, 380, 130, BLUE, t, t0)
        pop_text(c, 'IT PUSHES HARDER', 70, 510, 100, RED, t, t0 + B(1))
    c.drawOval(skia.Rect.MakeXYWH(420, 640, 240, 170), paint(hexc('#7A4FBF')))
    text(c, 'PITUITARY', 540, 860, 40, '#7A4FBF', 'anton', 'center')
    gs = 1.0 if not harder else 0.75
    gland(c, 540, 1300, 1.3 * gs, '#C2185B' if not harder else '#E08AA8')
    text(c, 'THYROID', 540, 1480, 46, '#C2185B', 'anton', 'center')
    n = 1 if not harder else 3
    for i in range(n):
        ph = ((t - t0) * (1.2 if not harder else 2.4) + i / n) % 1.0
        y = lerp(880, 1170, ph); x = 540 + (i - (n - 1) / 2) * 120
        arrow(c, x, y - 60, x, y, '#7A4FBF', 14 if not harder else 18)
        text(c, 'TSH', x + 40, y - 20, 40, '#7A4FBF', 'anton')
    if harder:
        lv = ease(prog(t, t0 + B(1.5), t0 + B(3.5)))
        rrect(c, 880, 650, 960, 1250, 30, WHITE, INK, 5)
        c.drawRoundRect(skia.Rect.MakeLTRB(886, 1244 - 588 * (0.2 + 0.78 * lv), 954, 1244), 26, 26, paint(hexc(RED)))
        text(c, 'TSH', 920, 1310, 50, RED, 'anton', 'center')

def s_stamp(c, t, t0):
    s_pit(c, t, t0 - B(4), True)
    k = k_in(t, t0, 0.3)
    if k > 0:
        c.save(); c.translate(500, 1000); c.rotate(-8); c.scale(2.2 - 1.2 * k, 2.2 - 1.2 * k)
        rrect(c, -420, -150, 420, 150, 30, WHITE, RED, 12)
        text(c, 'LOW THYROID', 0, -20, 110, BLUE, 'anton', 'center'); text(c, '= HIGH TSH', 0, 105, 110, RED, 'anton', 'center')
        c.restore()

def card(c, t, t0, hypo):
    c.clear(hexc(ICE if hypo else FIRE))
    if hypo:
        for x, y, r, v in SNOW[:30]: snowflake(c, x, (y + v * t * 0.6) % H, r, '#B9D6F2', 0.8)
    col = BLUE if hypo else RED
    pop_text(c, 'HYPOTHYROID' if hypo else 'HYPERTHYROID', 70, 330, 140, col, t, t0)
    items = (['Cold', 'Tired', 'Weight ↑', 'Constipated', 'Dry skin'] if hypo else
             ['Hot', 'Shaky', 'Weight ↓', 'Racing heart', 'Anxious'])
    for i, it in enumerate(items):
        k = k_in(t, t0 + B(1 + i * 0.7))
        if k <= 0: continue
        y = 480 + i * 120
        c.save(); c.translate(70, y); c.scale(k, k)
        rrect(c, 0, 0, 560, 96, 48, WHITE, col, 5); text(c, it, 40, 66, 56, INK, 'nbl'); c.restore()
    kk = k_in(t, t0 + B(4.6))
    if kk > 0:
        c.save(); c.translate(820, 760); c.scale(kk, kk)
        c.drawCircle(0, 0, 160, paint(hexc(col))); text(c, 'TSH', 0, -20, 80, WHITE, 'anton', 'center')
        text(c, '↑' if hypo else '↓', 0, 110, 130, YEL, 'anton', 'center'); c.restore()
    pop_text(c, "usually Hashimoto's" if hypo else 'usually Graves', 70, 1200, 84, NAVY, t, t0 + B(5.6), 'anton')
    if hypo: snowflake(c, 900, 420, 60, BLUE)
    else: flame(c, 900, 420, 1.3)

def s_sign(c, t, t0):
    paper(c)
    pop_text(c, 'ONE SIGN', 70, 420, 170, NAVY, t, t0)
    pop_text(c, 'GIVES GRAVES', 70, 600, 150, RED, t, t0 + B(1))
    pop_text(c, 'AWAY...', 70, 770, 150, RED, t, t0 + B(2))
    split(c, 540, 1300, 1.35, 'shock', emote='!', emote_k=k_in(t, t0 + B(1)), sweat=True, hop=18 * abs(math.sin((t - t0) * 5)))

def s_eyes(c, t, t0):
    paper(c)
    pop_text(c, 'BULGING EYES', 70, 400, 150, RED, t, t0)
    x, y, w, h = PHOTO
    rrect(c, x - 10, y - 10, x + w + 10, y + h + 10, 24, WHITE, RED, 8)
    c.drawRect(skia.Rect.MakeXYWH(x, y, w, h), paint(hexc('#E9E1D6')))
    text(c, 'Jonathan Trobe MD, CC BY 3.0', x + w / 2, y + h + 50, 26, MUTE, 'nb', 'center')
    pop_text(c, 'exophthalmos', 70, 560, 70, NAVY, t, t0 + B(0.5), 'nbl')
    if t > t0 + B(2):
        rich(c, [('Antibodies swell the tissue ', INK), ('behind the eyes', RED), ('. No other cause of hyperthyroidism does this.', INK)], 90, 1240, 52, 880, 'nbl')
    split(c, 900, 1600, 0.8, 'shock', emote='!', emote_k=1.0)

def s_send(c, t, t0):
    c.clear(hexc(YEL))
    pop_text(c, 'SEND THIS TO', 70, 420, 150, NAVY, t, t0)
    pop_text(c, 'YOUR FRIEND', 70, 590, 150, NAVY, t, t0 + B(0.5))
    pop_text(c, "WHO'S ALWAYS", 70, 760, 150, RED, t, t0 + B(1))
    pop_text(c, 'COLD', 70, 930, 150, BLUE, t, t0 + B(1.5))
    snowflake(c, 560, 870, 60, BLUE)
    pop_text(c, 'treatment → caption', 70, 1120, 64, INK, t, t0 + B(2.5), 'nbl')
    split(c, 840, 1420, 1.0, 'wink', emote='*', emote_k=k_in(t, t0 + B(1)), arm=195)

def s_end(c, t, t0):
    c.clear(hexc(NAVY))
    pop_text(c, 'FOLLOW FOR', 540, 560, 140, WHITE, t, t0, 'anton', 'center')
    pop_text(c, 'ONE SPLIT A DAY', 540, 720, 120, YEL, t, t0 + B(0.5), 'anton', 'center')
    c.drawImageRect(K.ICON, skia.Rect.MakeXYWH(440, 820, 200, 200), K.SAMP)
    split(c, 540, 1350, 1.2, 'wink', emote='*', emote_k=1.0, arm=195, hop=14 * abs(math.sin((t - t0) * 5)))

SCENES = [s_hook, s_test, s_back, s_dial, lambda c, t, t0: s_pit(c, t, t0), lambda c, t, t0: s_pit(c, t, t0, True),
          s_stamp, lambda c, t, t0: card(c, t, t0, True), lambda c, t, t0: card(c, t, t0, False), s_sign, s_eyes, s_send, s_end]

def frame(t):
    s = skia.Surface(W, H); c = s.getCanvas()
    i = max(j for j in range(len(SCENES)) if SC[j] <= t)
    t0 = SC[i]
    if i == 0: s_hook(c, t)
    else: SCENES[i](c, t, t0)
    # punch-in on every cut
    chrome(c, t)
    if i > 0 and t - t0 < 0.08: c.drawRect(skia.Rect.MakeWH(W, H), paint(hexc(WHITE, 0.5 * (1 - (t - t0) / 0.08))))
    return s.makeImageSnapshot()

if __name__ == '__main__':
    if sys.argv[1] == 'stills':
        for ts in sys.argv[2:]: frame(float(ts)).save(f'thy_{ts}.png')
    elif sys.argv[1] == 'video':
        NF = int(DUR * FPS)
        p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                              '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', sys.argv[2]], stdin=subprocess.PIPE)
        for f in range(NF):
            p.stdin.write(frame(f / FPS).toarray(colorType=skia.kRGBA_8888_ColorType).tobytes())
        p.stdin.close(); p.wait(); print('wrote', sys.argv[2], round(DUR, 2))
