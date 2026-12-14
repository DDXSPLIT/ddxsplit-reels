# Render a 3D-explainer pilot reel: python3 render_pilot.py <id>   (id = ha | ks | bs)
# Needs: img/<key>.png, clip/<key>.mp4 (optional), <id>.mp3, <id>.align.json, fonts/
import json, os, subprocess, sys, math, re
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ID = sys.argv[1]
W, H, FPS = 1080, 1920, 30
TEMPO = float(os.environ.get('TEMPO', '1.07'))
ROOT = os.environ.get('ROOT', '.')
FONT = os.path.join(ROOT, 'fonts')
HOOK = {
    'ha': ['WHAT A HEART ATTACK', 'LOOKS LIKE INSIDE YOU'],
    'ks': ['WHY KIDNEY STONES', 'HURT THIS MUCH'],
    'bs': ['WHAT A BEE STING', 'DOES INSIDE YOU'],
}[ID]

words = json.load(open(f'{ID}.align.json'))
for w in words:
    w['t0'] /= TEMPO; w['t1'] /= TEMPO
END = words[-1]['t1'] + 0.9
NF = int(END * FPS)

# shots: one per section, starting at first word of the section (first shot at 0)
secs = []
for w in words:
    if not secs or secs[-1]['key'] != w['sec']:
        secs.append(dict(key=w['sec'], t0=w['t0']))
secs[0]['t0'] = 0.0
for i, s in enumerate(secs):
    s['t1'] = secs[i + 1]['t0'] if i + 1 < len(secs) else END


def cover(im, w=W, h=H):
    iw, ih = im.size; sc = max(w / iw, h / ih)
    im = im.resize((math.ceil(iw * sc), math.ceil(ih * sc)), Image.LANCZOS)
    x = (im.size[0] - w) // 2; y = (im.size[1] - h) // 2
    return im.crop((x, y, x + w, y + h))


# preload a slightly oversized base per shot (for Ken Burns zoom)
BASE = {}
CLIPS = {}
for s in secs:
    k = s['key'].rstrip('b') if s['key'].endswith('b') and len(s['key']) > 2 else s['key']
    s['img'] = k
    if k not in BASE:
        BASE[k] = cover(Image.open(f'img/{k}.png').convert('RGB'), int(W * 1.18), int(H * 1.18))
    cp = f'clip/{k}.mp4'
    if os.path.exists(cp) and k not in CLIPS and s['key'] == k:
        raw = subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', cp, '-vf',
                              f'scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps={FPS}',
                              '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
        n = len(raw) // (W * H * 3)
        if n > 5:
            CLIPS[k] = np.frombuffer(raw[:n * W * H * 3], np.uint8).reshape(n, H, W, 3)
            # drop the first few frames (often identical to the still) are fine; keep all
    s['clip'] = k if (k in CLIPS and s['key'] == k) else None

fT = ImageFont.truetype(f'{FONT}/Anton.ttf', 84)
fC = ImageFont.truetype(f'{FONT}/Anton.ttf', 104)
fS = ImageFont.truetype(f'{FONT}/Inter-Bold.ttf', 34)
YEL = (255, 214, 64)

# bottom/top gradient for legibility
grad = np.zeros((H, W, 1), np.float32)
for y in range(H):
    a = 0.0
    if y > H * 0.55: a = min(0.72, (y - H * 0.55) / (H * 0.45) * 0.9)
    if y < 420: a = max(a, 0.55 * (1 - y / 420))
    grad[y, :, 0] = a
grad3 = np.repeat(grad, 3, axis=2)

# caption chunks: up to 3 words, break after punctuation
chunks, cur = [], []
for w in words:
    cur.append(w)
    if len(cur) == 3 or re.search(r'[.,?!:]$', w['w']):
        chunks.append(cur); cur = []
if cur: chunks.append(cur)
for i, c in enumerate(chunks):
    c0 = c[0]['t0']; c1 = chunks[i + 1][0]['t0'] if i + 1 < len(chunks) else END
    for w in c: w['c0'], w['c1'] = c0, c1


def ease(x): return x * x * (3 - 2 * x)


