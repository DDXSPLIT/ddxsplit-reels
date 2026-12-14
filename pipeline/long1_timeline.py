"""Assemble the long video's global voice track + timing from the 4 fitted parts.
Inserts: 3 s AS hook before the intro, a 2.2 s chapter card before every chapter, a 4.4 s gap for each real clip
(after the word 'Listen.' / 'click.'), and a 3.2 s pause before each quiz 'Answer:'."""
import json, wave, numpy as np
import long1_script as L
SR = 44100
HOOK, CARD, PAUSE = 3.2, 2.2, 3.2
CLIPS = {'c0202': ('as', 4.0), 'c0302': ('mr', 4.0), 'c0402': ('vsd', 4.0), 'c0502': ('mvp', 4.0), 'c0901': ('ps', 3.95), 'c1001': ('still', 4.0)}
names = {c: n for c, n, s in L.CHAPTERS}
words, audio, clips, cards, pauses = [], [], [], [], []
t = 0.0
def sil(d):
    global t
    audio.append(np.zeros(int(round(d * SR)), np.int16)); t += d
clips.append({'k': 'hook', 't0': 0.05, 'd': 3.0}); sil(HOOK)
for g in 'ABCD':
    D = json.load(open(f'timing_epL1{g}_voice.json'))
    with wave.open(f'vo_tight_epL1{g}.wav') as r: x = np.frombuffer(r.readframes(r.getnframes()), np.int16)
    ws = D['words']
    chs = list(dict.fromkeys(w['sec'][:3] for w in ws))
    for ch in chs:
        cw = [w for w in ws if w['sec'][:3] == ch]
        a = max(0.0, cw[0]['t0'] - 0.12)
        nxt = [w for w in ws if w['t0'] > cw[-1]['t1']]
        b = min(cw[-1]['t1'] + 0.3, (nxt[0]['t0'] - 0.05) if nxt else len(x) / SR)
        if ch != 'c00': cards.append({'ch': ch, 'name': names[ch], 't0': round(t, 3), 'd': CARD}); sil(CARD)
        # cut points inside the chapter (raw part time) -> inserted gaps
        ins = []
        for i, w in enumerate(cw):
            if w['sec'] in CLIPS and w['w'] in ('Listen.', 'click.') and (i + 1 == len(cw) or cw[i + 1]['sec'] != w['sec']):
                k, d = CLIPS[w['sec']]; ins.append((w['t1'] + 0.1, 'clip', k, d))
            if ch == 'c12' and w['w'] == 'Answer:':
                ins.append((w['t0'] - 0.08, 'pause', w['sec'], PAUSE))
        ins.sort()
        def mapt(rt):
            return t + (rt - a) + sum((d + 0.4 if kind == 'clip' else d) for T, kind, k, d in ins if rt >= T)
        for w in cw: words.append(dict(w, t0=round(mapt(w['t0']), 3), t1=round(mapt(w['t1']), 3)))
        last = a; t0 = t
        for T, kind, k, d in ins:
            audio.append(x[int(last * SR):int(T * SR)]); t = t0 + (T - a) + sum((dd + 0.4 if kk == 'clip' else dd) for TT, kk, _, dd in ins if TT < T)
            if kind == 'clip': clips.append({'k': k, 't0': round(t + 0.2, 3), 'd': d}); sil(d + 0.4)
            else: pauses.append({'sec': k, 't0': round(t, 3), 'd': d}); sil(d)
            last = T
        audio.append(x[int(last * SR):int(b * SR)])
        t = t0 + (b - a) + sum((d + 0.4 if kind == 'clip' else d) for T, kind, k, d in ins)
y = np.concatenate(audio)
# re-sync t with actual sample count
total = len(y) / SR
secs = []
for sid in dict.fromkeys(w['sec'] for w in words):
    s_ = [w for w in words if w['sec'] == sid]; secs.append(dict(sec=sid, t0=s_[0]['t0'], t1=s_[-1]['t1']))
json.dump(dict(words=words, secs=secs, clips=clips, cards=cards, pauses=pauses, total=total), open('timing_L1.json', 'w'))
with wave.open('vo_L1.wav', 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(y.tobytes())
print('total', round(total, 2), 'min', round(total / 60, 2), 'words end', words[-1]['t1'])
print('clips', clips); print('cards', [(c['ch'], c['t0']) for c in cards]); print('pauses', pauses)
