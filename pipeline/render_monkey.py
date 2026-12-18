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


def frame(tt):
    b = beat_at(tt)
    scene = b.get('scene', 'room')
    if scene == 'diag':
        u = (tt - b['t0'])
        # find first diag beat start for continuous zoom
        s0 = min(x['t0'] for x in beats if x.get('scene') == 'diag')
        s1 = max(x['t0'] + x['dur'] for x in beats if x.get('scene') == 'diag')
        z = (tt - s0) / max(0.1, s1 - s0)
        cw, ch = int(DGb.width / (1 + 0.1 * z)), int(DGb.height / (1 + 0.1 * z))
        cw, ch = min(cw, DGb.width), min(ch, DGb.height)
        img = DGb.crop(((DGb.width - cw) // 2, (DGb.height - ch) // 2 - int(40 * z), (DGb.width - cw) // 2 + cw, (DGb.height - ch) // 2 + ch - int(40 * z))).resize((W, H), Image.BILINEAR).convert('RGBA')
        d = ImageDraw.Draw(img)
        # little doctor in the corner
        sp = SPR[b.get('poses', {}).get('D', EP.get('diag_pose', 'D_talk'))]
        sm = sp.resize((int(sp.width * 0.62), int(sp.height * 0.62)), Image.NEAREST)
        bob = int(5 * math.sin(tt * 9))
        img.alpha_composite(sm, (W - sm.width - 30, H - sm.height - 120 + bob))
        if b.get('text'):
            shown = int((tt - b['t0']) * CPS)
            bubble(img, d, b['text'], W // 2, H - sm.height - 170, W - sm.width // 2 - 30, shown, name=EP.get('diag_name', 'DR. MONKEY'))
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
