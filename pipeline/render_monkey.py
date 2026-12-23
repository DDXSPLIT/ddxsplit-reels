# Monkey Medicine renderer: python3 render_monkey.py <episode.json>
# Needs sheet.png (transparent sprite sheet), bg.png, diag.png, fonts/ in cwd.
import json, math, os, subprocess, sys, textwrap
import numpy as np
from PIL import Image, ImageDraw, ImageFont

EP = json.load(open(sys.argv[1]))
OUT = EP.get('out', 'monkey.mp4')
W, H, FPS, SR = 1080, 1920, 30, 44100
FONT = 'fonts'
# Readable fonts: Nunito Black for speech, Lilita One for titles (both OFL)
fB = ImageFont.truetype(f'{FONT}/Nunito.ttf', 62)
try:
    fB.set_variation_by_name('Black')
except Exception:
    pass
fT = ImageFont.truetype(f'{FONT}/LilitaOne-Regular.ttf', 118)
fS = ImageFont.truetype(f'{FONT}/LilitaOne-Regular.ttf', 50)
fN = ImageFont.truetype(f'{FONT}/LilitaOne-Regular.ttf', 40)
fE = ImageFont.truetype(f'{FONT}/LilitaOne-Regular.ttf', 92)

# ---------- sprites ----------
sheet = Image.open('sheet.png').convert('RGBA')
CELLS = {  # x0, y0, x1, y1 on the sheet (generous, to keep sparks and bolts)
    'D_neutral': (30, 5, 330, 345), 'D_talk': (350, 5, 680, 345), 'D_point': (690, 5, 1010, 345), 'D_facepalm': (1030, 5, 1300, 345),
    'P_icecream': (30, 380, 330, 740), 'P_pain': (340, 380, 650, 740), 'P_confused': (690, 380, 960, 740), 'P_happy': (1010, 380, 1320, 740),
}
if EP.get('grid'):  # auto-split a cols x rows sprite sheet, names in reading order
    gc, gr, names = EP['grid']['cols'], EP['grid']['rows'], EP['grid']['names']
    cw_, ch_ = sheet.width // gc, sheet.height // gr
    CELLS = {nm: ((i % gc) * cw_, (i // gc) * ch_, (i % gc + 1) * cw_, (i // gc + 1) * ch_) for i, nm in enumerate(names)}
SPR = {}
for k, box in CELLS.items():
    im = sheet.crop(box)
    bb = im.getchannel('A').point(lambda v: 255 if v > 30 else 0).getbbox()
    im = im.crop(bb)
    sc = EP.get('scale', {}).get(k[0], EP.get('sprite_scale', 2.35))
    SPR[k] = im.resize((int(im.width * sc), int(im.height * sc)), Image.NEAREST)


def cover(im):
    iw, ih = im.size; s = max(W / iw, H / ih)
    im = im.resize((math.ceil(iw * s), math.ceil(ih * s)), Image.LANCZOS)
    return im.crop(((im.width - W) // 2, (im.height - H) // 2, (im.width - W) // 2 + W, (im.height - H) // 2 + H))


BG = cover(Image.open('bg.png').convert('RGB')).convert('RGBA')
DG = Image.open('diag.png').convert('RGB')
DGb = DG.resize((int(W * 1.12), int(H * 1.12)), Image.LANCZOS)

# ---------- timeline ----------
CPS = float(EP.get('cps', 28.0))  # typing speed
beats, t = [], 0.0
for b in EP['beats']:
    b = dict(b)
    b['t0'] = t
    typ = len(b.get('text', '')) / CPS
    b['typ'] = typ
    b['dur'] = b.get('dur', typ + b.get('hold', 0.85))
    t += b['dur']
    beats.append(b)
END = t + EP.get('end_card', 1.6)
NF = int(END * FPS)
HOME = EP.get('home', {'P': 290, 'D': 790})  # x centers
FLOOR = 1600


def beat_at(tt):
    cur = beats[0]
    for b in beats:
        if b['t0'] <= tt: cur = b
    return cur


def last_pose(who, tt):
    pose = EP['start_pose'][who]
    for b in beats:
        if b['t0'] <= tt and who in b.get('poses', {}): pose = b['poses'][who]
    return pose


def present(who, tt):
    on = EP['start_on'][who]
    for b in beats:
        if b['t0'] <= tt and who in b.get('enter', []): on = b['t0']
    return on


def wrap(d, text, font, maxw):
    words, lines, cur = text.split(), [], ''
    for w in words:
        test = (cur + ' ' + w).strip()
        if d.textlength(test, font=font) <= maxw: cur = test
        else: lines.append(cur); cur = w
    if cur: lines.append(cur)
    return lines


def bubble(img, d, text, cx, top_y, tail_x, shown, name=None):
    maxw = 820
    lines = wrap(d, text, fB, maxw - 80)
    lh = 76
    bw = max(d.textlength(l, font=fB) for l in lines) + 80
    bh = lh * len(lines) + 56
    x0 = int(min(max(cx - bw / 2, 30), W - 30 - bw)); y0 = int(top_y - bh)
    # pixel-style box: black border, white fill, chunky corners
    d.rectangle((x0 + 8, y0, x0 + bw - 8, y0 + bh), fill='black')
    d.rectangle((x0, y0 + 8, x0 + bw, y0 + bh - 8), fill='black')
    d.rectangle((x0 + 14, y0 + 6, x0 + bw - 14, y0 + bh - 6), fill='white')
    d.rectangle((x0 + 6, y0 + 14, x0 + bw - 6, y0 + bh - 14), fill='white')
    tx = int(min(max(tail_x, x0 + 40), x0 + bw - 40))
    for i, w in enumerate((34, 26, 18, 10)):  # stepped tail
        d.rectangle((tx - w // 2 - 6, y0 + bh - 8 + i * 12, tx + w // 2 + 6, y0 + bh + 4 + i * 12), fill='black')
        d.rectangle((tx - w // 2, y0 + bh - 14 + i * 12, tx + w // 2, y0 + bh - 2 + i * 12), fill='white')
    n = shown
    y = y0 + 22
    for l in lines:
        seg = l[:max(0, n)]; n -= len(l) + 1
        d.text((x0 + 40, y), seg, font=fB, fill=(20, 20, 30))
        y += lh
    if name:
        d.text((x0 + 22, y0 - 48), name, font=fN, fill='white', stroke_width=5, stroke_fill='black')


# ---------- animated scenes: rep (skin-peeled arm, muscle grows each strict rep) and swing (bad form) ----------
LW, LH = 270, 480
SH_X, SH_Y, UA, FA = 128, 236, 98, 88


def _ease(u):
    u = min(1, max(0, u)); return u * u * (3 - 2 * u)


def rep_state(tt, b):
    """angle (0 = arm down, AMAX = curled), contraction 0..1, growth g"""
    AMAX = 2.35
    n = b.get('rep', 1); u = tt - b['t0']
    g0 = 1 + 0.38 * (n - 2) if n > 1 else 1.0
    g1 = 1 + 0.38 * (n - 1)
    if b.get('flex'):
        return AMAX, 1.0, 1 + 0.38 * (n - 1) + 0.05 * math.sin(u * 6)
    up, top = 0.75, 0.2
    if u < up: c = _ease(u / up); g = g0 + (g1 - g0) * c
    elif u < up + top: c = 1; g = g1
    else: c = 1 - min(1, (u - up - top) / max(0.3, b['dur'] - up - top - 0.15)); g = g1
    return AMAX * c, c, g


def rep_frame(tt, b):
    a, c, g = rep_state(tt, b)
    im = Image.new('RGB', (LW, LH), (16, 20, 44))
    d = ImageDraw.Draw(im)
    for y in range(0, LH, 12): d.line((0, y, LW, y), fill=(22, 28, 58))
    FUR, FURD, SKIN, MUS, MUSD = (150, 92, 50), (92, 54, 28), (246, 186, 160), (214, 48, 58), (130, 20, 34)
    ex, ey = SH_X, SH_Y + UA
    hx, hy = ex + FA * math.sin(a), ey + FA * math.cos(a)
    tw = int(40 + 11 * (g - 1))
    # monkey upper body: tank top torso, head with face, then the working arm
    TANK, TANKD = (250, 204, 40), (170, 130, 10)
    d.rounded_rectangle((8, SH_Y - 20, SH_X + 8, LH + 30), radius=34, fill=FURD)
    d.rounded_rectangle((12, SH_Y - 16, SH_X + 4, LH + 30), radius=32, fill=FUR)
    d.rounded_rectangle((26, SH_Y + 4, SH_X - 14, LH + 10), radius=14, fill=TANKD); d.rounded_rectangle((29, SH_Y + 7, SH_X - 17, LH + 10), radius=12, fill=TANK)
    hcx, hcy, hr = 70, SH_Y - 56, 40
    d.ellipse((hcx - hr - 10, hcy - 12, hcx - hr + 10, hcy + 8), fill=SKIN); d.ellipse((hcx + hr - 10, hcy - 12, hcx + hr + 10, hcy + 8), fill=SKIN)
    d.ellipse((hcx - hr, hcy - hr, hcx + hr, hcy + hr), fill=FURD); d.ellipse((hcx - hr + 3, hcy - hr + 3, hcx + hr - 3, hcy + hr - 3), fill=FUR)
    d.ellipse((hcx - 22, hcy - 8, hcx + 26, hcy + 28), fill=(232, 190, 140))
    strain = c > 0.5
    for ex_ in (hcx - 10, hcx + 12):
        if strain: d.line((ex_ - 5, hcy - 4, ex_ + 5, hcy), fill=(30, 20, 20), width=3)
        else: d.ellipse((ex_ - 4, hcy - 8, ex_ + 4, hcy + 2), fill=(30, 20, 20))
    if strain: d.rectangle((hcx - 6, hcy + 12, hcx + 14, hcy + 20), fill=(90, 40, 30)); d.rectangle((hcx - 4, hcy + 13, hcx + 12, hcy + 15), fill='white')
    else: d.arc((hcx - 6, hcy + 6, hcx + 16, hcy + 22), 20, 160, fill=(90, 40, 30), width=3)
    d.line((SH_X, SH_Y, ex, ey), fill=FURD, width=tw + 6); d.line((ex, ey, hx, hy), fill=FURD, width=36)
    d.line((SH_X, SH_Y, ex, ey), fill=FUR, width=tw); d.line((ex, ey, hx, hy), fill=FUR, width=30)
    for (px, py, r) in ((SH_X, SH_Y, tw // 2 + 3), (ex, ey, 18)):
        d.ellipse((px - r, py - r, px + r, py + r), fill=FURD); d.ellipse((px - r + 3, py - r + 3, px + r - 3, py + r - 3), fill=FUR)
    # dumbbell in hand (bar perpendicular to forearm)
    pxv, pyv = math.cos(a), -math.sin(a)
    d.line((hx - 26 * pxv, hy - 26 * pyv, hx + 26 * pxv, hy + 26 * pyv), fill=(170, 170, 180), width=6)
    for k in (-1, 1):
        cx_, cy_ = hx + k * 26 * pxv, hy + k * 26 * pyv
        d.ellipse((cx_ - 12, cy_ - 12, cx_ + 12, cy_ + 12), fill=(40, 40, 48)); d.ellipse((cx_ - 7, cy_ - 7, cx_ + 7, cy_ + 7), fill=(70, 70, 80))
    d.ellipse((hx - 11, hy - 11, hx + 11, hy + 11), fill=(222, 176, 120))
    # skin-peeled window on the front of the upper arm, biceps inside
    mx, my = SH_X + 8 + 4 * (g - 1), SH_Y + UA * 0.5 - 8 * c
    bw, bh = (15 + 6 * c) * g, (38 - 6 * c) * (0.9 + 0.1 * g)
    d.ellipse((mx - bw - 5, my - bh - 5, mx + bw + 5, my + bh + 5), fill=SKIN)
    for k in range(9):  # jagged peeled edge
        ang = k / 9 * 2 * math.pi; rx, ry = mx + (bw + 6) * math.cos(ang), my + (bh + 6) * math.sin(ang)
        d.rectangle((rx - 2, ry - 2, rx + 2, ry + 2), fill=SKIN)
    if c > 0.4:
        gl = Image.new('RGBA', (LW, LH), (0, 0, 0, 0)); gd = ImageDraw.Draw(gl)
        e = 6 + 4 * c; gd.ellipse((mx - bw - e, my - bh - e, mx + bw + e, my + bh + e), fill=(255, 150, 40, int(110 * c)))
        im = Image.alpha_composite(im.convert('RGBA'), gl).convert('RGB'); d = ImageDraw.Draw(im)
    d.ellipse((mx - bw, my - bh, mx + bw, my + bh), fill=MUSD); d.ellipse((mx - bw + 2, my - bh + 2, mx + bw - 2, my + bh - 2), fill=MUS)
    for k in (-0.5, 0, 0.5):
        d.line((mx + k * bw, my - bh * 0.8, mx + k * bw * 1.2, my + bh * 0.8), fill=MUSD, width=1)
    d.rectangle((mx - bw * 0.35, my - bh * 0.55, mx - bw * 0.1, my - bh * 0.2), fill=(250, 120, 120))
    if b.get('flex'):
        for k in range(6):
            ang = tt * 3 + k; rx, ry = mx + 70 * math.cos(ang), my - 10 + 70 * math.sin(ang)
            d.rectangle((rx - 2, ry - 6, rx + 2, ry + 6), fill=(255, 220, 80)); d.rectangle((rx - 6, ry - 2, rx + 6, ry + 2), fill=(255, 220, 80))
    img = im.resize((W, H), Image.NEAREST).convert('RGBA')
    dd = ImageDraw.Draw(img)
    n = b.get('rep', 1)
    label = 'GAINS!' if b.get('flex') else f'REP {n}'
    dd.text((W // 2, 215), label, font=fT, fill=(255, 214, 64), anchor='mm', stroke_width=12, stroke_fill='black')
    u = tt - b['t0']
    if not b.get('flex') and u > 0.95 and c > 0.02:
        cnt = min(3, 1 + int((u - 0.95) / 0.45))
        dd.text((W // 2, 335), 'LOWER SLOWLY... ' + str(cnt), font=fS, fill='white', anchor='mm', stroke_width=6, stroke_fill='black')
    if b.get('flex'):
        dd.text((W // 2, 330), '(growth exaggerated for fun)', font=fN, fill='white', anchor='mm', stroke_width=5, stroke_fill='black')
    return img


def swing_frame(tt, b):
    img = BG.copy()
    sp = SPR[b.get('poses', {}).get('P', EP['start_pose']['P'])]
    sc = EP.get('swing_scale', 1.2)
    sp = sp.resize((int(sp.width * sc), int(sp.height * sc)), Image.NEAREST)
    ang = 13 * math.sin(2 * math.pi * (tt - b['t0']) / 0.8)
    big = Image.new('RGBA', (sp.width * 2, sp.height * 2), (0, 0, 0, 0)); big.alpha_composite(sp, (sp.width // 2, sp.height - 0))
    rot = big.rotate(ang, resample=Image.NEAREST, center=(sp.width, sp.height * 2 - 10))
    x0 = W // 2 - rot.width // 2; y0 = FLOOR + 40 - rot.height
    img.alpha_composite(rot, (x0, y0))
    d = ImageDraw.Draw(img)
    if (tt * 3) % 1 < 0.6:  # flashing pain burst at the lower back
        cx_, cy_ = W // 2 - int(sp.width * 0.28), FLOOR - int(sp.height * 0.42)
        for k in range(8):
            q = k / 8 * 2 * math.pi
            d.line((cx_ + 20 * math.cos(q), cy_ + 20 * math.sin(q), cx_ + 60 * math.cos(q), cy_ + 60 * math.sin(q)), fill=(235, 40, 40), width=10)
    if tt - b['t0'] > 0.4 or b.get('who') == 'D':
        d.text((W // 2, 650), 'X  SWINGING', font=fE, fill=(240, 60, 60), anchor='mm', stroke_width=10, stroke_fill='black')
    return img


def frame(tt):
    b = beat_at(tt)
    scene = b.get('scene', 'room')
    if scene in ('diag', 'rep', 'swing'):
        if scene == 'diag':
            s0 = min(x['t0'] for x in beats if x.get('scene') == 'diag')
            s1 = max(x['t0'] + x['dur'] for x in beats if x.get('scene') == 'diag')
            z = (tt - s0) / max(0.1, s1 - s0)
            cw, ch = int(DGb.width / (1 + 0.1 * z)), int(DGb.height / (1 + 0.1 * z))
            cw, ch = min(cw, DGb.width), min(ch, DGb.height)
            img = DGb.crop(((DGb.width - cw) // 2, (DGb.height - ch) // 2 - int(40 * z), (DGb.width - cw) // 2 + cw, (DGb.height - ch) // 2 + ch - int(40 * z))).resize((W, H), Image.BILINEAR).convert('RGBA')
        elif scene == 'rep':
            img = rep_frame(tt, b)
        else:
            img = swing_frame(tt, b)
        d = ImageDraw.Draw(img)
        coach = scene == 'diag' or (b.get('who') == 'D' and scene != 'rep')
        sm = None
        if coach:
            sp = SPR[b.get('poses', {}).get('D', EP.get('diag_pose', 'D_talk'))]
            sm = sp.resize((int(sp.width * 0.62), int(sp.height * 0.62)), Image.NEAREST)
            bob = int(5 * math.sin(tt * 9))
            img.alpha_composite(sm, (W - sm.width - 30, H - sm.height - 120 + bob))
        if b.get('text'):
            shown = int((tt - b['t0']) * CPS)
            if scene == 'rep':
                bubble(img, d, b['text'], W // 2, 600, W // 2, shown, name=EP.get('diag_name', 'DR. MONKEY') if b.get('who') == 'D' else EP.get('p_name'))
            elif sm is not None:
                bubble(img, d, b['text'], W // 2, H - sm.height - 170, W - sm.width // 2 - 30, shown, name=EP.get('diag_name', 'DR. MONKEY'))
            else:
                bubble(img, d, b['text'], W // 2, H - 230, W // 3, shown, name=EP.get('p_name'))
    else:
        img = BG.copy()
        d = ImageDraw.Draw(img)
        for who in ('P', 'D'):
            on = present(who, tt)
            if on is None or tt < on: continue
            pose = last_pose(who, tt)
            sp = SPR[pose]
            x = HOME[who]
            if who == 'D' and tt - on < 0.35 and on > 0:
                u = (tt - on) / 0.35; x = int(1400 + (HOME['D'] - 1400) * (1 - (1 - u) ** 3))
            speaking = b.get('who') == who and (tt - b['t0']) < b['typ']
            bob = int(6 * math.sin(tt * 4 + (0 if who == 'P' else 1.7)))
            sx = sp
            if speaking:
                sq = 1 + 0.025 * math.sin(tt * 40)
                sx = sp.resize((int(sp.width * (2 - sq)), int(sp.height * sq)), Image.NEAREST)
            dx = 0
            if pose in EP.get('shake_poses', ['P_pain']) and tt - b['t0'] < 1.2: dx = int(12 * math.sin(tt * 70))
            img.alpha_composite(sx, (int(x - sx.width / 2 + dx), FLOOR - sx.height + bob))
        if b.get('who') in ('P', 'D') and b.get('text'):
            who = b['who']; sp = SPR[last_pose(who, tt)]
            head_top = FLOOR - sp.height
            shown = int((tt - b['t0']) * CPS)
            bubble(img, d, b['text'], HOME[who], head_top - 40, HOME[who], shown)
        # cold flash on pain
        if b.get('fx') in ('freeze', 'whistle') and tt - b['t0'] < 0.6:
            a = int(150 * (1 - (tt - b['t0']) / 0.6))
            img.alpha_composite(Image.new('RGBA', (W, H), (140, 210, 255, a)))
    d = ImageDraw.Draw(img)
    # top banner
    d.rectangle((0, 0, W, 110), fill=(18, 14, 30))
    d.text((W // 2, 58), EP.get('series', 'MONKEY MEDICINE') + ' #' + str(EP['number']), font=fS, fill=(255, 214, 64), anchor='mm')
    if tt < EP.get('hook_secs', 3.4):
        hk = EP['hook']
        for j, line in enumerate(hk):
            col = (255, 214, 64) if j == len(hk) - 1 else 'white'
            d.text((W // 2, 215 + j * 112), line, font=fT, fill=col, anchor='mm', stroke_width=12, stroke_fill='black')
    if tt > END - EP.get('end_card', 1.6):
        d.rectangle((0, 290, W, 590), fill=(18, 14, 30))
        d.text((W // 2, 385), 'FOLLOW FOR MORE', font=fE, fill=(255, 214, 64), anchor='mm')
        d.text((W // 2, 495), EP.get('series', 'MONKEY MEDICINE'), font=fE, fill='white', anchor='mm')
    d.text((W // 2, H - 62), EP.get('brand', 'Monkey Medicine'), font=fN, fill=(255, 255, 255), anchor='mm', stroke_width=5, stroke_fill='black')
    # white flash on scene change
    for x in beats:
        if x.get('flash') and 0 <= tt - x['t0'] < 0.1:
            img.alpha_composite(Image.new('RGBA', (W, H), (255, 255, 255, 200)))
    return img.convert('RGB')


ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                       '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', 'mk_v.mp4'], stdin=subprocess.PIPE)
for fi in range(NF):
    ff.stdin.write(frame(fi / FPS).tobytes())
ff.stdin.close(); ff.wait()

# ---------- 8-bit sound ----------
n = int(END * SR) + SR
mix = np.zeros(n, np.float32)
rng = np.random.default_rng(7)


def sq(freq, dur, vol, decay=8.0, duty=0.5):
    tt = np.arange(int(dur * SR)) / SR
    w = ((tt * freq) % 1.0 < duty).astype(np.float32) * 2 - 1
    return (w * np.exp(-tt * decay) * vol).astype(np.float32)


def put(sig, at):
    p = int(at * SR); e = min(n, p + len(sig)); mix[p:e] += sig[:e - p]


PITCH = {'P': [523, 587, 659, 698, 784], 'D': [196, 220, 247, 262, 294]}
for b in beats:
    if b.get('text') and b.get('who') in ('P', 'D') or b.get('scene') == 'diag':
        who = b.get('who') or 'D'
        for i, ch in enumerate(b['text']):
            if i % 2 == 0 and ch.isalnum():
                f = rng.choice(PITCH[who]) * rng.uniform(0.97, 1.03)
                put(sq(f, 0.05, 0.10, decay=40, duty=0.25), b['t0'] + i / CPS)
    if b.get('scene') == 'rep' and not b.get('flex'):
        tt0 = np.arange(int(0.7 * SR)) / SR
        put((np.sign(np.sin(2 * np.pi * np.cumsum(np.linspace(220, 520, len(tt0))) / SR)) * np.exp(-tt0 * 3) * 0.06).astype(np.float32), b['t0'])
    if b.get('flex'):
        for k, f in enumerate((523, 659, 784, 1047, 1319)): put(sq(f, 0.12, 0.11, decay=9), b['t0'] + k * 0.06)
    fx = b.get('fx')
    if fx == 'freeze':
        tt = np.arange(int(0.6 * SR)) / SR
        sweep = np.sign(np.sin(2 * np.pi * np.cumsum(np.linspace(1400, 180, len(tt))) / SR)) * np.exp(-tt * 4) * 0.16
        put(sweep.astype(np.float32), b['t0'])
    if fx == 'enter':
        tt = np.arange(int(0.3 * SR)) / SR
        put((rng.standard_normal(len(tt)) * np.sin(np.pi * tt / 0.3) * 0.05).astype(np.float32), b['t0'])
    if fx == 'win':
        for k, f in enumerate((523, 659, 784, 1047)): put(sq(f, 0.12, 0.12, decay=10), b['t0'] + k * 0.07)
    if fx == 'whistle':
        tt = np.arange(int(0.55 * SR)) / SR
        f = 2900 + 260 * np.sign(np.sin(2 * np.pi * 28 * tt))
        put((np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * np.minimum(1, tt * 40) * np.exp(-tt * 2.5) * 0.10).astype(np.float32), b['t0'])
    if fx == 'clang':
        put(sq(150, 0.25, 0.22, decay=12, duty=0.3) + sq(151.7, 0.25, 0.12, decay=12, duty=0.5), b['t0'])
    if fx == 'facepalm':
        put(sq(110, 0.18, 0.18, decay=18), b['t0'])
    if b.get('flash'):
        put(sq(880, 0.06, 0.06, decay=30), b['t0'])
for k, f in enumerate((392, 523, 659, 784)): put(sq(f, 0.14, 0.11, decay=9), END - 1.5 + k * 0.08)
mix = mix[:int(END * SR)]
mix.tofile('mk_a.f32')
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', 'mk_v.mp4', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', 'mk_a.f32',
                '-af', 'loudnorm=I=-16:TP=-1.5:LRA=11', '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-ar', '44100', '-shortest', OUT], check=True)
dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', OUT], capture_output=True, text=True).stdout)
au = np.frombuffer(subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', OUT, '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'], capture_output=True).stdout, np.float32)
tail = au[int((END - 1.5) * 16000):int((END - 0.9) * 16000)]
ok = abs(dur - END) < 0.3 and len(tail) and np.sqrt(np.mean(tail ** 2)) > 0.005
print(OUT, 'dur', round(dur, 2), 'end', round(END, 2), 'QA PASS' if ok else 'QA FAIL')
for b in beats: print(round(b['t0'], 2), b.get('who'), b.get('text', ''))
