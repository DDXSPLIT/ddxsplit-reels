import json, subprocess, numpy as np, wave, os
E = os.environ.get
SR = 44100; TEMPO = float(E('TEMPO', '1.02')); LEAD = 0.3; K_IN, K_SEC = float(E('K_IN', '0.2')), float(E('K_SEC', '0.32'))
words = json.load(open(E('ALIGN_OUT', 'vo_align.json')))
sil = [tuple(map(float, l.split())) for l in open(E('SIL', 'vo_sil.txt'))]
bounds = [(words[i]['t1'], words[i + 1]['t0']) for i in range(len(words) - 1) if words[i]['sec'] != words[i + 1]['sec']]
cuts = []  # removed intervals
for a, b in sil:
    is_sec = any(a < wb + 0.05 and b > wa - 0.05 for wa, wb in bounds)
    keep = K_SEC if is_sec else K_IN
    if b - a > keep: cuts.append((a + keep / 2, b - keep / 2))
def mapt(t):
    rem = 0.0
    for a, b in cuts:
        if t >= b: rem += b - a
        elif t > a: rem += t - a
    return LEAD + (t - rem) / TEMPO
raw = subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', E('VO', 'vo_short.mp3'), '-ar', str(SR), '-ac', '1', '-f', 'f32le', '-'], capture_output=True).stdout
x = np.frombuffer(raw, np.float32).astype(np.float64)
parts, prev = [], 0
F = int(0.008 * SR); ramp = np.linspace(0, 1, F)
for a, b in cuts + [(len(x) / SR, None)]:
    seg = x[int(prev * SR):int(a * SR)].copy()
    if len(seg) > 2 * F: seg[:F] *= ramp; seg[-F:] *= ramp[::-1]
    parts.append(seg); prev = b if b is not None else 0
y = np.concatenate([np.zeros(int(LEAD * SR))] + parts)
with wave.open(E('PRE', 'vo_tight_pre.wav'), 'wb') as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(y, -1, 1) * 32767).astype(np.int16).tobytes())
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', E('PRE', 'vo_tight_pre.wav'), '-af', f'atrim=start={LEAD},asetpts=N/SR/TB,atempo={TEMPO},adelay={int(LEAD*1000)}', E('TIGHT', 'vo_tight.wav')], check=True)
out = [dict(w, t0=round(mapt(w['t0']), 3), t1=round(mapt(w['t1']), 3)) for w in words]
secs = []
for sid in dict.fromkeys(w['sec'] for w in out):
    ws = [w for w in out if w['sec'] == sid]; secs.append(dict(sec=sid, t0=ws[0]['t0'], t1=ws[-1]['t1']))
json.dump(dict(words=out, secs=secs, total=out[-1]['t1']), open(E('TIMING_OUT', 'timing_short.json'), 'w'))
for s in secs: print(s)
print('cut', round(sum(b - a for a, b in cuts), 2), 'speech end', out[-1]['t1'])