def base_frame(t):
    for i, s in enumerate(secs):
        if s['t0'] <= t < s['t1'] or i == len(secs) - 1:
            break
    d = max(0.01, s['t1'] - s['t0']); u = min(1.0, (t - s['t0']) / d)
    if s['clip']:
        fr = CLIPS[s['clip']]; n = len(fr)
        rate = max(0.55, min(1.0, (n / FPS) / d))
        idx = int((t - s['t0']) * FPS * rate)
        if idx < n:
            img = Image.fromarray(fr[idx])
        else:
            extra = (idx - n + 1) / FPS
            last = Image.fromarray(fr[-1]); z = 1 + 0.04 * extra
            img = last.resize((int(W * z), int(H * z)), Image.BILINEAR)
            img = img.crop(((img.size[0] - W) // 2, (img.size[1] - H) // 2, (img.size[0] - W) // 2 + W, (img.size[1] - H) // 2 + H))
    else:
        b = BASE[s['img']]; bw, bh = b.size
        zin = (i % 2 == 0)
        z = 1.0 + 0.12 * (ease(u) if zin else 1 - ease(u))
        cw, ch = int(bw / z), int(bh / z)
        px = (bw - cw) * (0.5 + 0.08 * (1 if i % 3 == 0 else -1) * (u - 0.5))
        py = (bh - ch) * (0.5 + 0.06 * (u - 0.5))
        img = b.crop((int(px), int(py), int(px) + cw, int(py) + ch)).resize((W, H), Image.BILINEAR)
    # punch-in on cut
    pc = t - s['t0']
    if pc < 0.18 and i > 0:
        z = 1 + 0.07 * (1 - pc / 0.18)
        im2 = img.resize((int(W * z), int(H * z)), Image.BILINEAR)
        ox, oy = (im2.size[0] - W) // 2, (im2.size[1] - H) // 2
        img = im2.crop((ox, oy, ox + W, oy + H))
    return img


def stroke_text(d, xy, txt, font, fill, sw=8, anchor='mm'):
    d.text(xy, txt, font=font, fill=fill, stroke_width=sw, stroke_fill=(0, 0, 0), anchor=anchor)


ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                       '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19', '-pix_fmt', 'yuv420p', f'{ID}_v.mp4'], stdin=subprocess.PIPE)
for fi in range(NF):
    t = fi / FPS
    img = base_frame(t)
    a = np.asarray(img, np.float32)
    a = a * (1 - grad3)
    img = Image.fromarray(a.astype(np.uint8))
    d = ImageDraw.Draw(img)
    # hook title (first 2.8 s), pops in
    if t < 2.8:
        sc = min(1.0, 0.85 + t / 0.15 * 0.15)
        y0 = 250
        for j, line in enumerate(HOOK):
            stroke_text(d, (W // 2, y0 + j * 108), line, fT, (255, 255, 255) if j == 0 else YEL, sw=9)
    # brand
    d.text((W // 2, H - 120), 'DDx Split', font=fS, fill=(255, 255, 255, 200), anchor='mm')
    # caption chunk
    cw = [w for w in words if w['c0'] <= t < w['c1']]
    if cw:
        txts = [w['w'].upper() for w in cw]
        widths = [d.textlength(x + ' ', font=fC) for x in txts]
        tot = sum(widths) - d.textlength(' ', font=fC)
        if tot > W - 80:  # two lines
            lines = [cw[:2], cw[2:]] if len(cw) == 3 else [cw[:1], cw[1:]]
        else:
            lines = [cw]
        cy = 1330 - (len(lines) - 1) * 60
        for L in lines:
            lw = sum(d.textlength(w['w'].upper() + ' ', font=fC) for w in L) - d.textlength(' ', font=fC)
            x = W / 2 - lw / 2
            for w in L:
                s = w['w'].upper()
                nxt = next((v['t0'] for v in cw if v['t0'] > w['t0']), 1e9)
                col = YEL if w['t0'] <= t < nxt else (255, 255, 255)
                d.text((x, cy), s, font=fC, fill=col, stroke_width=9, stroke_fill=(0, 0, 0), anchor='lm')
                x += d.textlength(s + ' ', font=fC)
            cy += 120
    # end card
    if t > END - 1.0:
        stroke_text(d, (W // 2, 520), 'FOLLOW FOR MORE', fT, YEL, sw=9)
    ff.stdin.write(img.tobytes())
ff.stdin.close(); ff.wait()

# ---- audio: VO (tempo) + light whooshes on cuts
sr = 44100
vo = subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', f'{ID}.mp3', '-af', f'atempo={TEMPO}', '-ac', '1', '-ar', str(sr), '-f', 'f32le', '-'], capture_output=True).stdout
vo = np.frombuffer(vo, np.float32).copy()
n = int(END * sr) + sr
mix = np.zeros(n, np.float32); mix[:len(vo)] += vo[:n]
rng = np.random.default_rng(3)
L = int(0.28 * sr); tt = np.arange(L) / sr
env = np.sin(np.pi * tt / 0.28) ** 2
noise = rng.standard_normal(L).astype(np.float32)
# crude band sweep: moving average of varying length
wh = np.convolve(noise, np.ones(6) / 6, 'same') * env * 0.06
for s in secs[1:]:
    p = int(max(0, s['t0'] - 0.12) * sr)
    mix[p:p + L] += wh[:len(mix[p:p + L])]
if ID == 'ha':  # two soft heartbeats under the hook
    for b in (0.15, 0.55, 1.15, 1.55):
        p = int(b * sr); m = int(0.12 * sr); x = np.arange(m) / sr
        mix[p:p + m] += (np.sin(2 * np.pi * 55 * x) * np.exp(-x * 30) * 0.35).astype(np.float32)
mix = mix[:int(END * sr)]
mix.tofile(f'{ID}_a.f32')
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', f'{ID}_v.mp4', '-f', 'f32le', '-ar', str(sr), '-ac', '1', '-i', f'{ID}_a.f32',
                '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11', '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-ar', '44100',
                '-shortest', f'{ID}.mp4'], check=True)

# ---- QA: every word audible, last word audible, lengths match
chk = subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', f'{ID}.mp4', '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'], capture_output=True).stdout
au = np.frombuffer(chk, np.float32)
bad = []
for w in words:
    seg = au[int(w['t0'] * 16000):int(w['t1'] * 16000)]
    if len(seg) == 0 or np.sqrt(np.mean(seg ** 2)) < 0.01: bad.append(w['w'])
vd = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f'{ID}.mp4'], capture_output=True, text=True).stdout)
ok = not bad and abs(vd - END) < 0.3 and len(au) / 16000 > words[-1]['t1']
print(ID, 'dur', round(vd, 2), 'end', round(END, 2), 'silent', bad, 'QA PASS' if ok else 'QA FAIL')
